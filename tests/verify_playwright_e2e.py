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
            if tag == "nav" and ("nav-desktop" in cls or "at-nav" in cls):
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

            # Verify Testing, Cement & Mining, and Data Centers V1.3 split sections align cleanly side-by-side at 1440px
            split_expectations = [
                ("testing.html", "article.at-split .at-split__grid", [["media", "copy"]] * 4),
                (
                    "cement-mining-equipment.html",
                    "article.at-split .at-split__grid",
                    [["media", "copy"], ["media", "copy"], ["copy", "copy"]],
                ),
                ("data-centers.html", "article.at-split .at-split__grid", [["media", "copy"]] * 4),
            ]
            for split_path, sel, expected_cols in split_expectations:
                page.goto(f"{base_url}/{split_path}", wait_until="networkidle")
                aligned = page.evaluate(
                    """({ selector, expected }) => {
                        const bgImg = getComputedStyle(document.body).backgroundImage;
                        if (bgImg && bgImg !== 'none') return false;
                        const grids = Array.from(document.querySelectorAll(selector));
                        if (grids.length !== expected.length) return false;
                        return grids.every((g, idx) => {
                            const children = Array.from(g.children);
                            if (children.length !== 2) return false;
                            const [expA, expB] = expected[idx];
                            if (!children[0].classList.contains(`at-split__${expA}`)) return false;
                            if (!children[1].classList.contains(`at-split__${expB}`)) return false;
                            const r0 = children[0].getBoundingClientRect();
                            const r1 = children[1].getBoundingClientRect();
                            const sideBySide = (r0.right <= r1.left + 2) || (r1.right <= r0.left + 2);
                            const rowAligned = Math.abs(r0.top - r1.top) < 160;
                            return sideBySide && rowAligned && r0.width > 200 && r1.width > 200 && r0.height > 80 && r1.height > 80;
                        });
                    }""",
                    {"selector": sel, "expected": expected_cols},
                )
                assert aligned, f"V1.3 split side-by-side alignment or expected children check failed on {split_path}"

            # Verify Article prose 720px column & sticky-header scroll offset on #sec-2 TOC jump
            page.goto(f"{base_url}/insights/data-center-foundation-geotechnical-structural-steel-thailand-checklist.html", wait_until="networkidle")
            prose_w = page.evaluate("() => Math.round(document.querySelector('.insight-prose').getBoundingClientRect().width)")
            assert prose_w >= 680, f"Expected ~720px article prose at 1440px, got {prose_w}px"
            page.locator('.at-toc a[href="#sec-2"]').click()
            page.wait_for_function(
                """() => {
                    if (window.location.hash !== '#sec-2') return false;
                    const hdr = document.querySelector('header.at-header').getBoundingClientRect();
                    const h2 = document.getElementById('sec-2').getBoundingClientRect();
                    return window.scrollY > 200 && h2.top >= hdr.bottom && h2.bottom <= window.innerHeight;
                }""",
                timeout=3000,
            )
            toc_ok = page.evaluate("""() => {
                const hdr = document.querySelector('header.at-header').getBoundingClientRect();
                const h2 = document.getElementById('sec-2').getBoundingClientRect();
                return {
                    hash: window.location.hash,
                    scrollY: Math.round(window.scrollY),
                    hdrBottom: Math.round(hdr.bottom),
                    h2Top: Math.round(h2.top),
                    h2Bottom: Math.round(h2.bottom),
                    vh: window.innerHeight,
                };
            }""")
            assert toc_ok["hash"] == "#sec-2", f"Expected #sec-2 hash after TOC click, got {toc_ok}"
            assert toc_ok["scrollY"] > 200, f"Expected viewport scroll after TOC click, got {toc_ok}"
            assert toc_ok["hdrBottom"] <= toc_ok["h2Top"] and toc_ok["h2Bottom"] <= toc_ok["vh"], (
                f"TOC jump #sec-2 outside visible viewport below sticky header: {toc_ok}"
            )

            # Verify V1.3 DC visual revision: campus hero image, real 01 photo, closed FAQs, JSON-LD sync & closed standards
            dc_check_js = """(permitFormToken) => {
                const mainEl = document.querySelector('main');
                const openCount = document.querySelectorAll('main details[open]').length;
                const heroImg = document.querySelector('.at-hero-stack--dc .at-plate img');
                const sec01Img = document.querySelector('#dc-foundations img');
                const visibleChunks = [];
                const walker = document.createTreeWalker(mainEl, NodeFilter.SHOW_TEXT);
                let n;
                while ((n = walker.nextNode())) {
                    const p = n.parentElement;
                    if (!p) continue;
                    if (p.closest('script, style, template')) continue;
                    let hiddenByDetails = false;
                    let cur = p;
                    while (cur) {
                        const d = cur.closest('details');
                        if (!d) break;
                        if (!d.open) {
                            const ownSummary = cur.closest('summary');
                            if (!ownSummary || ownSummary.parentElement !== d) {
                                hiddenByDetails = true;
                                break;
                            }
                        }
                        cur = d.parentElement;
                    }
                    if (hiddenByDetails) continue;
                    const txt = n.nodeValue.trim();
                    if (txt) visibleChunks.push(txt);
                }
                const visibleCopy = visibleChunks.join(' ');
                const hiddenDetails = Array.from(document.querySelectorAll('main details.at-disclosure:not([open]) > .at-disclosure__body'))
                    .map(el => el.textContent || '').join(' ');
                const badAscii = /\\b(ASTM|EN\\s*10204|AWS(?:\\s*D1\\.1(?:\\/D1\\.1M:2025)?)?|AISC|Eurocode|Or\\.1|GB)\\b/;
                const badThai = /(?<![\\u0E00-\\u0E7F0-9.])อ\\.1(?![\\u0E00-\\u0E7F0-9.])/;
                const faq2SummaryEl = document.querySelector('#dc-faq details:nth-of-type(2) summary');
                const faq2AnswerEl = document.querySelector('#dc-faq details:nth-of-type(2) .at-disclosure__body');
                const faq2Summary = faq2SummaryEl ? faq2SummaryEl.textContent.trim() : '';
                const faq2Answer = faq2AnswerEl ? faq2AnswerEl.textContent.trim() : '';
                let ldQ2 = null;
                let ldA2 = null;
                for (const s of document.querySelectorAll('script[type="application/ld+json"]')) {
                    try {
                        const data = JSON.parse(s.textContent);
                        const faqNode = (data['@graph'] || []).find(node => node['@type'] === 'FAQPage');
                        if (faqNode && faqNode.mainEntity && faqNode.mainEntity[1]) {
                            ldQ2 = (faqNode.mainEntity[1].name || '').trim();
                            ldA2 = ((faqNode.mainEntity[1].acceptedAnswer || {}).text || '').trim();
                        }
                    } catch (e) {}
                }
                const reqChecks = [
                    /\\bASTM\\b/.test(hiddenDetails),
                    /\\bEN\\s*10204\\b/.test(hiddenDetails),
                    /(?<![A-Za-z0-9.])AWS\\s*D1\\.1(?![A-Za-z0-9.])/.test(hiddenDetails),
                    /\\bAISC\\b/.test(hiddenDetails),
                    /\\bEurocode\\b/.test(hiddenDetails),
                    permitFormToken === 'Or.1'
                        ? /\\bOr\\.1\\b/.test(hiddenDetails)
                        : /(?<![\\u0E00-\\u0E7F0-9.])อ\\.1(?![\\u0E00-\\u0E7F0-9.])/.test(hiddenDetails),
                ];
                return {
                    openCount,
                    heroSrc: heroImg ? (heroImg.currentSrc || heroImg.getAttribute('src')) : '',
                    heroLoaded: heroImg ? (heroImg.complete && heroImg.naturalWidth > 0) : false,
                    sec01Src: sec01Img ? (sec01Img.currentSrc || sec01Img.getAttribute('src')) : '',
                    sec01Loaded: sec01Img ? (sec01Img.complete && sec01Img.naturalWidth > 0) : false,
                    badMatch: (visibleCopy.match(badAscii) || visibleCopy.match(badThai) || [null])[0],
                    faq2HasCode: badAscii.test(faq2Summary) || badThai.test(faq2Summary),
                    hiddenHasCodes: reqChecks.every(Boolean),
                    reqChecks,
                    ldSynced: faq2Summary === ldQ2 && faq2Answer === ldA2 && ldA2.includes('AISC'),
                    faq2Summary,
                    ldQ2,
                    faq2Answer,
                    ldA2,
                };
            }"""
            page.goto(f"{base_url}/data-centers.html", wait_until="networkidle")
            dc_desktop = page.evaluate(dc_check_js, "Or.1")
            assert dc_desktop["openCount"] == 0, f"Expected 0 open <details> on data-centers load: {dc_desktop}"
            assert "dc-campus-hero-" in dc_desktop["heroSrc"] and dc_desktop["heroLoaded"], (
                f"Expected campus concept hero image loaded on DC page: {dc_desktop}"
            )
            assert "static-field-photo.webp" in dc_desktop["sec01Src"] and dc_desktop["sec01Loaded"], (
                f"Expected real static field photo loaded on Section 01: {dc_desktop}"
            )
            assert dc_desktop["badMatch"] is None and not dc_desktop["faq2HasCode"], (
                f"Expected zero exposed standard codes on visible DC copy/summaries: {dc_desktop}"
            )
            assert dc_desktop["hiddenHasCodes"], (
                f"Expected exact technical standard codes preserved inside collapsed <details>: {dc_desktop}"
            )
            assert dc_desktop["ldSynced"], (
                f"Expected EN JSON-LD FAQ Q2/A2 to match visible FAQ summary and answer: {dc_desktop}"
            )

            # Verify Brochure PDF viewer & download asset reachability
            page.goto(f"{base_url}/brochures.html?doc=anthai-testing-engineering-cn-en", wait_until="networkidle")
            page.locator(".pdf-canvas").first.wait_for(state="visible", timeout=15000)
            dl_href = page.locator('a[download][href$=".pdf"]').first.get_attribute("href")
            assert dl_href and "/assets/downloads/" in dl_href
            pdf_ok = page.evaluate(f"fetch('{dl_href}', {{method: 'HEAD'}}).then(r => r.ok)")
            assert pdf_ok, f"Brochure download failed: {dl_href}"

            page.set_viewport_size({"width": 390, "height": 844})
            for dc_mob_route, permit_tok in [
                ("data-centers.html", "Or.1"),
                ("zh/data-centers.html", "Or.1"),
                ("th/data-centers.html", "อ.1"),
            ]:
                page.goto(f"{base_url}/{dc_mob_route}", wait_until="networkidle")
                fold = page.evaluate("""() => {
                    const plate = document.querySelector('.at-hero-stack--dc .at-plate');
                    const img = plate ? plate.querySelector('img') : null;
                    const rect = plate ? plate.getBoundingClientRect() : null;
                    return {
                        bottom: rect ? Math.round(rect.bottom) : 9999,
                        top: rect ? Math.round(rect.top) : 9999,
                        vh: window.innerHeight,
                        src: img ? (img.currentSrc || img.getAttribute('src')) : '',
                        loaded: img ? (img.complete && img.naturalWidth > 0) : false,
                    };
                }""")
                assert "dc-campus-hero-4x3-" in fold["src"] and fold["loaded"], (
                    f"Expected 4:3 mobile campus hero loaded on {dc_mob_route}: {fold}"
                )
                assert fold["bottom"] <= fold["vh"], (
                    f"Expected DC mobile hero completely inside 390x844 first fold on {dc_mob_route}: {fold}"
                )
                dc_loc = page.evaluate(dc_check_js, permit_tok)
                assert dc_loc["openCount"] == 0, f"Expected 0 open <details> on {dc_mob_route}: {dc_loc}"
                assert dc_loc["badMatch"] is None and not dc_loc["faq2HasCode"], (
                    f"Expected zero exposed standard codes on visible copy/summaries on {dc_mob_route}: {dc_loc}"
                )
                assert dc_loc["hiddenHasCodes"], (
                    f"Expected exact standard codes preserved inside collapsed <details> on {dc_mob_route}: {dc_loc}"
                )
                assert dc_loc["ldSynced"], (
                    f"Expected JSON-LD FAQ Q2/A2 to match rendered FAQ Q2/A2 on {dc_mob_route}: {dc_loc}"
                )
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

            # 5) Check vercel.json redirects & 49-URL sitemap integrity
            vercel_cfg = json.loads((ROOT / "vercel.json").read_text(encoding="utf-8"))
            redir_map = {r["source"]: r["destination"] for r in vercel_cfg.get("redirects", []) if r.get("statusCode") == 301}
            assert redir_map.get("/powder-equipment.html") == "/cement-mining-equipment.html"
            assert redir_map.get("/zh/powder-equipment.html") == "/zh/cement-mining-equipment.html"
            assert redir_map.get("/th/powder-equipment.html") == "/th/cement-mining-equipment.html"
            assert redir_map.get("/equipment.html") == "/cement-mining-equipment.html"
            sitemap_locs = re.findall(r"<loc>([^<]+)</loc>", (DIST / "sitemap.xml").read_text(encoding="utf-8"))
            assert len(sitemap_locs) == 49, f"Expected 49 sitemap URLs, got {len(sitemap_locs)}"
            print("PASS: V1.2.1 SSR/no-JS, steel outline, 5-route prefill, footer credentials, redirects & sitemap checks passed.")

            check_credentials_locales(page, base_url)
            page.unroute("**/api/sr-bridge*")
            check_contact_email(page, base_url)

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

            # V1.4 asset provenance, progressive disclosure, privacy & 320px responsive gate
            leak_patterns = [
                r"drive\.google\.com/drive/folders/",
                r"[A-Za-z]:\\{1,2}(?:Users|AgentWorkspaces)\\{1,2}",
                r"BEGIN PRIVATE KEY",
                r"re_[A-Za-z0-9]{20,}",
            ]
            denylist_file = os.environ.get("ANTHAI_LEAK_DENYLIST_FILE", "").strip()
            if denylist_file:
                dp = Path(denylist_file)
                assert dp.is_file(), f"Configured ANTHAI_LEAK_DENYLIST_FILE does not exist: {denylist_file}"
                extra_rules = json.loads(dp.read_text(encoding="utf-8"))
                assert isinstance(extra_rules, list) and extra_rules, "Configured ANTHAI_LEAK_DENYLIST_FILE must be a non-empty JSON array"
                leak_patterns.extend(extra_rules)
            # Synthetic negative self-test for generic leak detector
            assert any(
                re.search(pat, "synthetic Z:\\Users\\demo\\file", flags=re.IGNORECASE)
                for pat in leak_patterns
            )
            for dist_html in sorted(DIST.rglob("*.html")):
                rel_html = dist_html.relative_to(DIST).as_posix()
                html_text = dist_html.read_text(encoding="utf-8")
                for idx, pat in enumerate(leak_patterns, start=1):
                    assert not re.search(pat, html_text, flags=re.IGNORECASE), (
                        f"Confidential/private denylist rule #{idx} matched in public HTML {rel_html}"
                    )

            v14_320_routes = [
                "index.html",
                "testing.html",
                "steel-procurement.html",
                "cement-mining-equipment.html",
                "testing-instruments.html",
                "data-centers.html",
                "cases/index.html",
                "about.html",
                "contact.html",
                "zh/testing.html",
                "th/testing.html",
            ]
            ctx320 = browser.new_context(viewport={"width": 320, "height": 740})
            ctx320.on("pageerror", lambda err: console_errors.append(f"320px pageerror: {err}"))
            page320 = ctx320.new_page()
            for r320 in v14_320_routes:
                page320.goto(f"{base_url}/{r320}", wait_until="networkidle")
                page320.evaluate("""async () => {
                    const imgs = Array.from(document.querySelectorAll('img'));
                    for (const img of imgs) {
                        img.scrollIntoView({ block: 'center', behavior: 'instant' });
                        const deadline = Date.now() + 2500;
                        while ((!img.complete || img.naturalWidth === 0) && Date.now() < deadline) {
                            await new Promise(r => setTimeout(r, 40));
                        }
                    }
                    window.scrollTo(0, 0);
                }""")
                page320.wait_for_timeout(120)
                metrics320 = page320.evaluate("""() => {
                    const imgs = Array.from(document.querySelectorAll('img')).filter(img => {
                        const cs = getComputedStyle(img);
                        return cs.display !== 'none' && cs.visibility !== 'hidden' && img.getClientRects().length > 0;
                    });
                    const broken = imgs.filter(img => !img.complete || img.naturalWidth === 0).map(img => img.getAttribute('src'));
                    return {
                        scrollW: document.documentElement.scrollWidth,
                        innerW: window.innerWidth,
                        broken,
                    };
                }""")
                assert metrics320["scrollW"] <= metrics320["innerW"] + 1, (
                    f"320px horizontal overflow on {r320}: {metrics320}"
                )
                assert not metrics320["broken"], f"Broken images at 320px on {r320}: {metrics320['broken']}"
            ctx320.close()

            ctx14 = browser.new_context(viewport={"width": 1440, "height": 900})
            ctx14.on("pageerror", lambda err: console_errors.append(f"V1.4 1440px pageerror: {err}"))
            p14 = ctx14.new_page()

            home_img_reqs = []
            p14.on("request", lambda req: home_img_reqs.append(req.url) if "owner-kentledge-load-test" in req.url else None)
            p14.goto(f"{base_url}/index.html", wait_until="networkidle")
            home_check = p14.evaluate("""() => {
                const heroImg = document.querySelector('.at-hero-plate img');
                const allSrc = Array.from(document.querySelectorAll('img')).map(i => i.currentSrc || i.getAttribute('src') || '');
                const preloads = Array.from(document.querySelectorAll('link[rel="preload"][as="image"]')).map(l => ({
                    type: l.getAttribute('type') || '',
                    href: l.getAttribute('href') || '',
                }));
                return {
                    heroSrc: heroImg ? (heroImg.currentSrc || heroImg.getAttribute('src') || '') : '',
                    legacyHits: allSrc.filter(s => /hero-engineering|cement-mining\\.webp|field-instruments\\.webp/.test(s)),
                    hasCasesLink: Boolean(document.querySelector('a[href$="/cases/index.html"]')),
                    preloads,
                };
            }""")
            assert "owner-kentledge-load-test" in home_check["heroSrc"], f"Unexpected home hero asset: {home_check}"
            assert not home_check["legacyHits"], f"Legacy AI covers still rendered on home: {home_check['legacyHits']}"
            assert home_check["hasCasesLink"], "Home page missing /cases/index.html link"
            assert home_check["preloads"] and all(p["type"] == "image/avif" and p["href"].endswith(".avif") for p in home_check["preloads"]), (
                f"Home hero preloads must match AVIF source: {home_check['preloads']}"
            )
            assert not any(u.endswith(".webp") for u in home_img_reqs), (
                f"Expected zero redundant WebP hero download alongside AVIF preload: {home_img_reqs}"
            )

            for t_route, expected_h2, expected_step1_prefix in [
                ("testing.html", "Test Methods, Measurements & Key Limitations", "Raw Logs & Calibration:"),
                ("zh/testing.html", "检测方法、测量目标与关键前置边界", "原始记录与标定："),
                ("th/testing.html", "ตารางเปรียบเทียบวิธีทดสอบ สิ่งที่วัดได้ และข้อจำกัดหลัก", "บันทึกภาคสนามและการสอบเทียบ:"),
            ]:
                p14.goto(f"{base_url}/{t_route}", wait_until="networkidle")
                p14.locator("#testing-report-examples .at-diagram-frame img").scroll_into_view_if_needed()
                p14.wait_for_timeout(150)
                t_state = p14.evaluate("""() => {
                    const h2 = document.querySelector('#testingMatrixHeading');
                    const rows = document.querySelectorAll('#testing-methods-matrix tbody tr');
                    const svgImg = document.querySelector('#testing-report-examples .at-diagram-frame img');
                    const steps = Array.from(document.querySelectorAll('#testingDiagramSteps li')).map(li => li.innerText.trim());
                    const ccLink = document.querySelector('#testing-ground-evidence a[href*="creativecommons.org/licenses/by-sa/4.0"]');
                    const wmLink = document.querySelector('#testing-ground-evidence a[href*="Danish_triaxial_shear_test_apparatus"]');
                    const tile3Text = document.querySelector('#testing-ground-evidence a[href*="creativecommons.org"]')?.closest('p')?.innerText || '';
                    return {
                        hasGroundEvidence: Boolean(document.querySelector('#testing-ground-evidence')),
                        hasDecision: Boolean(document.querySelector('#testing-decision')),
                        h2Text: h2 ? h2.textContent.trim() : '',
                        rowCount: rows.length,
                        svgSrc: svgImg ? (svgImg.currentSrc || svgImg.getAttribute('src') || '') : '',
                        svgLoaded: svgImg ? (svgImg.complete && svgImg.naturalWidth > 0) : false,
                        steps,
                        hasCcBySaLinks: Boolean(ccLink && wmLink) && /WebP/i.test(tile3Text),
                    };
                }""")
                assert t_state["hasGroundEvidence"] and t_state["hasDecision"], f"Missing testing sections on {t_route}: {t_state}"
                assert t_state["h2Text"] == expected_h2, f"Locale heading mismatch on {t_route}: {t_state}"
                assert t_state["rowCount"] == 5 and "sanitized-testing-report-chain.svg" in t_state["svgSrc"] and t_state["svgLoaded"], (
                    f"Testing matrix or report schematic failed on {t_route}: {t_state}"
                )
                assert len(t_state["steps"]) == 4 and expected_step1_prefix in t_state["steps"][0], (
                    f"Localized testing report text steps missing on {t_route}: {t_state['steps']}"
                )
                assert t_state["hasCcBySaLinks"], f"CC BY-SA 4.0 full attribution links/mod notice missing on {t_route}: {t_state}"

            p14.goto(f"{base_url}/steel-procurement.html", wait_until="networkidle")
            steel_det = p14.locator("#main-content details.at-disclosure").first
            assert not steel_det.evaluate("el => el.hasAttribute('open')"), "Steel hero disclosure must start closed"
            steel_det.locator("summary").click()
            assert steel_det.evaluate("el => el.hasAttribute('open')") and "EN 10204 3.1" in steel_det.inner_text()

            for cm_route, expected_cm_step1 in [
                ("cement-mining-equipment.html", "Feed & Crush:"),
                ("zh/cement-mining-equipment.html", "原料喂料与破碎："),
                ("th/cement-mining-equipment.html", "ป้อนวัตถุดิบและบดย่อย:"),
            ]:
                p14.goto(f"{base_url}/{cm_route}", wait_until="networkidle")
                p14.locator("#cm-process-schematic .at-diagram-frame img").scroll_into_view_if_needed()
                p14.wait_for_timeout(150)
                cm_state = p14.evaluate("""() => {
                    const svgImg = document.querySelector('#cm-process-schematic .at-diagram-frame img');
                    const srcs = Array.from(document.querySelectorAll('img')).map(i => i.getAttribute('src') || '');
                    const steps = Array.from(document.querySelectorAll('#cmDiagramSteps li')).map(li => li.innerText.trim());
                    return {
                        hasPlant: srcs.some(s => s.includes('mining-crushing-silo-plant')),
                        hasMill: srcs.some(s => s.includes('cement-grinding-mill-hall')),
                        hasConveyor: srcs.some(s => s.includes('conveyor-gallery-erection')),
                        svgOk: svgImg ? (svgImg.getAttribute('src') || '').includes('cement-grinding-circuit-flow.svg') && svgImg.complete && svgImg.naturalWidth > 0 : false,
                        steps,
                    };
                }""")
                assert cm_state["hasPlant"] and cm_state["hasMill"] and cm_state["hasConveyor"] and cm_state["svgOk"], (
                    f"Cement & mining V1.4 asset/diagram check failed on {cm_route}: {cm_state}"
                )
                assert len(cm_state["steps"]) == 5 and expected_cm_step1 in cm_state["steps"][0], (
                    f"Localized cement flow text steps missing on {cm_route}: {cm_state['steps']}"
                )

            p14.goto(f"{base_url}/testing-instruments.html", wait_until="networkidle")
            p14.locator("#instr-specs-table").scroll_into_view_if_needed()
            p14.wait_for_timeout(150)
            ins_state = p14.evaluate("""() => {
                const text = document.querySelector('#instr-specs-table')?.innerText || '';
                const srcs = Array.from(document.querySelectorAll('img')).map(i => i.getAttribute('src') || '');
                return {
                    hasPda: srcs.some(s => s.includes('instrument-pda-analyzer')),
                    hasPit: srcs.some(s => s.includes('instrument-pit-tester')),
                    hasCsl: srcs.some(s => s.includes('instrument-csl-ultrasonic')),
                    hasInclin: srcs.some(s => s.includes('instrument-array-inclinometer')),
                    hasModels: text.includes('JCQ-503BS / JCQ-650 / JCQ-780') && text.includes('RS-WP(II)') && text.includes('RS-HPI'),
                };
            }""")
            assert all(ins_state.values()), f"Testing instruments V1.4 check failed: {ins_state}"

            p14.goto(f"{base_url}/about.html", wait_until="networkidle")
            about_office = p14.evaluate("() => Array.from(document.querySelectorAll('img')).some(i => (i.getAttribute('src') || '').includes('anthai-office-bangkok'))")
            assert about_office, "About page missing real anthai-office-bangkok image"
            prov_det = p14.locator("details#asset-provenance").first
            assert not prov_det.evaluate("el => el.hasAttribute('open')"), "About #asset-provenance disclosure must start closed"
            prov_det.locator("summary").click()
            assert prov_det.evaluate("el => el.hasAttribute('open')")
            assert (
                p14.locator("details#asset-provenance a[href*='creativecommons.org/licenses/by-sa/4.0']").count() >= 2
                and p14.locator("details#asset-provenance a[href*='creativecommons.org/licenses/by-sa/3.0']").count() >= 1
                and p14.locator("details#asset-provenance a[href*='Danish_triaxial_shear_test_apparatus']").count() == 1
                and p14.locator("details#asset-provenance a[href*='Baustelle-H%C3%B6lzla-Rebar-6228085']").count() == 1
                and p14.locator("details#asset-provenance a[href*='Rotary_Bored_Piling.jpg']").count() == 1
                and p14.locator("details#asset-provenance a[href*='Diamond_core_hole_saw']").count() == 1
                and "WebP" in prov_det.inner_text()
            )

            for c_route, expected_tier1, expected_case_step1 in [
                ("cases/index.html", "AN-THAI Direct Contract Deliverables (NDA Protected)", "Raw Logs & Calibration"),
                ("zh/cases/index.html", "安泰工程直接合同与报告治理（受保密协议保护）", "原始记录与标定"),
                ("th/cases/index.html", "ระบบกำกับคุณภาพและรายงานทดสอบมาตรฐาน (คุ้มครองภายใต้ NDA)", "บันทึกภาคสนามและการสอบเทียบ"),
            ]:
                p14.goto(f"{base_url}/{c_route}", wait_until="networkidle")
                p14.locator("#case-taxonomy img").first.scroll_into_view_if_needed()
                p14.wait_for_timeout(150)
                c_state = p14.evaluate("""() => {
                    const tax = document.querySelector('#case-taxonomy');
                    const imgs = tax ? Array.from(tax.querySelectorAll('img')) : [];
                    const steps = Array.from(document.querySelectorAll('#caseDiagramSteps li')).map(li => li.innerText.trim());
                    return {
                        text: tax ? tax.innerText : '',
                        broken: imgs.filter(i => !i.complete || i.naturalWidth === 0).map(i => i.getAttribute('src')),
                        count: imgs.length,
                        steps,
                    };
                }""")
                assert expected_tier1 in c_state["text"], f"Case taxonomy Tier 01 missing on {c_route}: {c_state['text'][:200]}"
                assert c_state["count"] >= 3 and not c_state["broken"], f"Case taxonomy media check failed on {c_route}: {c_state}"
                assert len(c_state["steps"]) == 4 and expected_case_step1 in c_state["steps"][0], (
                    f"Cases localized workflow steps missing on {c_route}: {c_state['steps']}"
                )

            ctx14.close()
            print("PASS: V1.4 real-asset coverage, trilingual matrices/diagrams, progressive disclosures, 320px responsiveness & privacy checks passed.")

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
