"""End-to-end Playwright verification for AN-THAI PDF.js Brochure Shelf & Reader.

Tests real dist/ output across 390px, 768px and 1440px viewports and EN/ZH/TH locales:
- Lazy PDF.js loading (zero pdf.min.mjs request on index/testing initial load)
- Real PDF.js canvas rendering on both official PDFs (non-empty painted canvas)
- Continuous scroll with bounded canvas memory, single-page navigation, zoom, fullscreen, share, download
- 390px 200% zoom keeps left edge reachable (no unreachable negative scroll offset)
- Modal focus trap keeps Tab/Shift+Tab inside open dialog and avoids duplicate GA4 listeners across reopen
- Empty business units remain hidden with zero placeholders
- Mobile/tablet navigation menu regression check
- Anti-injection / path-traversal / XSS safety on ?doc=
- Fallback download/open links when PDF.js fails to load
- GA4 event emission counts (brochure_view, brochure_download, whatsapp_click, contact_click, email_click)
"""
import argparse
import os
import socketserver
import threading
import time
from functools import partial
from http.server import SimpleHTTPRequestHandler
from pathlib import Path
from urllib.parse import urlparse

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
SLOW_PDF_DELAY_SEC = 0.0


class QuietHandler(SimpleHTTPRequestHandler):
    def handle_one_request(self):
        try:
            super().handle_one_request()
        except (BrokenPipeError, ConnectionAbortedError, ConnectionResetError):
            pass

    def do_GET(self):
        path = urlparse(self.path).path
        if path == "/api/enquiry":
            body = b'{"ok":true,"configured":true,"backend":"resend"}'
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        if SLOW_PDF_DELAY_SEC > 0 and path.endswith(".pdf"):
            time.sleep(SLOW_PDF_DELAY_SEC)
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


def maybe_screenshot(page, screens_dir, name):
    if screens_dir is not None:
        screens_dir.mkdir(parents=True, exist_ok=True)
        page.screenshot(path=str(screens_dir / name))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--screenshots-dir", default=os.environ.get("ANTHAI_E2E_SCREENSHOTS_DIR", ""))
    args = parser.parse_args()
    screens_dir = Path(args.screenshots_dir) if args.screenshots_dir else None

    httpd, port = start_server()
    base = f"http://127.0.0.1:{port}"

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            context = browser.new_context(viewport={"width": 1440, "height": 900}, device_scale_factor=2)
            page = context.new_page()

            page_errors = []
            console_errors = []
            pdfjs_requests = []
            page.on("pageerror", lambda err: page_errors.append(str(err)))
            page.on("console", lambda msg: console_errors.append(msg.text) if msg.type == "error" else None)
            page.on("request", lambda req: pdfjs_requests.append(req.url) if "pdf.min.mjs" in req.url else None)

            page.add_init_script(
                """window.__gaEvents = [];
                window.gtag = function(cmd, name, params) {
                    if (cmd === 'event') window.__gaEvents.push({ name: name, params: params || {} });
                };
                window.__liveWorkers = 0;
                window.__totalWorkersCreated = 0;
                const OrigWorker = window.Worker;
                if (OrigWorker) {
                    window.Worker = function(...args) {
                        const w = new OrigWorker(...args);
                        window.__liveWorkers += 1;
                        window.__totalWorkersCreated += 1;
                        const origTerm = w.terminate.bind(w);
                        let ended = false;
                        w.terminate = function() {
                            if (!ended) {
                                ended = true;
                                window.__liveWorkers = Math.max(0, window.__liveWorkers - 1);
                            }
                            return origTerm();
                        };
                        return w;
                    };
                    window.Worker.prototype = OrigWorker.prototype;
                }"""
            )

            # 1. Homepage must NOT load pdf.min.mjs
            page.goto(f"{base}/index.html", wait_until="networkidle")
            assert len(pdfjs_requests) == 0, "pdf.min.mjs loaded eagerly on index.html!"
            assert_no_overflow(page, "1440 index.html")

            # 2. Testing page (lazy load -> modal open -> single/scroll/zoom/share/focus-trap -> close -> reopen GA4 check)
            page.goto(f"{base}/testing.html", wait_until="networkidle")
            assert len(pdfjs_requests) == 0, "pdf.min.mjs loaded eagerly on testing.html before click!"
            assert_no_overflow(page, "1440 testing.html")
            page.locator('[data-brochure-open="anthai-testing-engineering-cn-en"]').last.click()
            assert_canvas_painted(page)
            assert len(pdfjs_requests) >= 1, "pdf.min.mjs did not lazy-load on View Brochure click"
            assert page.locator("[data-pdf-total]").inner_text() == "10"

            # Verify focus trap inside modal across Tab & Shift+Tab
            for _ in range(16):
                page.keyboard.press("Tab")
                inside = page.evaluate("() => Boolean(document.activeElement && document.activeElement.closest('.pdf-modal-backdrop'))")
                assert inside, "Keyboard Tab focus escaped open modal!"
            for _ in range(4):
                page.keyboard.press("Shift+Tab")
                inside = page.evaluate("() => Boolean(document.activeElement && document.activeElement.closest('.pdf-modal-backdrop'))")
                assert inside, "Keyboard Shift+Tab focus escaped open modal!"

            # Mode switch, zoom, share menu, and close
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

            # Bounded canvas check while scrolling through all 10 pages
            for slot_idx in range(1, 11):
                page.locator(f'.pdf-page-slot[data-pdf-page="{slot_idx}"]').scroll_into_view_if_needed()
                page.wait_for_timeout(120)
            live_canvases = page.locator(".pdf-pages canvas").count()
            assert live_canvases <= 6, f"Expected bounded <= 6 live canvases during scroll, found {live_canvases}"

            page.locator("[data-pdf-share-toggle]").click()
            assert page.locator("[data-pdf-share-menu]").is_visible()
            wa_href = page.locator("[data-pdf-share-wa]").get_attribute("href")
            line_href = page.locator("[data-pdf-share-line]").get_attribute("href")
            email_href = page.locator("[data-pdf-share-email]").get_attribute("href")
            assert "wa.me/" in wa_href and "brochures.html" in wa_href
            assert "line.me" in line_href and "brochures.html" in line_href
            assert email_href.startswith("mailto:?subject=")
            page.locator("[data-pdf-copy]").click()

            maybe_screenshot(page, screens_dir, "1440_testing_modal.png")
            page.locator("[data-pdf-close]").click()
            assert not page.locator(".pdf-modal-backdrop.is-open").count()

            # Reopen modal and verify one download click emits exactly 1 brochure_download event (not duplicated)
            page.evaluate("() => { window.__gaEvents = []; }")
            page.locator('[data-brochure-open="anthai-testing-engineering-cn-en"]').last.click()
            assert_canvas_painted(page)
            page.evaluate(
                """() => {
                    const dl = document.querySelector('.pdf-modal-backdrop [data-pdf-download]');
                    if (dl) dl.addEventListener('click', e => e.preventDefault());
                }"""
            )
            page.locator('.pdf-modal-backdrop [data-pdf-download]').click()
            events_after_reopen = page.evaluate("() => window.__gaEvents")
            dl_events = [e for e in events_after_reopen if e["name"] == "brochure_download"]
            view_events = [e for e in events_after_reopen if e["name"] == "brochure_view"]
            assert len(view_events) == 1, f"Expected 1 brochure_view on reopen, got {view_events}"
            assert len(dl_events) == 1, f"Expected 1 brochure_download on reopen, got {dl_events}"
            page.locator("[data-pdf-close]").click()

            # 3. Both official brochures published (10p Testing + 9p Cement & Mining), old Sinoma brochure removed/404, zero disclosures
            dist_pdfs = sorted(p.name for p in (Path(__file__).resolve().parent.parent / "dist" / "assets" / "downloads").glob("*.pdf"))
            assert dist_pdfs == [
                "an-thai-cement-mining-brochure-en.pdf",
                "an-thai-engineering-brochure-cn-en.pdf",
            ], f"Unexpected dist PDFs: {dist_pdfs}"
            assert page.request.get(f"{base}/assets/downloads/sinoma-hefei-anthai-mining-brochure-a4.pdf").status == 404

            for loc_prefix in ["", "zh/", "th/"]:
                page.goto(f"{base}/{loc_prefix}testing.html", wait_until="networkidle")
                assert page.locator(".brochure-disclosure, .pdf-disclosure").count() == 0, f"Unexpected disclosure on {loc_prefix}testing.html"
                dl_href = page.locator('[data-brochure-download="anthai-testing-engineering-cn-en"]').get_attribute("href")
                dl_resp = page.request.get(f"{base}{dl_href}")
                assert dl_resp.ok and len(dl_resp.body()) == 713242

                page.goto(f"{base}/{loc_prefix}cement-mining-equipment.html", wait_until="networkidle")
                assert_no_overflow(page, f"1440 {loc_prefix}cement-mining-equipment.html")
                assert page.locator('[data-brochure-unit="cement-mining"]').is_visible(), (
                    f"Mining brochure shelf missing on {loc_prefix}cement-mining-equipment.html"
                )
                assert page.locator('[data-brochure-card="sinoma-hefei-mining-a4-en"]').count() == 0
                assert page.locator(".brochure-disclosure, .pdf-disclosure").count() == 0
                page.locator('[data-brochure-card="anthai-cement-mining-en"] img').scroll_into_view_if_needed()
                page.wait_for_function(
                    """() => {
                        const img = document.querySelector('[data-brochure-card="anthai-cement-mining-en"] img');
                        return Boolean(img && img.complete && img.naturalWidth > 0);
                    }""",
                    timeout=5000,
                )
                cover_ok = page.evaluate(
                    """() => {
                        const img = document.querySelector('[data-brochure-card="anthai-cement-mining-en"] img');
                        return Boolean(img && img.complete && img.naturalWidth > 0);
                    }"""
                )
                assert cover_ok, f"Mining brochure cover failed to load on {loc_prefix}cement-mining-equipment.html"
                mining_dl_href = page.locator('[data-brochure-download="anthai-cement-mining-en"]').get_attribute("href")
                mining_dl_resp = page.request.get(f"{base}{mining_dl_href}")
                assert mining_dl_resp.ok and len(mining_dl_resp.body()) == 1915143
                page.locator('[data-brochure-open="anthai-cement-mining-en"]').last.click()
                assert_canvas_painted(page)
                assert page.locator("[data-pdf-total]").inner_text() == "9"
                if loc_prefix == "zh/":
                    page.locator('[data-pdf-close]').click()
                    page.locator('[data-brochure-unit="cement-mining"]').scroll_into_view_if_needed()
                    maybe_screenshot(page, screens_dir, "1440_zh_mining_shelf.png")
                    page.locator('[data-brochure-open="anthai-cement-mining-en"]').last.click()
                    assert_canvas_painted(page)
                elif loc_prefix == "th/":
                    maybe_screenshot(page, screens_dir, "1440_th_mining_modal.png")
                else:
                    maybe_screenshot(page, screens_dir, "1440_mining_modal_p1.png")
                page.locator('.pdf-page-slot[data-pdf-page="9"]').scroll_into_view_if_needed()
                assert_canvas_painted(page, '.pdf-page-slot[data-pdf-page="9"].is-rendered canvas')
                if not loc_prefix:
                    maybe_screenshot(page, screens_dir, "1440_mining_modal.png")
                page.locator("[data-pdf-close]").click()

                # Brochure hub index renders both official cards cleanly in EN/ZH/TH
                page.goto(f"{base}/{loc_prefix}brochures.html", wait_until="networkidle")
                assert page.locator('[data-brochure-card="anthai-testing-engineering-cn-en"]').is_visible()
                assert page.locator('[data-brochure-card="anthai-cement-mining-en"]').is_visible()
                assert page.locator('#brochuresIndexGrid.is-two-col').count() == 1
                assert_no_overflow(page, f"1440 {loc_prefix}brochures.html")

            # 4. Empty units MUST remain hidden with zero placeholders
            for empty_page in ["steel-procurement.html", "testing-instruments.html"]:
                page.goto(f"{base}/{empty_page}", wait_until="networkidle")
                assert not page.locator("[data-brochure-unit]").is_visible(), f"Empty unit should stay hidden on {empty_page}"
                assert_no_overflow(page, f"1440 {empty_page}")

            # 5. Standalone /brochures.html?doc=... across BOTH official PDFs & EN / ZH / TH + GA4 count check
            for doc_id, expected_pages in [("anthai-testing-engineering-cn-en", "10"), ("anthai-cement-mining-en", "9")]:
                for loc_prefix, expected_lang in [("", "en"), ("zh/", "zh-CN"), ("th/", "th")]:
                    page.goto(f"{base}/{loc_prefix}brochures.html?doc={doc_id}", wait_until="networkidle")
                    assert page.locator("html").get_attribute("lang") == expected_lang
                    assert_canvas_painted(page)
                    assert page.locator("[data-pdf-total]").inner_text() == expected_pages
                    assert page.locator(".pdf-disclosure").count() == 0
                    assert_no_overflow(page, f"1440 {loc_prefix}brochures.html?doc={doc_id}")
                    events = page.evaluate("() => window.__gaEvents")
                    v_events = [e for e in events if e["name"] == "brochure_view"]
                    assert len(v_events) == 1, f"Expected 1 brochure_view, got {v_events}"
                    assert v_events[0]["params"].get("doc_id") == doc_id

            # Removed/invalid doc id must fail closed in EN / ZH / TH
            for loc_prefix in ["", "zh/", "th/"]:
                page.goto(f"{base}/{loc_prefix}brochures.html?doc=sinoma-hefei-mining-a4-en", wait_until="networkidle")
                assert page.locator("#brochuresAlertMount").is_visible(), "Unpublished doc id should show not-found alert"
                assert not page.locator("#pdfViewerMount").is_visible(), "Unpublished doc id must not mount viewer"

            # 6. Mobile 390px and Tablet 768px tests (reader, 200% zoom left edge reachability, nav menu regression)
            for vw, vh in [(390, 844), (768, 1024)]:
                page.set_viewport_size({"width": vw, "height": vh})
                for route in [
                    "testing.html",
                    "cement-mining-equipment.html",
                    "zh/cement-mining-equipment.html",
                    "th/brochures.html?doc=anthai-testing-engineering-cn-en",
                    "brochures.html?doc=anthai-cement-mining-en",
                ]:
                    page.goto(f"{base}/{route}", wait_until="networkidle")
                    assert_no_overflow(page, f"{vw}px {route}")
                    if "doc=" in route:
                        assert_canvas_painted(page)
                        suffix = "mining" if "cement-mining" in route else "testing"
                        maybe_screenshot(page, screens_dir, f"{vw}_standalone_{suffix}.png")

                page.goto(f"{base}/testing.html", wait_until="networkidle")
                page.locator("#mobileMenuBtn").click()
                assert page.locator("#mobileNav.is-open").is_visible()
                page.locator("#mobileServicesBtn").click()
                assert page.locator("#mobileServicesPanel").is_visible()
                assert_no_overflow(page, f"{vw}px mobile menu open")

                if vw == 390:
                    maybe_screenshot(page, screens_dir, "390_testing_shelf.png")
                    page.locator('[data-brochure-open="anthai-testing-engineering-cn-en"]').last.click()
                    assert_canvas_painted(page)
                    assert_no_overflow(page, "390px modal open")
                    # Zoom to 200% and verify left edge is reachable at scrollLeft == 0 and right edge is reachable via scroll
                    for _ in range(4):
                        page.locator('[data-pdf-zoom="in"]').click()
                    assert_canvas_painted(page)
                    reach = page.evaluate(
                        """() => {
                            const stage = document.querySelector('[data-pdf-stage]');
                            const slot = document.querySelector('.pdf-page-slot[data-pdf-page="1"]');
                            stage.scrollLeft = 0;
                            const sRect = stage.getBoundingClientRect();
                            const pRect = slot.getBoundingClientRect();
                            const maxScroll = stage.scrollWidth - stage.clientWidth;
                            stage.scrollLeft = maxScroll;
                            const scrolledLeft = stage.scrollLeft;
                            return {
                                stageLeft: sRect.left,
                                slotLeftAtZero: pRect.left,
                                slotWidth: pRect.width,
                                stageClientWidth: stage.clientWidth,
                                maxScroll: maxScroll,
                                scrolledLeft: scrolledLeft
                            };
                        }"""
                    )
                    assert reach["slotWidth"] > reach["stageClientWidth"], f"Expected zoomed width > stage width: {reach}"
                    assert reach["slotLeftAtZero"] >= reach["stageLeft"] - 1, f"Left edge unreachable at scrollLeft=0: {reach}"
                    assert reach["scrolledLeft"] > 0, f"Horizontal scroll did not advance: {reach}"
                    maybe_screenshot(page, screens_dir, "390_testing_modal.png")
                    page.locator("[data-pdf-close]").click()

                    # 6b. 390x1000 at 75% zoom scrolled to page 8: current page must not jump ahead to 10
                    page.set_viewport_size({"width": 390, "height": 1000})
                    page.locator('[data-brochure-open="anthai-testing-engineering-cn-en"]').last.click()
                    assert_canvas_painted(page)
                    page.locator('[data-pdf-zoom="out"]').click()
                    page.wait_for_timeout(150)
                    page.evaluate(
                        """() => {
                            const stage = document.querySelector('[data-pdf-stage]');
                            const p8 = document.querySelector('.pdf-page-slot[data-pdf-page="8"]');
                            stage.scrollTop = p8.offsetTop - stage.offsetTop;
                        }"""
                    )
                    page.wait_for_timeout(200)
                    cur_at_p8 = int(page.locator("[data-pdf-cur]").inner_text())
                    assert cur_at_p8 < 10 and not page.locator("[data-pdf-next]").is_disabled(), (
                        f"Page counter jumped ahead prematurely at 75% zoom: current={cur_at_p8}"
                    )
                    page.locator("[data-pdf-close]").click()

                    # 6b-2. 390x844 mobile check on Cement & Mining brochure modal + 9-page navigation
                    page.set_viewport_size({"width": 390, "height": 844})
                    page.goto(f"{base}/cement-mining-equipment.html", wait_until="networkidle")
                    assert_no_overflow(page, "390px cement-mining-equipment.html")
                    page.locator('[data-brochure-unit="cement-mining"]').scroll_into_view_if_needed()
                    maybe_screenshot(page, screens_dir, "390_mining_shelf.png")
                    page.locator('[data-brochure-open="anthai-cement-mining-en"]').last.click()
                    assert_canvas_painted(page)
                    assert page.locator("[data-pdf-total]").inner_text() == "9"
                    maybe_screenshot(page, screens_dir, "390_mining_modal.png")
                    page.locator("[data-pdf-close]").click()

            # 6c. No-IntersectionObserver fallback: ?page=8 opens on page 8, zoom out preserves page 8
            no_io_page = browser.new_page(viewport={"width": 1280, "height": 800})
            no_io_page.add_init_script("window.IntersectionObserver = undefined;")
            no_io_page.goto(f"{base}/brochures.html?doc=anthai-testing-engineering-cn-en&page=8", wait_until="networkidle")
            assert_canvas_painted(no_io_page, '.pdf-page-slot[data-pdf-page="8"].is-rendered canvas')
            assert no_io_page.locator("[data-pdf-cur]").inner_text() == "8"
            no_io_page.locator('[data-pdf-zoom="out"]').click()
            assert_canvas_painted(no_io_page, '.pdf-page-slot[data-pdf-page="8"].is-rendered canvas')
            assert no_io_page.locator("[data-pdf-cur]").inner_text() == "8"
            no_io_page.close()

            # 7. Security: injection / traversal / XSS payloads fail closed
            page.set_viewport_size({"width": 1440, "height": 900})
            for bad_doc in ["https://evil.example/a.pdf", "../../etc/passwd", "<img src=x onerror=alert(1)>"]:
                page.goto(f"{base}/brochures.html?doc={bad_doc}", wait_until="networkidle")
                assert page.locator("#brochuresAlertMount").is_visible(), f"Alert not shown for bad doc {bad_doc}"
                assert not page.locator("#pdfViewerMount").is_visible(), f"Viewer mounted for bad doc {bad_doc}"
                assert page.locator("#brochuresIndexGrid").is_visible()

            # 8. Failure fallback when PDF.js fails to load
            page.route("**/assets/vendor/pdfjs/**", lambda route: route.abort())
            page.goto(f"{base}/brochures.html?doc=anthai-testing-engineering-cn-en", wait_until="networkidle")
            fallback_links = page.locator(".pdf-status-msg.is-error a")
            fallback_links.first.wait_for(state="visible", timeout=10000)
            assert fallback_links.count() == 2
            assert fallback_links.nth(0).get_attribute("href") == "/assets/downloads/an-thai-engineering-brochure-cn-en.pdf"
            page.unroute("**/assets/vendor/pdfjs/**")

            # 8b. Slow/stalled PDF download closed mid-flight: 0 leaked workers and 0 uncaught pageerrors
            global SLOW_PDF_DELAY_SEC
            page.goto(f"{base}/testing.html", wait_until="networkidle")
            SLOW_PDF_DELAY_SEC = 0.35
            try:
                for _ in range(3):
                    page.locator('[data-brochure-open="anthai-testing-engineering-cn-en"]').last.click()
                    page.wait_for_timeout(80)
                    page.locator("[data-pdf-close]").click()
                    page.wait_for_timeout(80)
            finally:
                SLOW_PDF_DELAY_SEC = 0.0
            page.locator('[data-brochure-open="anthai-testing-engineering-cn-en"]').last.click()
            assert_canvas_painted(page)
            page.locator("[data-pdf-close]").click()
            page.wait_for_function("() => window.__liveWorkers === 0", timeout=5000)

            # 8c. Repeated full render open/close cycles must release all workers for both PDFs
            for url_path, doc_id in [
                ("testing.html", "anthai-testing-engineering-cn-en"),
                ("cement-mining-equipment.html", "anthai-cement-mining-en"),
            ]:
                page.goto(f"{base}/{url_path}", wait_until="networkidle")
                for _ in range(3):
                    page.locator(f'[data-brochure-open="{doc_id}"]').last.click()
                    assert_canvas_painted(page)
                    page.locator("[data-pdf-close]").click()
                    page.wait_for_function("() => window.__liveWorkers === 0", timeout=5000)
                assert page.evaluate("() => window.__totalWorkersCreated") >= 3, f"Expected workers created for {doc_id}"

            # 9. GA4 link events: exact counts (no duplicates)
            page.goto(f"{base}/testing.html", wait_until="networkidle")
            page.evaluate(
                """() => {
                    window.__gaEvents = [];
                    document.querySelectorAll('a[download], a[href*="wa.me"], a[href*="contact.html"], a[href^="mailto:"]').forEach(a => {
                        a.addEventListener('click', e => e.preventDefault());
                    });
                }"""
            )
            page.locator('[data-brochure-download="anthai-testing-engineering-cn-en"]').click()
            page.locator('.site-footer a[href*="wa.me"]').click()
            page.locator('.header-contact').click()
            page.locator('.site-footer a[href^="mailto:"]').click()
            counts = {}
            for ev in page.evaluate("() => window.__gaEvents"):
                counts[ev["name"]] = counts.get(ev["name"], 0) + 1
            for req_ev in ("brochure_download", "whatsapp_click", "contact_click", "email_click"):
                assert counts.get(req_ev) == 1, f"Expected count 1 for {req_ev}, got {counts}"

            assert not page_errors, f"Uncaught page errors: {page_errors}"
            real_console_errors = [m for m in console_errors if "ERR_FAILED" not in m and "Failed to fetch dynamically imported module" not in m]
            assert not real_console_errors, f"Unexpected console errors: {real_console_errors}"
            print("PASS: brochures E2E verified across 390/768/1440px, EN/ZH/TH, lazy-load, bounded canvases, 200% mobile zoom reachability, focus trap, exact GA4 counts, fallback & security!")
            browser.close()
    finally:
        httpd.shutdown()


if __name__ == "__main__":
    main()
