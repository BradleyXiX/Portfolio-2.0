import functools
import http.server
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
server_thread = threading.Thread(target=httpd.serve_forever, daemon=True)
server_thread.start()
print(f"[SERVER] Threaded loopback server serving {DIST_DIR} on http://127.0.0.1:{PORT}", flush=True)

browser = None
try:
    with sync_playwright() as p:
        browser = p.chromium.launch(
            headless=True,
            args=["--use-gl=angle", "--use-angle=d3d11"],
        )

        # -----------------------------------------------------------------
        # TEST 1: Genuine Mid-Transition Width Interpolation (Browser Timestamps)
        # -----------------------------------------------------------------
        print("\n=== TEST 1: Genuine Mid-Transition Computed Geometry Observation ===", flush=True)
        page = browser.new_page(viewport={"width": 1440, "height": 1000})
        page.set_default_timeout(15000)
        page.set_default_navigation_timeout(15000)
        page.goto(f"http://127.0.0.1:{PORT}/#Projects", wait_until="load")
        page.wait_for_selector("#Projects")
        page.evaluate("document.querySelector('#Projects').scrollIntoView({ behavior: 'instant' })")
        page.wait_for_timeout(400)

        # Verify initial geometry and sample full transition in browser RAF loop
        result = page.evaluate("""() => new Promise((resolve) => {
            const p1 = document.querySelector('#project-panel-1').closest('.projects-gallery-item');
            const p2 = document.querySelector('#project-panel-2').closest('.projects-gallery-item');
            const trig2 = document.querySelector('#project-trigger-2');

            const w1Start = p1.getBoundingClientRect().width;
            const w2Start = p2.getBoundingClientRect().width;
            const samples = [];
            const events = [];

            const onEvent = (panel, type) => (e) => {
                events.push({ panel, type, prop: e.propertyName, t: Math.round(performance.now() - t0) });
            };
            p1.addEventListener('transitionrun', onEvent('p1', 'run'));
            p2.addEventListener('transitionrun', onEvent('p2', 'run'));
            p2.addEventListener('transitionend', onEvent('p2', 'end'));

            const t0 = performance.now();
            trig2.click();

            function tick() {
                const elapsed = performance.now() - t0;
                const w1 = p1.getBoundingClientRect().width;
                const w2 = p2.getBoundingClientRect().width;
                samples.push({
                    t: Math.round(elapsed),
                    w1: Number(w1.toFixed(1)),
                    w2: Number(w2.toFixed(1)),
                    fg2: getComputedStyle(p2).flexGrow,
                });
                const settled = (w2 > 500 && w1 <= 76 && elapsed > 340);
                if (!settled && elapsed < 3000 && samples.length < 240) {
                    requestAnimationFrame(tick);
                } else {
                    const w1End = p1.getBoundingClientRect().width;
                    const w2End = p2.getBoundingClientRect().width;
                    resolve({
                        w1Start, w2Start, w1End, w2End, samples, events,
                        p1Class: p1.className, p2Class: p2.className
                    });
                }
            }
            requestAnimationFrame(tick);
        })""")

        w1_start, w2_start = result["w1Start"], result["w2Start"]
        w1_end, w2_end = result["w1End"], result["w2End"]
        samples = result["samples"]
        events = result["events"]

        print(f" Initial: p1={w1_start:.1f}px, p2={w2_start:.1f}px", flush=True)
        print(f" Settled: p1={w1_end:.1f}px ({result['p1Class']}), p2={w2_end:.1f}px ({result['p2Class']})", flush=True)
        print(f" Transition events: {events}", flush=True)
        print(f" First 10 RAF samples: {samples[:10]}", flush=True)

        assert w1_start > 500, f"Expected p1 initially expanded (>500), got {w1_start}"
        assert 56 <= w2_start <= 76, f"Expected p2 initially collapsed (~64), got {w2_start}"
        assert 56 <= w1_end <= 76, f"Expected p1 settled collapsed (~64), got {w1_end}"
        assert w2_end > 500, f"Expected p2 settled expanded (>500), got {w2_end}"

        # Find strictly intermediate samples between BOTH start and end
        intermediate = [
            s for s in samples
            if (w2_start + 20 < s["w2"] < w2_end - 20)
            and (w1_end + 20 < s["w1"] < w1_start - 20)
        ]
        print(f" Captured {len(samples)} RAF samples; {len(intermediate)} strictly intermediate.", flush=True)
        for s in intermediate[:5]:
            print(f"   t={s['t']}ms: p1={s['w1']}px, p2={s['w2']}px (sum={s['w1'] + s['w2']:.1f}px)", flush=True)

        assert len(intermediate) >= 1, f"No strictly intermediate geometry observed! Samples: {samples[:10]}"
        assert any(e["prop"] == "flex-grow" for e in events), f"Expected flex-grow transition event, got {events}"
        print(" PASS: Genuine intermediate width interpolation verified with browser timestamps!", flush=True)

        # -----------------------------------------------------------------
        # TEST 2: Persistent Controls, Keyboard Activation, Focus, Labels & Tab
        # -----------------------------------------------------------------
        print("\n=== TEST 2: Persistent Controls, Keyboard & Tab to Expected Action ===", flush=True)
        triggers = page.query_selector_all(".projects-panel-trigger")
        assert len(triggers) == 5, f"Expected 5 persistent triggers, got {len(triggers)}"

        trig3 = page.locator("#project-trigger-3")
        trig3.focus()
        page.keyboard.press("Enter")
        page.wait_for_timeout(400)

        assert page.evaluate("document.activeElement.id") == "project-trigger-3"
        assert trig3.get_attribute("aria-expanded") == "true"
        state_label = trig3.locator(".projects-trigger-state").text_content().strip()
        assert state_label == "Selected", f"Expected 'Selected', got '{state_label}'"

        # Inactive isolation check
        inactive_links = page.query_selector_all(".projects-gallery-item.is-collapsed a")
        assert len(inactive_links) == 0, f"Expected 0 links in collapsed panels, got {len(inactive_links)}"
        inactive_inert = page.evaluate("""() => {
            const regions = Array.from(document.querySelectorAll('.projects-gallery-item.is-collapsed .projects-panel-content-region'));
            return regions.every(r => r.hidden === true && r.inert === true);
        }""")
        assert inactive_inert, "Expected all collapsed regions to have hidden=true and inert=true"

        # Tab onward -> primary 'View project' link of Panel 3 (Showtime)
        page.keyboard.press("Tab")
        active_tag = page.evaluate("document.activeElement.tagName")
        active_text = page.evaluate("document.activeElement.innerText.trim()")
        active_href = page.evaluate("document.activeElement.getAttribute('href')")
        print(f" Focused after Tab: <{active_tag}> '{active_text}', href='{active_href}'", flush=True)
        assert active_tag == "A", f"Expected anchor, got {active_tag}"
        assert "View project" in active_text, f"Expected 'View project', got '{active_text}'"
        assert active_href == "https://showtime-client-navy.vercel.app/", f"Unexpected href: {active_href}"
        print(" PASS: Persistent controls, focus retention, inert isolation, and Tab action verified!", flush=True)

        # -----------------------------------------------------------------
        # TEST 3: Rapid Retargeting without Queueing or Stale State
        # -----------------------------------------------------------------
        print("\n=== TEST 3: Rapid Retargeting Stress Test ===", flush=True)
        page.evaluate("""() => {
            document.querySelector('#project-trigger-4').click();
            setTimeout(() => document.querySelector('#project-trigger-1').click(), 30);
            setTimeout(() => document.querySelector('#project-trigger-5').click(), 60);
            setTimeout(() => document.querySelector('#project-trigger-2').click(), 90);
        }""")
        page.wait_for_timeout(550)

        active_items = page.query_selector_all(".projects-gallery-item.is-active")
        assert len(active_items) == 1, f"Expected 1 active item, got {len(active_items)}"
        active_id = page.evaluate("document.querySelector('.projects-gallery-item.is-active .projects-panel-content-region').id")
        assert active_id == "project-panel-2", f"Expected project-panel-2 active, got {active_id}"

        widths = page.evaluate("""() => Array.from(document.querySelectorAll('.projects-gallery-item')).map(el => Math.round(el.getBoundingClientRect().width))""")
        print(f" Settled widths after 4->1->5->2 rapid clicks: {widths}", flush=True)
        assert widths[1] > 500 and all(56 <= widths[i] <= 76 for i in (0, 2, 3, 4)), f"Unexpected settled widths: {widths}"
        print(" PASS: Rapid retargeting settled cleanly on Project 2 with no queued animation!", flush=True)

        # -----------------------------------------------------------------
        # TEST 4A: Initial prefers-reduced-motion: reduce
        # -----------------------------------------------------------------
        print("\n=== TEST 4A: Initial prefers-reduced-motion: reduce ===", flush=True)
        page_reduced = browser.new_page(viewport={"width": 1440, "height": 1000}, reduced_motion="reduce")
        page_reduced.set_default_timeout(15000)
        page_reduced.goto(f"http://127.0.0.1:{PORT}/#Projects", wait_until="load")
        page_reduced.wait_for_selector("#Projects")
        page_reduced.evaluate("document.querySelector('#Projects').scrollIntoView({ behavior: 'instant' })")
        page_reduced.wait_for_timeout(150)

        rm_styles = page_reduced.evaluate("""() => {
            const item = document.querySelector('.projects-gallery-item.is-collapsed');
            const inner = document.querySelector('.projects-expanded-inner');
            return {
                transitionDuration: getComputedStyle(item).transitionDuration,
                animationName: getComputedStyle(inner).animationName,
            };
        }""")
        print(f" Initial reduced-motion styles: {rm_styles}", flush=True)
        assert rm_styles["transitionDuration"] == "0s", f"Expected 0s transition, got {rm_styles['transitionDuration']}"
        assert rm_styles["animationName"] == "none", f"Expected animationName none, got {rm_styles['animationName']}"

        # Click panel 4 and check immediate settlement on next frame (<= 20ms)
        w4_immediate = page_reduced.evaluate("""() => new Promise((resolve) => {
            document.querySelector('#project-trigger-4').click();
            requestAnimationFrame(() => {
                const w4 = document.querySelector('#project-panel-4').closest('.projects-gallery-item').getBoundingClientRect().width;
                resolve(Number(w4.toFixed(1)));
            });
        })""")
        print(f" Next-frame width of Panel 4 under initial reduced-motion: {w4_immediate}px", flush=True)
        assert w4_immediate > 500, f"Panel 4 did not settle immediately: {w4_immediate}px"
        page_reduced.close()
        print(" PASS: Initial reduced-motion settles immediately with 0s duration!", flush=True)

        # -----------------------------------------------------------------
        # TEST 4B: Runtime prefers-reduced-motion switch WHILE expansion is in progress
        # -----------------------------------------------------------------
        print("\n=== TEST 4B: Runtime reduced-motion switch DURING active expansion ===", flush=True)
        page_rt = browser.new_page(viewport={"width": 1440, "height": 1000})
        page_rt.set_default_timeout(15000)
        page_rt.goto(f"http://127.0.0.1:{PORT}/#Projects", wait_until="load")
        page_rt.wait_for_selector("#Projects")
        page_rt.evaluate("document.querySelector('#Projects').scrollIntoView({ behavior: 'instant' })")
        page_rt.wait_for_timeout(250)

        # Start expansion of Panel 4
        page_rt.evaluate("document.querySelector('#project-trigger-4').click()")
        page_rt.wait_for_timeout(60)
        w4_before_switch = page_rt.evaluate("Number(document.querySelector('#project-panel-4').closest('.projects-gallery-item').getBoundingClientRect().width.toFixed(1))")

        # Switch to reduced motion mid-flight!
        page_rt.emulate_media(reduced_motion="reduce")
        after_switch = page_rt.evaluate("""() => new Promise((resolve) => {
            requestAnimationFrame(() => {
                const el = document.querySelector('#project-panel-4').closest('.projects-gallery-item');
                resolve({
                    w4: Number(el.getBoundingClientRect().width.toFixed(1)),
                    transitionDuration: getComputedStyle(el).transitionDuration,
                });
            });
        })""")
        print(f" Mid-flight before switch (~60ms): w4={w4_before_switch}px", flush=True)
        print(f" Immediately after runtime reduce switch: w4={after_switch['w4']}px, duration={after_switch['transitionDuration']}", flush=True)
        assert after_switch["transitionDuration"] == "0s", f"Expected 0s after runtime switch, got {after_switch['transitionDuration']}"
        assert after_switch["w4"] > 500, f"Expected immediate settlement after runtime switch, got {after_switch['w4']}px"
        page_rt.close()
        print(" PASS: Runtime reduced-motion switch mid-expansion cancels transition and settles immediately!", flush=True)

        # -----------------------------------------------------------------
        # TEST 5: Mobile Interaction (Immediate Natural Height Change & No Overflow)
        # -----------------------------------------------------------------
        print("\n=== TEST 5: Mobile (390x844) Natural Height Change & Overflow Check ===", flush=True)
        page_mobile = browser.new_page(viewport={"width": 390, "height": 844})
        page_mobile.set_default_timeout(15000)
        page_mobile.goto(f"http://127.0.0.1:{PORT}/#Projects", wait_until="load")
        page_mobile.wait_for_selector("#Projects")
        page_mobile.evaluate("document.querySelector('#Projects').scrollIntoView({ behavior: 'instant' })")
        page_mobile.wait_for_timeout(200)

        overflow = page_mobile.evaluate("""() => {
            const sec = document.querySelector('#Projects');
            return { scrollWidth: sec.scrollWidth, clientWidth: sec.clientWidth };
        }""")
        print(f" Mobile #Projects bounds: {overflow}", flush=True)
        assert overflow["scrollWidth"] <= overflow["clientWidth"] + 1, f"Horizontal overflow on mobile: {overflow}"

        mobile_check = page_mobile.evaluate("""() => new Promise((resolve) => {
            const p1 = document.querySelector('#project-panel-1').closest('.projects-gallery-item');
            const p2 = document.querySelector('#project-panel-2').closest('.projects-gallery-item');
            const h1Before = Math.round(p1.getBoundingClientRect().height);
            const h2Before = Math.round(p2.getBoundingClientRect().height);
            const transProp = getComputedStyle(p2).transitionProperty;
            const transDur = getComputedStyle(p2).transitionDuration;

            document.querySelector('#project-trigger-2').click();
            requestAnimationFrame(() => {
                const h1After = Math.round(p1.getBoundingClientRect().height);
                const h2After = Math.round(p2.getBoundingClientRect().height);
                resolve({ h1Before, h2Before, h1After, h2After, transProp, transDur });
            });
        })""")
        print(f" Mobile height switch: {mobile_check}", flush=True)
        assert mobile_check["transDur"] == "0s", f"Expected no height/layout transition on mobile, got {mobile_check['transDur']}"
        assert mobile_check["h2After"] > mobile_check["h2Before"] + 150, f"Expected immediate natural expansion on mobile: {mobile_check}"
        assert mobile_check["h1After"] < mobile_check["h1Before"] - 150, f"Expected immediate natural collapse on mobile: {mobile_check}"
        print(" PASS: Mobile expands/collapses immediately with natural height and zero overflow!", flush=True)

        # -----------------------------------------------------------------
        # TEST 6: Settled Desktop & Mobile Visual Captures to External Kit
        # -----------------------------------------------------------------
        print("\n=== TEST 6: Visual Captures Saved to External Kit ===", flush=True)
        # Ensure desktop #Projects is scrolled cleanly into view (Project 2 settled active)
        page.evaluate("document.querySelector('#Projects').scrollIntoView({ behavior: 'instant' })")
        page.wait_for_timeout(150)
        desktop_shot = os.path.join(SCREENSHOTS_DIR, "task04-desktop-settled-1440.png")
        page.screenshot(path=desktop_shot)
        print(f" Saved desktop capture: {desktop_shot}", flush=True)

        page_mobile.evaluate("document.querySelector('#Projects').scrollIntoView({ behavior: 'instant' })")
        page_mobile.wait_for_timeout(150)
        mobile_shot = os.path.join(SCREENSHOTS_DIR, "task04-mobile-settled-390.png")
        page_mobile.screenshot(path=mobile_shot)
        print(f" Saved mobile capture: {mobile_shot}", flush=True)

        page_mobile.close()
        page.close()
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

print("\n>>> ALL TASK 04 MOUNTED-BROWSER MOTION & INTERACTION TESTS PASSED! <<<", flush=True)
