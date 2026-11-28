import functools
import http.server
import json
import os
import sys
import threading
from playwright.sync_api import sync_playwright

EXTERNAL_KIT_DIR = os.environ.get(
    "EXTERNAL_KIT_DIR",
    r"C:\Users\Admin\Documents\Codex\2026-11-20\i-was-to-give-you-the\outputs\portfolio-projects-redesign",
)
RECEIPTS_DIR = os.path.join(EXTERNAL_KIT_DIR, "receipts")
SCREENSHOTS_DIR = os.path.join(RECEIPTS_DIR, "screenshots")
os.makedirs(SCREENSHOTS_DIR, exist_ok=True)

DIST_DIR = os.path.abspath(os.path.join(os.getcwd(), "dist"))
if not os.path.isdir(DIST_DIR):
    print(f"ERROR: dist directory not found at {DIST_DIR}", flush=True)
    sys.exit(1)

EXPECTED_PROJECTS = [
    (1, "InsightScraper (SaaS Foundry)", "https://insight-scraper.vercel.app/", "https://github.com/BradleyXiX/Insight-Scraper"),
    (2, "SupportGenius AI", "https://supportgenius-ai.onrender.com/", "https://github.com/BradleyXiX/supportgeniusai"),
    (3, "Showtime", "https://showtime-client-navy.vercel.app/", "https://github.com/BradleyXiX/showtime"),
    (4, "DataTurf", "https://data-turf.vercel.app/?demo=true", "https://github.com/BradleyXiX/dataturf"),
    (5, "ClearGig", "https://clear-gig.vercel.app/showcase", "https://github.com/BradleyXiX/Cleargig"),
]


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        pass

    def copyfile(self, source, outputfile):
        try:
            super().copyfile(source, outputfile)
        except (BrokenPipeError, ConnectionAbortedError, ConnectionResetError):
            pass


handler = functools.partial(QuietHandler, directory=DIST_DIR)
httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
PORT = httpd.server_address[1]
threading.Thread(target=httpd.serve_forever, daemon=True).start()
print(f"[MATRIX] Threaded loopback server serving {DIST_DIR} on http://127.0.0.1:{PORT}", flush=True)

results = {"browser": {}, "checks": {}}
browser = None
try:
    with sync_playwright() as p:
        launch_args = ["--use-gl=angle", "--use-angle=d3d11"]
        browser = p.chromium.launch(headless=True, args=launch_args)
        results["browser"]["version"] = browser.version
        results["browser"]["args"] = launch_args
        print(f"[MATRIX] Chromium {browser.version} args={launch_args}", flush=True)

        # -----------------------------------------------------------------
        # 1. DESKTOP 1440x1000: Direct Fragment, Navbar Anchor, Neighbors, All 5 Projects
        # -----------------------------------------------------------------
        print("\n=== 1. Desktop 1440x1000: Anchor Offset, Neighbors & All 5 Projects ===", flush=True)
        page = browser.new_page(viewport={"width": 1440, "height": 1000})
        page.set_default_timeout(15000)
        page.set_default_navigation_timeout(15000)
        page.goto(f"http://127.0.0.1:{PORT}/#Projects", wait_until="load")
        page.wait_for_selector("#Projects")
        page.wait_for_timeout(400)

        gl_info = page.evaluate("""() => {
            const c = document.createElement('canvas');
            const gl = c.getContext('webgl') || c.getContext('experimental-webgl');
            if (!gl) return { renderer: 'none' };
            const dbg = gl.getExtension('WEBGL_debug_renderer_info');
            return {
                vendor: dbg ? gl.getParameter(dbg.UNMASKED_VENDOR_WEBGL) : gl.getParameter(gl.VENDOR),
                renderer: dbg ? gl.getParameter(dbg.UNMASKED_RENDERER_WEBGL) : gl.getParameter(gl.RENDERER),
            };
        }""")
        results["browser"]["webgl"] = gl_info
        print(f" WebGL backend: {gl_info}", flush=True)

        # Verify direct fragment load does not obscure kicker or heading behind fixed navbar
        anchor_direct = page.evaluate("""() => {
            const nav = document.querySelector('.fixed.top-0');
            const kicker = document.querySelector('#Projects .projects-kicker');
            const heading = document.querySelector('#Projects h2');
            return {
                navBottom: Math.round(nav.getBoundingClientRect().bottom),
                kickerTop: Math.round(kicker.getBoundingClientRect().top),
                headingTop: Math.round(heading.getBoundingClientRect().top),
                scrollMarginTop: getComputedStyle(document.querySelector('#Projects')).scrollMarginTop,
            };
        }""")
        print(f" Direct #Projects anchor bounds (1440): {anchor_direct}", flush=True)
        assert anchor_direct["kickerTop"] >= anchor_direct["navBottom"], f"Kicker obscured by navbar: {anchor_direct}"
        assert anchor_direct["kickerTop"] < 150, f"Direct #Projects fragment did not scroll section into view: {anchor_direct}"
        assert anchor_direct["headingTop"] >= anchor_direct["navBottom"], f"Heading obscured by navbar: {anchor_direct}"

        # Capture clean 1440x1000 settled screenshot (Project 1 active, complete heading visible)
        shot_1440 = os.path.join(SCREENSHOTS_DIR, "task06-desktop-1440x1000.png")
        page.screenshot(path=shot_1440)
        print(f" Saved: {shot_1440}", flush=True)

        # Verify navbar link activation from top of page
        page.evaluate("window.scrollTo(0, 0)")
        page.wait_for_timeout(150)
        page.locator('nav a[href="#Projects"]').first.click()
        page.wait_for_timeout(300)
        anchor_nav = page.evaluate("""() => {
            const nav = document.querySelector('.fixed.top-0');
            const kicker = document.querySelector('#Projects .projects-kicker');
            const heading = document.querySelector('#Projects h2');
            return {
                navBottom: Math.round(nav.getBoundingClientRect().bottom),
                kickerTop: Math.round(kicker.getBoundingClientRect().top),
                headingTop: Math.round(heading.getBoundingClientRect().top),
            };
        }""")
        print(f" Navbar click #Projects bounds (1440): {anchor_nav}", flush=True)
        assert anchor_nav["kickerTop"] >= anchor_nav["navBottom"], f"Navbar click obscured kicker: {anchor_nav}"
        assert anchor_nav["headingTop"] >= anchor_nav["navBottom"], f"Navbar click obscured heading: {anchor_nav}"

        # Neighboring sections preservation (without submitting contact form)
        neighbors = page.evaluate("""() => {
            const ids = ['Home', 'About', 'Projects', 'Contact'];
            return ids.map(id => {
                const el = document.getElementById(id);
                return { id, exists: !!el, height: el ? Math.round(el.getBoundingClientRect().height) : 0 };
            });
        }""")
        print(f" Neighboring sections: {neighbors}", flush=True)
        assert all(n["exists"] and n["height"] > 100 for n in neighbors), f"Missing or collapsed section: {neighbors}"

        # Exercise all 5 projects & verify links, single active panel, and unobstructed hit-testing
        for pid, title, expected_href, expected_source in EXPECTED_PROJECTS:
            page.evaluate(f"document.querySelector('#project-trigger-{pid}').click()")
            page.wait_for_function(
                f"() => document.querySelector('#project-panel-{pid}').closest('.projects-gallery-item').getBoundingClientRect().width > 500",
                timeout=3000,
            )
            active_count = len(page.query_selector_all(".projects-gallery-item.is-active"))
            assert active_count == 1, f"Expected 1 active panel for project {pid}, got {active_count}"
            info = page.evaluate(f"""() => {{
                const panel = document.querySelector('#project-panel-{pid}');
                const primary = panel.querySelector('.projects-action-btn-primary');
                const secondary = panel.querySelector('.projects-action-btn-secondary');
                primary.scrollIntoView({{ block: 'center', behavior: 'instant' }});
                const pr = primary.getBoundingClientRect();
                const hit = document.elementFromPoint(pr.left + pr.width / 2, pr.top + pr.height / 2);
                const img = panel.querySelector('img');
                const itemW = Math.round(panel.closest('.projects-gallery-item').getBoundingClientRect().width);
                return {{
                    href: primary.getAttribute('href'),
                    source: secondary.getAttribute('href'),
                    hitOk: primary.contains(hit),
                    imgComplete: img ? img.complete && img.naturalWidth > 0 : false,
                    itemW,
                }};
            }}""")
            assert info["href"] == expected_href, f"Project {pid} href mismatch: {info['href']}"
            assert info["source"] == expected_source, f"Project {pid} source mismatch: {info['source']}"
            assert info["hitOk"], f"Project {pid} primary link blocked by overlay!"
            assert info["imgComplete"], f"Project {pid} image failed to load!"
            assert info["itemW"] > 500, f"Project {pid} expanded width too narrow: {info['itemW']}"
        print(" PASS: All 5 projects verified (URLs, images, widths, unobstructed hit-tests).", flush=True)

        # Keyboard: Enter, Space, Tab order, inactive isolation, reselection with no scroll jump
        page.evaluate("document.querySelector('#Projects').scrollIntoView({ behavior: 'instant', block: 'start' })")
        page.wait_for_timeout(150)
        scroll_before = page.evaluate("window.scrollY")
        trig3 = page.locator("#project-trigger-3")
        trig3.focus()
        page.keyboard.press("Enter")
        page.wait_for_timeout(380)
        assert page.evaluate("document.activeElement.id") == "project-trigger-3"
        trig3_rect = page.evaluate("Math.round(document.querySelector('#project-trigger-3').getBoundingClientRect().top)")
        assert trig3_rect >= anchor_direct["navBottom"], f"Focused trigger obscured: {trig3_rect}"

        # Reselect current active panel -> stays open, no scroll jump
        scroll_before_reselect = page.evaluate("window.scrollY")
        page.evaluate("document.querySelector('#project-trigger-3').click()")
        page.wait_for_timeout(120)
        assert trig3.get_attribute("aria-expanded") == "true"
        assert trig3.locator(".projects-trigger-state").text_content().strip() == "Selected"
        assert abs(page.evaluate("window.scrollY") - scroll_before_reselect) < 2, "Unexpected scroll jump on reselection"

        # Normal Tab order: trigger-3 -> View project -> Source code -> disclosure summary -> trigger-4
        tab_seq = []
        for _ in range(4):
            page.keyboard.press("Tab")
            tab_seq.append(page.evaluate("""() => ({
                tag: document.activeElement.tagName,
                id: document.activeElement.id || '',
                text: (document.activeElement.textContent || '').trim().slice(0, 40),
                href: document.activeElement.getAttribute('href') || '',
            })"""))
        print(f" Tab sequence from trigger-3: {tab_seq}", flush=True)
        assert tab_seq[0]["tag"] == "A" and "View project" in tab_seq[0]["text"]
        assert tab_seq[1]["tag"] == "A" and "Source code" in tab_seq[1]["text"]
        assert tab_seq[2]["tag"] == "SUMMARY"
        assert tab_seq[3]["id"] == "project-trigger-4"

        # Verify Space activation on trigger-4
        page.keyboard.press("Space")
        page.wait_for_timeout(380)
        assert page.evaluate("document.activeElement.id") == "project-trigger-4"
        assert page.locator("#project-trigger-4").get_attribute("aria-expanded") == "true"

        # Rapid switching 1 -> 4 -> 2 -> 5 -> 3
        page.evaluate("""() => {
            document.querySelector('#project-trigger-1').click();
            setTimeout(() => document.querySelector('#project-trigger-4').click(), 25);
            setTimeout(() => document.querySelector('#project-trigger-2').click(), 50);
            setTimeout(() => document.querySelector('#project-trigger-5').click(), 75);
            setTimeout(() => document.querySelector('#project-trigger-3').click(), 100);
        }""")
        page.wait_for_timeout(550)
        assert page.evaluate("document.querySelector('.projects-gallery-item.is-active .projects-panel-content-region').id") == "project-panel-3"

        # Idle gallery animation check (no ongoing animations inside #Projects when settled)
        idle_anims = page.evaluate("""() => {
            const sec = document.querySelector('#Projects');
            return document.getAnimations()
                .filter(a => a.effect && a.effect.target && sec.contains(a.effect.target) && a.playState === 'running')
                .map(a => a.animationName || a.transitionProperty || 'unknown');
        }""")
        print(f" Idle running animations inside #Projects: {idle_anims}", flush=True)
        assert len(idle_anims) == 0, f"Unexpected idle animations inside #Projects: {idle_anims}"

        # Broken-image fallback check
        page.evaluate("""() => {
            const img = document.querySelector('#project-panel-3 img');
            if (img) img.dispatchEvent(new Event('error'));
        }""")
        page.wait_for_timeout(100)
        assert page.query_selector("#project-panel-3 .projects-media-fallback") is not None
        assert page.query_selector("#project-panel-3 .projects-action-btn-primary") is not None
        print(" PASS: Keyboard, Tab order, Space, rapid switch, idle check, and image fallback passed!", flush=True)
        page.close()

        # -----------------------------------------------------------------
        # 2. REDUCED MOTION: Initial + Runtime normal -> reduce -> normal
        # -----------------------------------------------------------------
        print("\n=== 2. Reduced Motion (Initial + Runtime normal -> reduce -> normal) ===", flush=True)
        page_rm = browser.new_page(viewport={"width": 1440, "height": 1000}, reduced_motion="reduce")
        page_rm.set_default_timeout(15000)
        page_rm.goto(f"http://127.0.0.1:{PORT}/#Projects", wait_until="load")
        page_rm.wait_for_selector("#Projects")
        page_rm.wait_for_timeout(150)
        rm_init = page_rm.evaluate("""() => ({
            dur: getComputedStyle(document.querySelector('.projects-gallery-item.is-collapsed')).transitionDuration,
            anim: getComputedStyle(document.querySelector('.projects-expanded-inner')).animationName,
        })""")
        assert rm_init["dur"] == "0s" and rm_init["anim"] == "none", f"Initial reduced-motion failed: {rm_init}"
        page_rm.close()

        page_rt = browser.new_page(viewport={"width": 1440, "height": 1000})
        page_rt.set_default_timeout(15000)
        page_rt.goto(f"http://127.0.0.1:{PORT}/#Projects", wait_until="load")
        page_rt.wait_for_selector("#Projects")
        page_rt.wait_for_timeout(250)

        # normal -> click Panel 4 -> switch to reduce mid-flight
        page_rt.evaluate("document.querySelector('#project-trigger-4').click()")
        page_rt.wait_for_timeout(60)
        w4_mid = page_rt.evaluate("Number(document.querySelector('#project-panel-4').closest('.projects-gallery-item').getBoundingClientRect().width.toFixed(1))")
        page_rt.emulate_media(reduced_motion="reduce")
        after_reduce = page_rt.evaluate("""() => new Promise(r => requestAnimationFrame(() => {
            const el = document.querySelector('#project-panel-4').closest('.projects-gallery-item');
            r({ w: Number(el.getBoundingClientRect().width.toFixed(1)), dur: getComputedStyle(el).transitionDuration });
        }))""")
        assert after_reduce["dur"] == "0s" and after_reduce["w"] > 500, f"Runtime reduce failed: {after_reduce}"

        # reduce -> normal: verify transition restores cleanly
        page_rt.emulate_media(reduced_motion="no-preference")
        after_restore = page_rt.evaluate("""() => new Promise(r => requestAnimationFrame(() => {
            const el = document.querySelector('#project-panel-1').closest('.projects-gallery-item');
            r({ dur: getComputedStyle(el).transitionDuration });
        }))""")
        print(f" Runtime normal->reduce->normal: mid={w4_mid}px, afterReduce={after_reduce}, afterRestore={after_restore}", flush=True)
        assert "0.32s" in after_restore["dur"], f"Expected 0.32s restored after no-preference, got {after_restore}"
        page_rt.close()
        print(" PASS: Initial and runtime normal->reduce->normal verified!", flush=True)

        # -----------------------------------------------------------------
        # 3. RESPONSIVE MATRIX: 1024x768, 390x844 (with touch + mobile nav), 320x800
        # -----------------------------------------------------------------
        print("\n=== 3. Responsive Matrix (1024x768, 390x844 touch, 320x800) ===", flush=True)
        overflow_report = {}
        for label, vw, vh, touch, fname in [
            ("1440x1000", 1440, 1000, False, None),
            ("1024x768", 1024, 768, False, "task06-tablet-1024x768.png"),
            ("390x844", 390, 844, True, "task06-mobile-390x844.png"),
            ("320x800", 320, 800, True, "task06-mobile-320x800.png"),
        ]:
            ctx = browser.new_context(viewport={"width": vw, "height": vh}, has_touch=touch)
            vp_page = ctx.new_page()
            vp_page.set_default_timeout(15000)
            vp_page.goto(f"http://127.0.0.1:{PORT}/#Projects", wait_until="load")
            vp_page.wait_for_selector("#Projects")
            vp_page.wait_for_timeout(300)

            ov = vp_page.evaluate("""() => {
                const sec = document.querySelector('#Projects');
                const nav = document.querySelector('.fixed.top-0');
                const kicker = document.querySelector('#Projects .projects-kicker');
                return {
                    secScrollW: sec.scrollWidth,
                    secClientW: sec.clientWidth,
                    docScrollW: document.documentElement.scrollWidth,
                    docClientW: document.documentElement.clientWidth,
                    navBottom: Math.round(nav.getBoundingClientRect().bottom),
                    kickerTop: Math.round(kicker.getBoundingClientRect().top),
                };
            }""")
            overflow_report[label] = ov
            print(f" [{label}] bounds: {ov}", flush=True)
            assert ov["secScrollW"] <= ov["secClientW"] + 1, f"#Projects overflow at {label}: {ov}"
            assert ov["kickerTop"] >= ov["navBottom"], f"Kicker obscured at {label}: {ov}"

            if fname:
                out_path = os.path.join(SCREENSHOTS_DIR, fname)
                vp_page.screenshot(path=out_path)
                print(f" Saved: {out_path}", flush=True)

            # Touch activation + mobile navbar anchor check at 390x844
            if label == "390x844":
                vp_page.locator("#project-trigger-4").tap()
                vp_page.wait_for_timeout(150)
                assert vp_page.locator("#project-trigger-4").get_attribute("aria-expanded") == "true"
                # Mobile navbar click test
                vp_page.evaluate("window.scrollTo(0, 0)")
                vp_page.wait_for_timeout(150)
                vp_page.locator('button img[alt="toggle"]').click()
                vp_page.wait_for_timeout(200)
                vp_page.locator('.fixed.top-0 nav a[href="#Projects"]').last.click()
                vp_page.wait_for_timeout(300)
                mob_nav = vp_page.evaluate("""() => {
                    const kicker = document.querySelector('#Projects .projects-kicker');
                    const heading = document.querySelector('#Projects h2');
                    return {
                        kickerTop: Math.round(kicker.getBoundingClientRect().top),
                        headingTop: Math.round(heading.getBoundingClientRect().top),
                    };
                }""")
                print(f" Mobile navbar #Projects click bounds (390x844): {mob_nav}", flush=True)
                assert mob_nav["kickerTop"] >= 44, f"Mobile nav obscured kicker: {mob_nav}"

            ctx.close()

        results["checks"]["overflow"] = overflow_report
        results["checks"]["anchor_direct_1440"] = anchor_direct
        results["checks"]["anchor_nav_1440"] = anchor_nav
        results["checks"]["status"] = "PASS"

        summary_path = os.path.join(RECEIPTS_DIR, "task06-matrix-summary.json")
        with open(summary_path, "w", encoding="utf-8") as f:
            json.dump(results, f, indent=2)
        print(f"\n[MATRIX] Summary written to {summary_path}", flush=True)

        browser.close()
        browser = None
finally:
    if browser is not None:
        try:
            browser.close()
        except Exception:
            pass
    httpd.shutdown()
    httpd.server_close()

print("\n>>> ALL TASK 06 MATRIX CHECKS PASSED! <<<", flush=True)
