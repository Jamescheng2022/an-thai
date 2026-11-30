"""Capture browser evidence for the public COE and DBD verification entry points."""

import json
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
EVIDENCE = ROOT / "docs" / "owner" / "evidence" / "credentials"
CHECKS = [
    (
        "coe-official-portal",
        "https://coe.or.th/",
    ),
    (
        "dbd-official-portal",
        "https://datawarehouse2.dbd.go.th/",
    ),
    (
        "dbd-candidate-profile",
        "https://datawarehouse.dbd.go.th/company/profile/50105568029775",
    ),
]


def main():
    EVIDENCE.mkdir(parents=True, exist_ok=True)
    results = []
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        context = browser.new_context(
            locale="en-US",
            viewport={"width": 1440, "height": 1000},
            ignore_https_errors=True,
        )
        for name, url in CHECKS:
            page = context.new_page()
            result = {"name": name, "requestedUrl": url}
            try:
                response = page.goto(url, wait_until="domcontentloaded", timeout=45000)
                page.wait_for_timeout(3000)
                result.update(
                    {
                        "ok": True,
                        "status": response.status if response else None,
                        "finalUrl": page.url,
                        "title": page.title(),
                        "textExcerpt": page.locator("body").inner_text()[:3000],
                    }
                )
            except Exception as exc:
                result.update({"ok": False, "error": str(exc), "finalUrl": page.url})
            screenshot = EVIDENCE / f"{name}.png"
            if result.get("ok") and result.get("status") and result["status"] < 400:
                try:
                    page.screenshot(path=str(screenshot), full_page=True)
                    result["screenshot"] = str(screenshot.relative_to(ROOT))
                except Exception as exc:
                    result["screenshotError"] = str(exc)
            results.append(result)
            page.close()
        browser.close()
    output = EVIDENCE / "verification-results.json"
    output.write_text(json.dumps(results, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(output)
    for result in results:
        summary = {
            "name": result["name"],
            "status": result.get("status"),
            "finalUrl": result.get("finalUrl"),
            "titleOrError": result.get("title") or result.get("error"),
        }
        print(json.dumps(summary, ensure_ascii=True))


if __name__ == "__main__":
    main()
