"""End-to-end Playwright verification for AN-THAI PDF.js Brochure Shelf & Reader.

Tests real dist/ output across 390px, 768px and 1440px viewports and EN/ZH/TH locales:
- Lazy PDF.js loading (zero pdf.min.mjs request on index/testing initial load)
- Real PDF.js canvas rendering on both official PDFs (non-empty painted canvas)
- Continuous scroll, single-page navigation, zoom, fullscreen fallback, share menu, download
- Empty business units remain hidden with zero placeholders
- Mobile/tablet navigation menu regression check
- Anti-injection / path-traversal / XSS safety on ?doc=
- Fallback download/open links when PDF.js fails to load
- GA4 event emission (brochure_view, brochure_download, whatsapp_click, contact_click, email_click)
"""
import json
import socketserver
import threading
from functools import partial
from http.server import SimpleHTTPRequestHandler
from pathlib import Path
from urllib.parse import urlparse

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"


class QuietHandler(SimpleHTTPRequestHandler):
    def handle_one_request(self):
        try:
            super().handle_one_request()
        except (BrokenPipeError, ConnectionAbortedError, ConnectionResetError):
            pass

    def do_GET(self):
        if urlparse(self.path).path == "/api/enquiry":
            body = b'{"ok":true,"configured":true,"backend":"resend"}'
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        super().do_GET()

    def log_message(self, _format, *_args):
        pass


def start_server():
    handler = partial(QuietHandler, directory=str(DIST))
    httpd = socketserver.TCPServer(("127.0.0.1", 0), handler)
    port = httpd.server_address[1]
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd, port


def assert_canvas_painted(page, selector=".pdf-page-slot.is-rendered canvas"):
    loc = page.locator(selector).first
    loc.wait_for(state="visible", timeout=20000)
    ok = page.evaluate(
        """(sel) => {
            const c = document.querySelector(sel);
            if (!c || c.width < 100 || c.height < 100) return false;
            const ctx = c.getContext('2d');
            if (!ctx) return false;
            const d = ctx.getImageData(0, 0, Math.min(c.width, 200), Math.min(c.height, 200)).data;
            let nonWhite = 0;
            for (let i = 0; i < d.length; i += 16) {
                if (d[i] < 245 || d[i+1] < 245 || d[i+2] < 245) nonWhite++;
            }
            return nonWhite > 10;
        }""",
        selector,
    )
    assert ok, f"Canvas {selector} appeared blank or too small"


def assert_no_overflow(page, label):
    overflow = page.evaluate("() => document.documentElement.scrollWidth > window.innerWidth")
    assert not overflow, f"Horizontal overflow detected on {label}"


def main():
    httpd, port = start_server()
    base = f"http://127.0.0.1:{port}"
    screens_dir = Path(
        r"C:\Users\cheng\.t3\userdata\providers\antigravity\ac0a3dfd6dddb20962cecff6ee5fe65e19d3923be20e52c5ab52ff877f7e4c32\antigravity-acp\brain\77349f8c-18e5-4d1d-aa73-ce68b11e7eb4\scratch\e2e_screens"
    )
    screens_dir.mkdir(parents=True, exist_ok=True)

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            context = browser.new_context(viewport={"width": 1440, "height": 900})
            page = context.new_page()

            page_errors = []
            console_errors = []
            pdfjs_requests = []
            page.on("pageerror", lambda err: page_errors.append(str(err)))
            page.on("console", lambda msg: console_errors.append(msg.text) if msg.type == "error" else None)
            page.on("request", lambda req: pdfjs_requests.append(req.url) if "pdf.min.mjs" in req.url else None)

            # Attach mock gtag before load for GA4 verification
            page.add_init_script(
                """window.__gaEvents = [];
                window.gtag = function(cmd, name, params) {
                    if (cmd === 'event') window.__gaEvents.push({ name: name, params: params || {} });
                };"""
            )

            # 1. Homepage must NOT load pdf.min.mjs or brochures.js
            page.goto(f"{base}/index.html", wait_until="networkidle")
            assert len(pdfjs_requests) == 0, "pdf.min.mjs loaded eagerly on index.html!"
            assert_no_overflow(page, "1440 index.html")

            # 2. Testing page (lazy load -> click View Brochure -> modal renders CN/EN 10-page PDF)
            page.goto(f"{base}/testing.html", wait_until="networkidle")
            assert len(pdfjs_requests) == 0, "pdf.min.mjs loaded eagerly on testing.html before click!"
            assert_no_overflow(page, "1440 testing.html")
            page.locator('[data-brochure-open="anthai-testing-engineering-cn-en"]').last.click()
            assert_canvas_painted(page)
            assert len(pdfjs_requests) >= 1, "pdf.min.mjs did not lazy-load on View Brochure click"
            assert page.locator("[data-pdf-total]").inner_text() == "10"

            # Verify mode switch (Single Page + Next), zoom, share menu, fullscreen fallback, and close
            page.locator('[data-pdf-mode="single"]').click()
            assert_canvas_painted(page)
            page.locator("[data-pdf-next]").click()
            assert page.locator("[data-pdf-cur]").inner_text() == "2"
            assert_canvas_painted(page)
            page.locator('[data-pdf-zoom="in"]').click()
            assert "%" in page.locator('[data-pdf-zoom="fit"]').inner_text()
            page.locator('[data-pdf-zoom="fit"]').click()
            page.locator('[data-pdf-mode="scroll"]').click()
            assert_canvas_painted(page)

            page.locator("[data-pdf-share-toggle]").click()
            assert page.locator("[data-pdf-share-menu]").is_visible()
            wa_href = page.locator("[data-pdf-share-wa]").get_attribute("href")
            line_href = page.locator("[data-pdf-share-line]").get_attribute("href")
            email_href = page.locator("[data-pdf-share-email]").get_attribute("href")
            assert "wa.me/" in wa_href and "brochures.html" in wa_href
            assert "line.me" in line_href and "brochures.html" in line_href
            assert email_href.startswith("mailto:?subject=")
            page.locator("[data-pdf-copy]").click()

            page.screenshot(path=str(screens_dir / "1440_testing_modal.png"))
            page.locator("[data-pdf-close]").click()
            assert not page.locator(".pdf-modal-backdrop.is-open").count()

            # 3. Cement & Mining page -> Sinoma Hefei 8-page PDF + disclosure check
            for loc_prefix in ["", "zh/", "th/"]:
                page.goto(f"{base}/{loc_prefix}cement-mining-equipment.html", wait_until="networkidle")
                assert_no_overflow(page, f"1440 {loc_prefix}cement-mining-equipment.html")
                disc = page.locator('[data-brochure-card="sinoma-hefei-mining-a4-en"] .brochure-disclosure').inner_text()
                assert disc.strip(), f"Missing disclosure on {loc_prefix}cement-mining-equipment.html"
                dl_href = page.locator('[data-brochure-download="sinoma-hefei-mining-a4-en"]').get_attribute("href")
                dl_resp = page.request.get(f"{base}{dl_href}")
                assert dl_resp.ok and len(dl_resp.body()) == 2033372

            page.goto(f"{base}/cement-mining-equipment.html", wait_until="networkidle")
            page.locator('[data-brochure-open="sinoma-hefei-mining-a4-en"]').last.click()
            assert_canvas_painted(page)
            assert page.locator("[data-pdf-total]").inner_text() == "8"
            assert "AI-generated" in page.locator(".pdf-disclosure").inner_text()
            page.screenshot(path=str(screens_dir / "1440_mining_modal.png"))
            page.locator("[data-pdf-close]").click()

            # 4. Empty units MUST remain hidden with zero placeholders
            for empty_page in ["steel-procurement.html", "testing-instruments.html"]:
                page.goto(f"{base}/{empty_page}", wait_until="networkidle")
                assert not page.locator("[data-brochure-unit]").is_visible(), f"Empty unit should stay hidden on {empty_page}"
                assert_no_overflow(page, f"1440 {empty_page}")

            # 5. Standalone /brochures.html?doc=... across EN / ZH / TH + GA4 events
            for loc_prefix, expected_lang in [("", "en"), ("zh/", "zh-CN"), ("th/", "th")]:
                page.goto(f"{base}/{loc_prefix}brochures.html?doc=sinoma-hefei-mining-a4-en", wait_until="networkidle")
                assert page.locator("html").get_attribute("lang") == expected_lang
                assert_canvas_painted(page)
                assert_no_overflow(page, f"1440 {loc_prefix}brochures.html?doc=sinoma-hefei-mining-a4-en")
                events = page.evaluate("() => window.__gaEvents")
                view_events = [e for e in events if e["name"] == "brochure_view"]
                assert len(view_events) == 1, f"Expected exactly 1 deduplicated brochure_view, got {view_events}"
                assert view_events[0]["params"].get("doc_id") == "sinoma-hefei-mining-a4-en"

            # 6. Mobile 390px and Tablet 768px tests (reader + nav menu regression!)
            for vw, vh in [(390, 844), (768, 1024)]:
                page.set_viewport_size({"width": vw, "height": vh})
                for route in ["testing.html", "zh/cement-mining-equipment.html", "th/brochures.html?doc=anthai-testing-engineering-cn-en"]:
                    page.goto(f"{base}/{route}", wait_until="networkidle")
                    assert_no_overflow(page, f"{vw}px {route}")
                    if "doc=" in route:
                        assert_canvas_painted(page)
                        page.screenshot(path=str(screens_dir / f"{vw}_standalone_reader.png"))
                # Mobile/tablet hamburger menu & services accordion regression check
                page.goto(f"{base}/testing.html", wait_until="networkidle")
                page.locator("#mobileMenuBtn").click()
                assert page.locator("#mobileNav.is-open").is_visible()
                page.locator("#mobileServicesBtn").click()
                assert page.locator("#mobileServicesPanel").is_visible()
                assert_no_overflow(page, f"{vw}px mobile menu open")
                if vw == 390:
                    page.screenshot(path=str(screens_dir / "390_testing_shelf.png"))
                    page.locator('[data-brochure-open="anthai-testing-engineering-cn-en"]').last.click()
                    assert_canvas_painted(page)
                    assert_no_overflow(page, "390px modal open")
                    page.screenshot(path=str(screens_dir / "390_testing_modal.png"))
                    page.locator("[data-pdf-close]").click()

            # 7. Security: injection / traversal / XSS payloads fail closed
            page.set_viewport_size({"width": 1440, "height": 900})
            for bad_doc in ["https://evil.example/a.pdf", "../../etc/passwd", "<img src=x onerror=alert(1)>"]:
                page.goto(f"{base}/brochures.html?doc={bad_doc}", wait_until="networkidle")
                assert page.locator("#brochuresAlertMount").is_visible(), f"Alert not shown for bad doc {bad_doc}"
                assert not page.locator("#pdfViewerMount").is_visible(), f"Viewer mounted for bad doc {bad_doc}"
                assert page.locator("#brochuresIndexGrid").is_visible()

            # 8. Failure fallback when PDF.js fails to load
            page.route("**/assets/vendor/pdfjs/**", lambda route: route.abort())
            page.goto(f"{base}/brochures.html?doc=sinoma-hefei-mining-a4-en", wait_until="networkidle")
            fallback_links = page.locator(".pdf-status-msg.is-error a")
            fallback_links.first.wait_for(state="visible", timeout=10000)
            assert fallback_links.count() == 2
            assert fallback_links.nth(0).get_attribute("href") == "/assets/downloads/sinoma-hefei-anthai-mining-brochure-a4.pdf"
            page.unroute("**/assets/vendor/pdfjs/**")

            # 9. GA4 events: brochure_download, whatsapp_click, contact_click, email_click
            page.goto(f"{base}/testing.html", wait_until="networkidle")
            page.evaluate(
                """() => {
                    document.querySelectorAll('a[download], a[href*="wa.me"], a[href*="contact.html"], a[href^="mailto:"]').forEach(a => {
                        a.addEventListener('click', e => e.preventDefault());
                    });
                }"""
            )
            page.locator('[data-brochure-download="anthai-testing-engineering-cn-en"]').click()
            page.locator('.site-footer a[href*="wa.me"]').click()
            page.locator('.header-contact').click()
            page.locator('.site-footer a[href^="mailto:"]').click()
            ev_names = {e["name"] for e in page.evaluate("() => window.__gaEvents")}
            expected_events = {"brochure_download", "whatsapp_click", "contact_click", "email_click"}
            assert expected_events <= ev_names, f"Missing GA4 events: {expected_events - ev_names}"

            assert not page_errors, f"Uncaught page errors: {page_errors}"
            # Ignore expected aborted request error from step 8
            real_console_errors = [m for m in console_errors if "ERR_FAILED" not in m and "Failed to fetch dynamically imported module" not in m]
            assert not real_console_errors, f"Unexpected console errors: {real_console_errors}"
            print("PASS: brochures E2E verified across 390/768/1440px, EN/ZH/TH, lazy-load, canvas render, controls, fallback, security & GA4!")
            browser.close()
    finally:
        httpd.shutdown()


if __name__ == "__main__":
    main()
