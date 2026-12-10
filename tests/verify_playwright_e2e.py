"""AN-THAI V1.1 release E2E: content site with email-only enquiries.

Runs production `dist/` across 390, 768, 1024 and 1440 px. The suite verifies:
- no horizontal overflow or broken images;
- no AI-chat/desk entry, drawer, bridge script or embedded update surface;
- no customer-visible SourceRating/chat/status/debug copy;
- contact-form success and explicit failure behavior through /api/enquiry.
"""
import json
import os
import re
import shutil
import socketserver
import subprocess
import tempfile
import threading
from functools import partial
from hashlib import sha256
from http.server import SimpleHTTPRequestHandler
from pathlib import Path
from urllib.parse import unquote, urlparse

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"

PAGES = [
    "index.html",
    "testing.html",
    "data-centers.html",
    "steel-procurement.html",
    "cement-mining-equipment.html",
    "powder-equipment.html",
    "testing-instruments.html",
    "about.html",
    "contact.html",
    "services.html",
    "equipment.html",
    "portfolio.html",
    "zh/index.html",
    "zh/data-centers.html",
    "zh/about.html",
    "zh/contact.html",
    "zh/insights/index.html",
    "zh/updates/index.html",
    "zh/cases/index.html",
    "zh/steel-procurement.html",
    "th/index.html",
    "th/data-centers.html",
    "th/about.html",
    "th/contact.html",
    "th/insights/index.html",
    "th/updates/index.html",
    "th/cases/index.html",
    "cases/index.html",
    "updates/index.html",
    "insights/index.html",
    "insights/global-foundation-full-spectrum-engineering-inspection.html",
    "insights/bored-pile-csl-testing-tube-debonding-anomaly-thailand.html",
    "insights/pit-pretest-site-readiness-owner-checklist.html",
    "insights/static-load-vs-pda-thailand-pile-capacity.html",
    "insights/pile-integrity-test-report-review-checklist.html",
    "insights/static-pile-load-test-slt-reaction-frame-anchor-pile-failure-reference-beam-distortion.html",
    "insights/data-center-foundation-geotechnical-structural-steel-thailand-checklist.html",
    "insights/structural-steel-rfq-boq-mill-certificate-buyer-checklist.html",
    "insights/cement-mining-grinding-circuit-process-data-rfq-checklist.html",
    "insights/foundation-testing-daq-load-cell-sensor-selection-calibration-checklist.html",
]
VIEWPORTS = [390, 768, 1024, 1440]
CONTACT_PAGES = ["contact.html", "zh/contact.html", "th/contact.html"]
BANNED_VISIBLE = [
    "sourcerating",
    "source rating",
    "ai customer service",
    "ai客服",
    "ai 客服",
    "智能客服",
    "在线聊天",
    "live chat",
    "owner gate",
    "resend_api_key",
    "unconfigured",
    "status code",
    "debug",
    "session id",
]
AI_ASSET_MARKERS = ("sr-bridge-mock.js", "sourcerating-embed-adapter.js")


class QuietHandler(SimpleHTTPRequestHandler):
    def handle_one_request(self):
        try:
            super().handle_one_request()
        except (BrokenPipeError, ConnectionAbortedError, ConnectionResetError):
            pass

    def do_GET(self):
        route = urlparse(self.path).path
        if route == "/api/enquiry":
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


def _extract_menu_hrefs(html):
    """Parse real <a> href attributes inside #desktopServicesMenu, #mobileServicesPanel, and #mobileNav."""
    from html.parser import HTMLParser

    class MenuParser(HTMLParser):
        VOID_TAGS = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "param", "source", "track", "wbr"}

        def __init__(self):
            super().__init__()
            self.depth = {"desktop": 0, "panel": 0, "mobile": 0}
            self.has = {"desktop": False, "panel": False, "mobile": False, "mob_btn": False, "nav_desktop": False}
            self.hrefs = {"desktop": [], "panel": [], "mobile": []}

        def handle_starttag(self, tag, attrs):
            ad = dict(attrs)
            tid = ad.get("id", "")
            cls = ad.get("class", "").split()
            if tag == "nav" and "nav-desktop" in cls:
                self.has["nav_desktop"] = True
            if tid == "mobileServicesBtn":
                self.has["mob_btn"] = True
            entered = []
            if tid == "desktopServicesMenu":
                self.has["desktop"] = True
                entered.append("desktop")
            if tid == "mobileServicesPanel":
                self.has["panel"] = True
                entered.append("panel")
            if tid == "mobileNav":
                self.has["mobile"] = True
                entered.append("mobile")
            if tag.lower() not in self.VOID_TAGS:
                for k in ("desktop", "panel", "mobile"):
                    if self.depth[k] > 0 or k in entered:
                        self.depth[k] += 1
            if tag == "a" and "href" in ad and ad["href"]:
                for k in ("desktop", "panel", "mobile"):
                    if self.depth[k] > 0:
                        self.hrefs[k].append(ad["href"])

        def handle_endtag(self, tag):
            if tag.lower() in self.VOID_TAGS:
                return
            for k in ("desktop", "panel", "mobile"):
                if self.depth[k] > 0:
                    self.depth[k] -= 1

    parser = MenuParser()
    parser.feed(html)
    return parser.has, parser.hrefs


def _is_dc_href(href):
    path = urlparse(href).path
    return path == "data-centers.html" or path.endswith("/data-centers.html")


def assert_static_release_surface():
    html_files = list(DIST.rglob("*.html"))
    assert html_files, "No HTML files found in dist/"
    allowed_public_emails = {"info@an-thai.com", "name@company.com"}
    expected_mailto = {"mailto:info@an-thai.com"}
    for html_file in html_files:
        html = html_file.read_text(encoding="utf-8")
        assert "window.ANTHAI_FEATURES" in html, f"Missing feature flag in {html_file}"
        assert "1168/16" not in html, f"Registered address leaked in {html_file}"
        assert '"aiCustomerService":false' in html, f"AI customer service must be disabled in {html_file}"
        for marker in AI_ASSET_MARKERS:
            assert marker not in html, f"Disabled AI asset still referenced in {html_file}: {marker}"
        has, hrefs = _extract_menu_hrefs(html)
        if has["nav_desktop"]:
            assert has["desktop"] and any(_is_dc_href(h) for h in hrefs["desktop"]), (
                f"desktopServicesMenu missing targeted data-centers.html anchor in {html_file}"
            )
            assert has["mobile"], f"mobileNav missing alongside nav-desktop in {html_file}"
            if has["mob_btn"]:
                assert has["panel"] and any(_is_dc_href(h) for h in hrefs["panel"]), (
                    f"mobileServicesPanel missing or lacking targeted data-centers.html anchor in {html_file}"
                )
            else:
                assert any(_is_dc_href(h) for h in hrefs["mobile"]), (
                    f"mobileNav missing targeted data-centers.html anchor in {html_file}"
                )
        public_emails = set(re.findall(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", html))
        assert public_emails <= allowed_public_emails, f"Unexpected public email in {html_file}: {public_emails}"
        mailto_links = set(re.findall(r"mailto:[^\"'<>\s]+", html))
        assert mailto_links <= expected_mailto, f"Unexpected mailto target in {html_file}: {mailto_links}"
    print(f"PASS: {len(html_files)} HTML pages contain the release flag and no AI bridge script tags.")


def check_credentials_locales(page, base_url):
    page.goto(f"{base_url}/about.html", wait_until="networkidle")
    fields = {
        "en": ("en", "Juristic name"),
        "zh": ("zh-CN", "法人名称"),
        "th": ("th", "ชื่อนิติบุคคล"),
    }
    for lang, (html_lang, name_label) in fields.items():
        page.locator(f'.lang-switch [data-language="{lang}"]').click()
        assert page.locator("html").get_attribute("lang") == html_lang
        dbd = page.locator(".credential-panel--dbd")
        definitions = dbd.locator("dl").inner_text()
        assert name_label in definitions and "??" not in definitions
        assert dbd.locator("dl dt").count() == 7
        assert all(value in definitions for value in ("0105568029775", "5,000,000.00", "71209"))
        assert "DBD DataWarehouse+" in dbd.locator(".credential-source").inner_text()
        assert dbd.locator(".credential-portal a").get_attribute("href") == "https://datawarehouse2.dbd.go.th/"
        certificate = page.locator(".credential-preview")
        assert certificate.locator("img").get_attribute("src") == certificate.get_attribute("href")
        assert "3201/68" in certificate.locator("img").get_attribute("alt")

    certificate_path = page.locator(".credential-preview").get_attribute("href")
    response = page.request.get(f"{base_url}{certificate_path}")
    assert response.ok
    assert sha256(response.body()).hexdigest() == "5821c75b1aafdd74bf674fb6254ca52cfce667bbc940ca46fc771c692a7dd806"
    page.locator('.lang-switch [data-language="en"]').click()
    assert page.locator("html").get_attribute("lang") == "en"
    print("PASS: About language controls, EN/ZH/TH DBD text and the original COE certificate bytes.")


def check_contact_email(page, base_url):
    page.set_viewport_size({"width": 390, "height": 844})
    email_state = {"mode": "success", "posts": []}
    bridge_requests = []

    def handle_enquiry(route):
        request = route.request
        if request.method == "GET":
            route.fulfill(
                status=200,
                content_type="application/json",
                body=json.dumps({"ok": True, "configured": True, "backend": "resend"}),
            )
            return
        body = json.loads(request.post_data or "{}")
        email_state["posts"].append({"url": request.url, "body": body})
        if email_state["mode"] == "success":
            route.fulfill(
                status=200,
                content_type="application/json",
                body=json.dumps(
                    {
                        "ok": True,
                        "delivered": True,
                        "backend": "resend",
                        "requestId": "ANTHAI-E2E-20261129",
                    }
                ),
            )
        elif email_state["mode"] == "rate_limit":
            route.fulfill(
                status=429,
                content_type="application/json",
                body=json.dumps({"ok": False, "delivered": False, "error": "RATE_LIMITED"}),
            )
        else:
            route.fulfill(
                status=503,
                content_type="application/json",
                body=json.dumps({"ok": False, "delivered": False, "error": "EMAIL_UNAVAILABLE"}),
            )

    def reject_bridge(route):
        bridge_requests.append(route.request.url)
        route.abort()

    page.route("**/api/enquiry*", handle_enquiry)
    page.route("**/api/sr-bridge*", reject_bridge)

    for contact_path in CONTACT_PAGES:
        page.goto(f"{base_url}/{contact_path}", wait_until="networkidle")
        page.locator("#cLoc").fill("Rayong EEC")
        page.locator("#cScale").fill("40 piles")
        page.locator("#cContact").fill("qa@example.com")
        page.locator("#cNotes").fill("Pile testing enquiry for the release candidate.")
        page.locator("#contactSubmitBtn").click()
        page.locator("#contactFeedback").wait_for(state="visible")
        assert "ANTHAI-E2E-20261129" in page.locator("#contactFeedback").inner_text()
        assert "sourcerating" not in page.locator("#contactFeedback").inner_text().lower()

        page.reload(wait_until="networkidle")
        email_state["mode"] = "failure"
        page.locator("#cLoc").fill("Bangkok")
        page.locator("#cScale").fill("2 piles")
        page.locator("#cContact").fill("failure@example.com")
        page.locator("#cNotes").fill("Failure-path enquiry for the release candidate.")
        page.locator("#contactSubmitBtn").click()
        page.locator("#contactFeedback").wait_for(state="visible")
        failure_text = page.locator("#contactFeedback").inner_text().lower()
        assert failure_text.strip()
        assert "is-err" in (page.locator("#contactFeedback").get_attribute("class") or "")
        assert "ANTHAI-E2E-20261129" not in failure_text
        mailto_link = page.locator('#contactFeedback a[href^="mailto:"]')
        assert mailto_link.is_visible()
        mailto_href = mailto_link.get_attribute("href")
        assert urlparse(mailto_href).scheme == "mailto"
        assert unquote(urlparse(mailto_href).path) == "info@an-thai.com"

        page.reload(wait_until="networkidle")
        email_state["mode"] = "rate_limit"
        page.locator("#cContact").fill("rate-limit@example.com")
        page.locator("#cNotes").fill("Rate-limit enquiry for the release candidate.")
        page.locator("#contactSubmitBtn").click()
        page.locator("#contactFeedback").wait_for(state="visible")
        limited_text = page.locator("#contactFeedback").inner_text().lower()
        assert limited_text.strip()
        assert "is-err" in (page.locator("#contactFeedback").get_attribute("class") or "")
        assert page.locator('#contactFeedback a[href^="mailto:"]').is_visible()
        email_state["mode"] = "success"

    assert len(email_state["posts"]) == len(CONTACT_PAGES) * 3
    assert all(urlparse(post["url"]).path == "/api/enquiry" for post in email_state["posts"])
    assert all(post["body"].get("mode") == "email" for post in email_state["posts"])
    forbidden_recipient_keys = {"to", "from", "recipient", "recipients", "toEmails", "fromEmail"}
    assert all(not (forbidden_recipient_keys & set(post["body"])) for post in email_state["posts"])
    assert not bridge_requests, f"Disabled AI bridge was requested: {bridge_requests}"
    print(
        "PASS: Mocked /api/enquiry success, delivery failure and 429 rate-limit states "
        "render explicitly in EN/ZH/TH; mailto fallback is present and no bridge request is made."
    )


def run_tests():
    print("=== STARTING V1.1 CONTENT + EMAIL RELEASE E2E ===")
    assert_static_release_surface()
    httpd, port = start_server()
    base_url = f"http://127.0.0.1:{port}"
    print(f"Local test server running at {base_url} serving {DIST}")

    try:
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(headless=True)
            context = browser.new_context()
            page = context.new_page()
            console_errors = []
            page.on(
                "console",
                lambda message: (
                    console_errors.append(message.text)
                    if message.type == "error"
                    and "status of 429" not in message.text
                    and "status of 503" not in message.text
                    else None
                ),
            )

            bridge_requests = []

            def reject_bridge(route):
                bridge_requests.append(route.request.url)
                route.abort()

            page.route("**/api/sr-bridge*", reject_bridge)
            checked = 0
            for width in VIEWPORTS:
                page.set_viewport_size({"width": width, "height": 900})
                print(f"--- Checking viewport {width}px ---")
                for relative_path in PAGES:
                    page.goto(f"{base_url}/{relative_path}", wait_until="networkidle")
                    page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
                    page.wait_for_timeout(25)
                    page.evaluate("window.scrollTo(0, 0)")

                    overflow = page.evaluate(
                        "document.documentElement.scrollWidth - window.innerWidth"
                    )
                    assert overflow <= 1, (
                        f"Horizontal overflow on {relative_path} @ {width}px: {overflow}px"
                    )

                    images_ok = page.evaluate(
                        """async () => {
                            for (const image of Array.from(document.images)) {
                                if (image.complete && image.naturalWidth > 0) continue;
                                if ((image.getAttribute('src') || '').endsWith('.svg')) continue;
                                try {
                                    const response = await fetch(image.src);
                                    if (!response.ok) return false;
                                } catch (_) {
                                    return false;
                                }
                            }
                            return true;
                        }"""
                    )
                    assert images_ok, f"Broken image on {relative_path} @ {width}px"

                    chat_surface_count = page.locator(
                        "#deskDrawer, [data-open-desk], .desk-btn, .bottom-bar, "
                        "#fieldUpdatesSection, #liveMessageForm"
                    ).count()
                    assert chat_surface_count == 0, (
                        f"Chat/desk surface still present on {relative_path} @ {width}px"
                    )
                    scripts = page.locator("script[src]").evaluate_all(
                        "nodes => nodes.map(node => node.src)"
                    )
                    assert not any(marker in src for src in scripts for marker in AI_ASSET_MARKERS)

                    body_text = page.locator("body").inner_text().lower()
                    for phrase in BANNED_VISIBLE:
                        assert phrase not in body_text, (
                            f"Banned visible phrase {phrase!r} on {relative_path} @ {width}px"
                        )
                    assert not re.search(r"(?:error|http)\s*:?\s*[45]\d\d", body_text)
                    checked += 1
                print(f"PASS: all {len(PAGES)} pages @ {width}px")

            assert not bridge_requests, f"Disabled AI bridge was requested: {bridge_requests}"

            page.set_viewport_size({"width": 1440, "height": 900})
            page.goto(f"{base_url}/insights/index.html", wait_until="networkidle")
            total_cards = page.locator(".insights-grid .insight-card").count()
            page.locator('#srFeedFilter > summary').click()
            dc_filter = page.locator('#insightsFilters .filter-btn[data-filter="data-center"]')
            assert dc_filter.is_visible(), "Data Centers filter button missing on /insights/index.html"
            dc_filter.click()
            visible_cards = page.locator(".insights-grid .insight-card:not([hidden])").count()
            hidden_cards = page.locator(".insights-grid .insight-card[hidden]").count()
            assert visible_cards >= 3 and hidden_cards >= 1 and (visible_cards + hidden_cards == total_cards), (
                f"Expected Data Center filter to show >=3 cards and hide non-DC cards, got visible={visible_cards}, hidden={hidden_cards}, total={total_cards}"
            )

            page.goto(f"{base_url}/contact.html?type=data-center&ref=data-center", wait_until="networkidle")
            assert page.locator("#cRoute").input_value() == "Data Center Infrastructure"
            assert "Data Center Infrastructure" in page.locator("#cNotes").input_value()

            page.goto(f"{base_url}/index.html", wait_until="networkidle")
            dropdown = page.locator("#desktopServicesBtn")
            dropdown.click()
            assert dropdown.get_attribute("aria-expanded") == "true"
            sub_Count = page.locator("#desktopServicesMenu .nav-drop-sub").count()
            assert sub_Count == 5
            for idx in range(sub_Count):
                assert not page.locator("#desktopServicesMenu .nav-drop-sub").nth(idx).is_visible(), (
                    "Technical path .nav-drop-sub must stay hidden in desktop menu"
                )
            page.keyboard.press("Escape")
            assert dropdown.get_attribute("aria-expanded") == "false"

            # Verify Testing (.grid-4 -> 8 cards) and Cement & Mining (.grid-5-balanced -> 5 cards) leave zero orphan gaps
            for grid_path, sel in [
                ("testing.html", "section.section .grid-4 > article.card"),
                ("cement-mining-equipment.html", "section.section .grid-5-balanced > article.card"),
            ]:
                page.goto(f"{base_url}/{grid_path}", wait_until="networkidle")
                right_aligned = page.evaluate(
                    """(s) => {
                        const cards = Array.from(document.querySelectorAll(s));
                        if (!cards.length) return false;
                        const firstRowRight = Math.max(...cards.map(c => Math.round(c.getBoundingClientRect().right)));
                        const lastRight = Math.round(cards[cards.length - 1].getBoundingClientRect().right);
                        return Math.abs(firstRowRight - lastRight) <= 4;
                    }""",
                    sel,
                )
                assert right_aligned, f"Trailing orphan grid slot detected on {grid_path}"

            # Verify Brochure PDF viewer & download asset reachability
            page.goto(f"{base_url}/brochures.html?doc=anthai-testing-engineering-cn-en", wait_until="networkidle")
            page.locator(".pdf-canvas").first.wait_for(state="visible", timeout=15000)
            dl_href = page.locator('a[download][href$=".pdf"]').first.get_attribute("href")
            assert dl_href and "/assets/downloads/" in dl_href
            pdf_ok = page.evaluate(f"fetch('{dl_href}', {{method: 'HEAD'}}).then(r => r.ok)")
            assert pdf_ok, f"Brochure download failed: {dl_href}"

            page.set_viewport_size({"width": 390, "height": 844})
            for nav_route in ("index.html", "zh/index.html", "th/index.html"):
                page.goto(f"{base_url}/{nav_route}", wait_until="networkidle")
                mobile_menu = page.locator("#mobileMenuBtn")
                mobile_menu.click()
                assert mobile_menu.get_attribute("aria-expanded") == "true", f"Mobile menu failed on {nav_route}"
                page.locator("#mobileServicesBtn").click()
                assert page.locator("#mobileServicesPanel").is_visible(), f"Mobile services panel failed on {nav_route}"
                assert page.locator("#mobileServicesPanel a").count() == 5, f"Expected 5 mobile services on {nav_route}"
            print("PASS: desktop services dropdown and EN/ZH/TH mobile navigation remain functional.")

            # V1.2.1 Regression Checks:
            # 1) SSR no-JS check: zero inactive chat markup & empty brochure hidden without JS
            nojs_ctx = browser.new_context(java_script_enabled=False)
            nojs_page = nojs_ctx.new_page()
            for ssr_route in ("index.html", "steel-procurement.html", "testing-instruments.html", "zh/contact.html", "th/about.html", "cases/index.html", "insights/structural-steel-rfq-boq-mill-certificate-buyer-checklist.html"):
                nojs_page.goto(f"{base_url}/{ssr_route}", wait_until="domcontentloaded")
                assert nojs_page.locator("#deskDrawer, .bottom-bar, #fieldUpdatesSection, [data-open-desk], .desk-btn").count() == 0, (
                    f"SSR inactive chat markup leaked in {ssr_route}"
                )
            for empty_unit_page in ("steel-procurement.html", "testing-instruments.html"):
                nojs_page.goto(f"{base_url}/{empty_unit_page}", wait_until="domcontentloaded")
                assert not nojs_page.locator("[data-brochure-unit]").is_visible(), (
                    f"Empty brochure shelf visible without JS on {empty_unit_page}"
                )
            for pub_unit_page in (
                "testing.html",
                "zh/testing.html",
                "th/testing.html",
                "cement-mining-equipment.html",
                "zh/cement-mining-equipment.html",
                "th/cement-mining-equipment.html",
            ):
                nojs_page.goto(f"{base_url}/{pub_unit_page}", wait_until="domcontentloaded")
                shelf = nojs_page.locator("[data-brochure-unit]")
                assert shelf.is_visible(), (
                    f"Published brochure shelf not visible without JS on {pub_unit_page}"
                )
                assert shelf.locator(".brochure-card").count() >= 1, (
                    f"Published brochure card missing without JS on {pub_unit_page}"
                )
                primary_action = shelf.locator(".brochure-actions a.btn-accent[data-brochure-open]").first
                assert primary_action.is_visible(), f"Primary View Brochure link missing without JS on {pub_unit_page}"
                pdf_href = primary_action.get_attribute("href")
                assert pdf_href and pdf_href.startswith("/assets/downloads/") and pdf_href.endswith(".pdf"), (
                    f"Invalid no-JS View Brochure href on {pub_unit_page}: {pdf_href}"
                )
            nojs_ctx.close()

            # 2) Steel heading hierarchy & consolidated workflow check
            page.set_viewport_size({"width": 1440, "height": 900})
            page.goto(f"{base_url}/steel-procurement.html", wait_until="networkidle")
            steel_h2s = page.locator("main h2").all_inner_texts()
            steel_h3s = page.locator("main h3").all_inner_texts()
            for bad_h2 in ("Project Brief", "Manufacturing Route", "Production Quality", "Delivery", "How We Deliver", "Brochures & Catalogues"):
                assert bad_h2 not in steel_h2s, f"Unexpected H2 {bad_h2!r} in steel-procurement.html: {steel_h2s}"
            for expected_h3 in ("Project Brief", "Manufacturing Route", "Production Quality", "Delivery", "Choose Your Manufacturing Route"):
                assert expected_h3 in steel_h3s, f"Missing expected H3 {expected_h3!r} in steel-procurement.html: {steel_h3s}"

            # 3) Contact form 5 options across EN/ZH/TH + CTA prefill navigation check
            expected_routes = [
                "01 Testing & Engineering Services",
                "02 Steel Structures & Procurement",
                "03 Cement & Mining Engineering",
                "04 Testing & Measurement Equipment",
                "Data Center Infrastructure",
            ]
            for cpage in CONTACT_PAGES:
                page.goto(f"{base_url}/{cpage}", wait_until="networkidle")
                opts = page.locator("#cRoute option").evaluate_all("els => els.map(o => o.value)")
                assert opts == expected_routes, f"Contact route options mismatch on {cpage}: {opts}"

            for src_page, link_sel, expected_val in [
                ("steel-procurement.html", "a[href*='contact.html?route=02']", "02 Steel Structures & Procurement"),
                ("cement-mining-equipment.html", "a[href*='contact.html?route=03']", "03 Cement & Mining Engineering"),
                ("testing-instruments.html", "a[href*='contact.html?route=04']", "04 Testing & Measurement Equipment"),
                ("insights/structural-steel-rfq-boq-mill-certificate-buyer-checklist.html", ".insight-cta a[href*='contact.html']", "02 Steel Structures & Procurement"),
            ]:
                page.goto(f"{base_url}/{src_page}", wait_until="networkidle")
                page.locator(link_sel).first.click()
                page.wait_for_url("**/contact.html*", timeout=10000)
                page.wait_for_load_state("networkidle")
                assert page.locator("#cRoute").input_value() == expected_val, (
                    f"CTA prefill failed from {src_page}: expected {expected_val}, got {page.locator('#cRoute').input_value()}"
                )

            # 4) Footer verified Bangkok address & COE/DBD verification links across EN/ZH/TH & generated pages
            for fpage in ("index.html", "zh/index.html", "th/index.html", "cases/index.html", "updates/index.html", "insights/index.html"):
                page.goto(f"{base_url}/{fpage}", wait_until="networkidle")
                ft = page.locator("footer.site-footer").inner_text()
                assert "1339" in ft and "10800" in ft, f"Missing Bangkok office address in footer on {fpage}"
                assert "3201/68" in ft and "0105568029775" in ft, f"Missing COE/DBD IDs in footer on {fpage}"
                assert page.locator('footer.site-footer a[href*="coe.or.th"]').count() >= 1, f"Missing coe.or.th link on {fpage}"
                assert page.locator('footer.site-footer a[href*="datawarehouse2.dbd.go.th"]').count() >= 1, f"Missing DBD link on {fpage}"
                assert page.locator('footer.site-footer a[href*="about.html#credentials"]').count() >= 1, f"Missing about#credentials link on {fpage}"

            # 5) Check redirects & exact sitemap membership
            vercel_cfg = json.loads((ROOT / "vercel.json").read_text(encoding="utf-8"))
            redir_map = {r["source"]: r["destination"] for r in vercel_cfg.get("redirects", []) if r.get("statusCode") == 301}
            assert redir_map.get("/powder-equipment.html") == "/cement-mining-equipment.html"
            assert redir_map.get("/zh/powder-equipment.html") == "/zh/cement-mining-equipment.html"
            assert redir_map.get("/th/powder-equipment.html") == "/th/cement-mining-equipment.html"
            assert redir_map.get("/equipment.html") == "/cement-mining-equipment.html"
            sitemap_locs = re.findall(r"<loc>([^<]+)</loc>", (DIST / "sitemap.xml").read_text(encoding="utf-8"))
            base_paths = ("", "about.html", "brochures.html", "cement-mining-equipment.html",
                          "contact.html", "data-centers.html", "insights/", "services/",
                          "steel-procurement.html", "testing-instruments.html", "testing.html", "updates/")
            expected_base_urls = {"https://an-thai.com/" + lang + route
                                  for lang in ("", "zh/", "th/") for route in base_paths}
            expected_article_urls = {"https://an-thai.com/insights/" + f.stem + ".html"
                                     for f in (ROOT / "content" / "insights").glob("*.json")}
            update_records = json.loads((ROOT / "content" / "updates.json").read_text(encoding="utf-8"))["items"]
            expected_update_urls = {"https://an-thai.com/updates/" + u["slug"] + ".html"
                                    for u in update_records if u.get("status") == "published" and u.get("verified") is True}
            expected_urls = expected_base_urls | expected_article_urls | expected_update_urls
            assert len(sitemap_locs) == len(set(sitemap_locs)), "Duplicate sitemap URLs"
            assert set(sitemap_locs) == expected_urls, f"Sitemap mismatch: missing {expected_urls - set(sitemap_locs)}; unexpected {set(sitemap_locs) - expected_urls}"
            for req_loc in (
                "https://an-thai.com/services/",
                "https://an-thai.com/zh/services/",
                "https://an-thai.com/th/services/",
            ):
                assert req_loc in sitemap_locs, f"Missing {req_loc} from sitemap.xml"
            assert "https://an-thai.com/insights.html" not in sitemap_locs, "Unexpected insights.html in sitemap.xml"
            print("PASS: V1.2.1 SSR/no-JS, steel outline, 5-route prefill, footer credentials, redirects & sitemap checks passed.")

            check_credentials_locales(page, base_url)
            page.unroute("**/api/sr-bridge*")
            check_contact_email(page, base_url)

            # 5b) Mobile UX shell parity & layout checks across 320/390/430/768/1024/1440px
            for vw in (1024, 1440):
                dt_ctx = browser.new_context(viewport={"width": vw, "height": 900})
                dt_page = dt_ctx.new_page()
                dt_page.goto(f"{base_url}/index.html", wait_until="networkidle")
                dt_hidden = dt_page.evaluate(
                    """() => ['.m-tabs', '.m-fab', '.m-search-btn'].every(sel => {
                        const el = document.querySelector(sel);
                        return !el || getComputedStyle(el).display === 'none';
                    })"""
                )
                assert dt_hidden, f"Mobile-only UI leaked on desktop {vw}px"
                dt_ctx.close()

            for mw in (320, 390, 430, 768, 900, 1023):
                mob_ctx = browser.new_context(viewport={"width": mw, "height": 844})
                mob_page = mob_ctx.new_page()
                mob_page.goto(f"{base_url}/index.html", wait_until="networkidle")
                metrics = mob_page.evaluate(
                    """() => {
                        window.scrollTo({ top: document.documentElement.scrollHeight, behavior: 'instant' });
                        const tabs = document.querySelector('.m-tabs');
                        const fab = document.querySelector('.m-fab');
                        const footer = document.querySelector('footer.site-footer');
                        const tRect = tabs ? tabs.getBoundingClientRect() : null;
                        const fRect = fab ? fab.getBoundingClientRect() : null;
                        const ftRect = footer ? footer.getBoundingClientRect() : null;
                        const fabTouchesTabs = fRect && tRect ? !(fRect.bottom <= tRect.top || fRect.top >= tRect.bottom || fRect.right <= tRect.left || fRect.left >= tRect.right) : false;
                        const fixedEls = [...document.querySelectorAll('*')].filter(el => {
                            const cs = getComputedStyle(el);
                            return cs.position === 'fixed' && cs.display !== 'none' && el.getBoundingClientRect().width > 0;
                        }).length;
                        return {
                            overflowX: document.documentElement.scrollWidth - window.innerWidth,
                            tabsVisible: Boolean(tabs && getComputedStyle(tabs).display !== 'none'),
                            fabVisible: Boolean(fab && getComputedStyle(fab).display !== 'none'),
                            fabTouchesTabs,
                            fixedEls,
                            footerBottomClearance: ftRect ? window.innerHeight - ftRect.bottom : 0,
                        };
                    }"""
                )
                assert metrics["overflowX"] <= 1, f"Horizontal overflow at {mw}px: {metrics}"
                assert metrics["tabsVisible"] and metrics["fabVisible"], f"Missing .m-tabs/.m-fab at {mw}px: {metrics}"
                assert not metrics["fabTouchesTabs"], f".m-fab overlaps .m-tabs at {mw}px: {metrics}"
                assert metrics["fixedEls"] == 2, f"Unexpected extra fixed control at {mw}px: {metrics}"
                assert metrics["footerBottomClearance"] >= 50, f"Footer clipped under bottom chrome at {mw}px: {metrics}"
                mob_page.evaluate("window.scrollTo({ top: 0, behavior: 'instant' })")
                mob_page.locator("#mobileMenuBtn").click()
                mob_page.wait_for_timeout(150)
                lang_count = mob_page.locator("#mobileLangMount .lang-btn, #mobileLangMount a").count()
                assert lang_count == 3, f"Expected 3 lang controls inside #mobileLangMount at {mw}px, got {lang_count}"
                mob_page.keyboard.press("Escape")
                mob_page.wait_for_timeout(100)
                assert mob_page.locator("#mobileMenuBtn").get_attribute("aria-expanded") == "false"
                assert mob_page.evaluate("document.activeElement && document.activeElement.id") == "mobileMenuBtn", (
                    f"Escape lost focus from #mobileMenuBtn at {mw}px"
                )
                mob_ctx.close()

            ux_ctx = browser.new_context(viewport={"width": 390, "height": 844})
            ux_page = ux_ctx.new_page()
            for svc_route, exp_lang_aria in (
                ("services/index.html", "Language"),
                ("zh/services/index.html", "语言选择"),
                ("th/services/index.html", "เลือกภาษา"),
            ):
                ux_page.goto(f"{base_url}/{svc_route}", wait_until="networkidle")
                assert ux_page.locator(".d2-hub-card").count() == 5, f"Expected 5 .d2-hub-card on {svc_route}"
                assert ux_page.locator(".d2-hub-media img").count() == 5, f"Expected 5 hub thumbnails on {svc_route}"
                assert ux_page.locator(".d2-hub-lead").count() == 0, f"Redundant .d2-hub-lead found on {svc_route}"
                assert ux_page.locator("nav.lang-switch").get_attribute("aria-label") == exp_lang_aria, (
                    f"Wrong lang-switch aria-label on {svc_route}"
                )
            ux_page.goto(f"{base_url}/services/index.html", wait_until="networkidle")
            assert ux_page.locator('a[href*="testing.html#cap-1"]').count() >= 1, "Expected deep-link to testing.html#cap-1 on /services/"

            # Verify detail pages use the reviewed photographs and engineering illustrations
            for loc_prefix in ("", "zh/", "th/"):
                dc_html = (DIST / f"{loc_prefix}data-centers.html").read_text(encoding="utf-8")
                assert "dc-campus-cutaway.webp" in dc_html
                for banned_poster in (
                    "dc-thailand-delivery-architecture.webp",
                    "dc-soft-clay-foundation-verification.webp",
                    "dc-structural-steel-mep-racks-qa.webp",
                ):
                    assert banned_poster not in dc_html, f"Banned text poster {banned_poster} still on {loc_prefix}data-centers.html"

                inst_html = (DIST / f"{loc_prefix}testing-instruments.html").read_text(encoding="utf-8")
                # Sales catalog: exact manufacturer photo/model pairs, not retired generic field photos.
                assert "pit-sensor-on-pile-head.webp" not in inst_html
                ux_page.goto(f"{base_url}/{loc_prefix}testing-instruments.html", wait_until="networkidle")
                assert ux_page.locator(".rs-product").count() == 2
                for model, photo, interval in (
                    ("RS-W(P) II", "rs-wp-ii.webp", "0.8–52,428"),
                    ("RS-HPI(B)", "rs-hpi-b.webp", "1.6–52,428"),
                ):
                    product = ux_page.locator(f'.rs-product[data-product-model="{model}"]')
                    assert product.count() == 1
                    assert product.locator("h3").inner_text() == model
                    assert product.locator("img").get_attribute("src").endswith("/rocksea/" + photo)
                    assert product.locator("dl").inner_text().find(interval) >= 0
                    assert product.locator("a.rs-quote").get_attribute("href").startswith(f"/{loc_prefix}contact.html")
                    assert product.locator("img").evaluate('(e) => getComputedStyle(e).objectFit') == "contain"
                assert "-archive.webp" not in inst_html
                for banned_poster in ("slt-pda-csl-instrument-selection-matrix.webp", "daq-sensor-calibration-architecture.webp"):
                    assert banned_poster not in inst_html, f"Banned text poster {banned_poster} still on {loc_prefix}testing-instruments.html"

                test_html = (DIST / f"{loc_prefix}testing.html").read_text(encoding="utf-8")
                assert "plate-load-jack-dial-gauges.webp" in test_html
                assert "-archive.webp" not in test_html
                assert "sanitized-testing-report-chain.svg" not in test_html

                steel_html = (DIST / f"{loc_prefix}steel-procurement.html").read_text(encoding="utf-8")
                assert "steel-paut-baseplate-detail.webp" in steel_html
                assert "steel-mtc-grade-bolting-checklist.webp" not in steel_html
                assert "paut-weld-flaw-vs-geometric-echo.webp" not in steel_html

            for ins_route, exp_canon in (
                ("insights/index.html", "https://an-thai.com/insights/"),
                ("zh/insights/index.html", "https://an-thai.com/zh/insights/"),
                ("th/insights/index.html", "https://an-thai.com/th/insights/"),
            ):
                ux_page.goto(f"{base_url}/{ins_route}", wait_until="networkidle")
                assert ux_page.locator('[data-i18n="insightsLead"]').count() == 0, f"Generic insightsLead still present on {ins_route}"
                card_cnt = ux_page.locator(".insights-grid .insight-card").count()
                thumb_cnt = ux_page.locator(".insights-grid .insight-card .insight-card__media img").count()
                assert thumb_cnt == card_cnt and card_cnt >= 14, f"Every Discover card needs thumbnail on {ins_route}: {thumb_cnt}/{card_cnt}"
                cover_paths = ux_page.locator(".insights-grid .insight-card .insight-card__media img").evaluate_all("(imgs) => imgs.map(i => i.getAttribute('src'))")
                assert len(set(cover_paths)) == card_cnt, f"Duplicate Feed cover paths: {ins_route}"
                cover_hashes = [__import__("hashlib").sha256((DIST / src.lstrip("/")).read_bytes()).hexdigest() for src in cover_paths]
                assert len(set(cover_hashes)) == card_cnt, f"Duplicate Feed cover bytes: {ins_route}"
                assert all(ux_page.locator(f'[data-sr-feed-id="insight:{slug}"]').count() == 1 for slug in (
                    "instrumented-spun-piles-load-transfer", "belt-conveyor-rfq-route-interface-checklist", "cement-grinding-drive-replacement-interfaces"
                )), f"Missing new source-based article on {ins_route}"
                assert ux_page.locator(".engineering-editorial-note").count() == 0, f"Redundant editorial notice on {ins_route}"
                assert ux_page.locator('link[rel="canonical"]').get_attribute("href") == exp_canon
            for alias_rel, exp_canon in (
                ("insights.html", "https://an-thai.com/insights/"),
                ("zh/insights.html", "https://an-thai.com/zh/insights/"),
                ("th/insights.html", "https://an-thai.com/th/insights/"),
            ):
                assert f'href="{exp_canon}"' in (DIST / alias_rel).read_text(encoding="utf-8"), (
                    f"Discover alias {alias_rel} canonical does not point to {exp_canon}"
                )
            perm_redir = {r["source"]: r["destination"] for r in vercel_cfg.get("redirects", []) if r.get("permanent") is True}
            assert perm_redir.get("/insights.html") == "/insights/"
            assert perm_redir.get("/zh/insights.html") == "/zh/insights/"
            assert perm_redir.get("/th/insights.html") == "/th/insights/"
            ux_page.goto(f"{base_url}/insights/index.html", wait_until="networkidle")
            total_items = ux_page.locator(".insights-grid .insight-card[data-article-units]").count()
            assert total_items >= 5, f"Expected Discover items on /insights/, got {total_items}"
            ux_page.fill("#insightsSearch", "CSL")
            ux_page.wait_for_timeout(150)
            vis_after_search = ux_page.evaluate(
                "() => [...document.querySelectorAll('.insights-grid .insight-card[data-article-units]')].filter(el => !el.hidden).length"
            )
            assert 1 <= vis_after_search < total_items, f"Discover #insightsSearch filter failed: {vis_after_search}/{total_items}"
            ux_page.fill("#insightsSearch", "")
            ux_page.wait_for_timeout(150)
            ux_page.locator('#srFeedFilter > summary').click()
            ux_page.locator('#insightsTypes .filter-btn[data-type-filter="update"]').click()
            ux_page.locator('#srFeedFilterDone').click()
            ux_page.wait_for_timeout(150)
            vis_updates = ux_page.evaluate(
                "() => [...document.querySelectorAll('.insights-grid .insight-card[data-article-units]')].filter(el => !el.hidden).length"
            )
            assert 1 <= vis_updates < total_items, f"Discover #insightsTypes filter failed: {vis_updates}/{total_items}"
            for mode in ("list", "cards"):
                ux_page.locator(f'[data-sr-feed-layout-choice="{mode}"]').click()
                assert ux_page.locator("[data-sr-feed]").get_attribute("data-sr-feed-layout") == mode
                assert ux_page.locator("[data-sr-feed-item]:visible").count() == vis_updates
                assert ux_page.locator('#insightsTypes [data-type-filter="update"]').get_attribute("aria-pressed") == "true"
            ux_page.locator('#srFeedFilter > summary').click()
            ux_page.locator('#insightsTypes [data-type-filter="all"]').click()
            ux_page.locator('#srFeedFilterDone').click()
            assert ux_page.locator("[data-sr-feed-item]:visible").count() == total_items

            ux_ctx.close()
            print("PASS: Mobile UX responsive matrix (320-1440px), zero text posters, schematic SVGs, prominent thumbnails & Discover search verified.")

            # 6) EN/ZH/TH GA4 consent-before-tracking verification (pre-consent drop, post-consent flush, revoke, reject)
            with tempfile.TemporaryDirectory() as tmp_prod_dir:
                tmp_dist = Path(tmp_prod_dir) / "dist"
                shutil.copytree(DIST, tmp_dist)
                inject_script = (
                    "require('./scripts/inject-analytics.cjs')("
                    + json.dumps(str(tmp_dist))
                    + ", { VERCEL_ENV: 'production', NEXT_PUBLIC_GA_MEASUREMENT_ID: 'G-TEST123456', GA4_DEBUG_MODE: 'true' });"
                )
                subprocess.run(["node", "-e", inject_script], cwd=str(ROOT), check=True)

                ga_handler = partial(QuietHandler, directory=str(tmp_dist))
                ga_httpd = socketserver.TCPServer(("127.0.0.1", 0), ga_handler)
                ga_port = ga_httpd.server_address[1]
                threading.Thread(target=ga_httpd.serve_forever, daemon=True).start()
                ga_base = f"http://127.0.0.1:{ga_port}"
                try:
                    for ga_route, allow_txt, off_txt, reject_txt in (
                        ("index.html", "Allow analytics", "Analytics: on — turn off", "Reject analytics"),
                        ("zh/index.html", "允许分析", "分析统计：已开启 — 点击关闭", "拒绝分析"),
                        ("th/index.html", "อนุญาตการวิเคราะห์", "การวิเคราะห์: เปิด — คลิกเพื่อปิด", "ปฏิเสธการวิเคราะห์"),
                    ):
                        # Accept + revoke flow
                        ga_ctx = browser.new_context(viewport={"width": 390, "height": 844})
                        ga_page = ga_ctx.new_page()
                        ga_reqs = []

                        def handle_ga_route(route_obj):
                            if "googletagmanager.com" in route_obj.request.url:
                                ga_reqs.append(route_obj.request.url)
                                route_obj.fulfill(
                                    status=200,
                                    content_type="application/javascript",
                                    body="window.gtag=window.gtag||function(){window.dataLayer=window.dataLayer||[];window.dataLayer.push(arguments);};",
                                )
                            else:
                                route_obj.continue_()

                        ga_page.route("**/*", handle_ga_route)
                        ga_page.goto(f"{ga_base}/{ga_route}?utm_source=chatgpt", wait_until="networkidle")
                        assert not ga_reqs, f"gtag requested before consent on {ga_route}"
                        assert not ga_page.evaluate("Boolean(document.getElementById('ga4-library'))")
                        ga_page.evaluate("window.ANTHAI_TRACK('pre_consent_probe', { step: 'before' })")
                        assert ga_page.evaluate("(window.ANTHAI_PENDING_TRACK || []).length") == 0, (
                            f"Pre-consent event queued on {ga_route}"
                        )

                        ga_page.get_by_role("button", name=allow_txt).click()
                        ga_page.wait_for_function("() => window.ANTHAI_GA_READY === true")
                        ga_page.evaluate(
                            """() => {
                                window.ANTHAI_GA_READY = false;
                                window.ANTHAI_TRACK('post_consent_queued', { step: 'loading' });
                                window.ANTHAI_GA_READY = true;
                                window.ANTHAI_FLUSH_TRACK();
                                window.ANTHAI_TRACK('post_consent_live', { step: 'after' });
                            }"""
                        )

                        events_sent = ga_page.evaluate(
                            """() => (window.dataLayer || [])
                                .filter(item => item && item[0] === 'event')
                                .map(item => item[1])"""
                        )
                        assert "ai_referral" not in events_sent and "pre_consent_probe" not in events_sent, (
                            f"Pre-consent events replayed on {ga_route}: {events_sent}"
                        )
                        assert "post_consent_queued" in events_sent and "post_consent_live" in events_sent, (
                            f"Post-consent events missing on {ga_route}: {events_sent}"
                        )
                        assert len(ga_reqs) == 1

                        # Revoke -> reloads & suppresses gtag
                        ga_page.get_by_role("button", name=off_txt).click()
                        ga_page.wait_for_load_state("networkidle")
                        assert not ga_page.evaluate("Boolean(document.getElementById('ga4-library'))")
                        assert len(ga_reqs) == 1
                        ga_ctx.close()

                        # Fresh reject flow
                        rej_ctx = browser.new_context(viewport={"width": 390, "height": 844})
                        rej_page = rej_ctx.new_page()
                        rej_reqs = []
                        rej_page.route("**/*googletagmanager.com*", lambda r: (rej_reqs.append(r.request.url), r.abort()))
                        rej_page.goto(f"{ga_base}/{ga_route}?utm_source=chatgpt", wait_until="networkidle")
                        rej_page.get_by_role("button", name=reject_txt).click()
                        rej_page.wait_for_timeout(150)
                        rej_page.evaluate("window.ANTHAI_TRACK('post_reject_probe', { step: 'rejected' })")
                        assert not rej_page.evaluate("Boolean(document.getElementById('ga4-library'))")
                        assert not rej_reqs
                        assert rej_page.evaluate("(window.ANTHAI_PENDING_TRACK || []).length") == 0
                        rej_ctx.close()
                    print("PASS: EN/ZH/TH GA4 consent gating verified (zero pre-consent replay, post-consent flush, revoke & reject).")
                finally:
                    ga_httpd.shutdown()

            assert not console_errors, f"Console errors detected: {console_errors}"
            browser.close()
            print(
                f"=== ALL V1.1 RELEASE E2E TESTS PASSED "
                f"({checked} page/viewport checks, 9 mocked email submissions) ==="
            )
    finally:
        httpd.shutdown()


if __name__ == "__main__":
    run_tests()
