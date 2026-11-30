import argparse
import collections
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

WEBGL_COUNTER_INIT_SCRIPT = """(() => {
    window.__glStats = {
        heroDraws: 0,
        otherDraws: 0,
        heroCanvasRef: null,
        totalDraws: 0,
    };
    function wrapGL(proto) {
        if (!proto || proto.__wrappedForTask07) return;
        proto.__wrappedForTask07 = true;
        for (const fnName of ['drawElements', 'drawArrays', 'drawElementsInstanced', 'drawArraysInstanced']) {
            const orig = proto[fnName];
            if (typeof orig !== 'function') continue;
            proto[fnName] = function(...args) {
                const canvas = this.canvas;
                const isHero = canvas && canvas.closest && !!canvas.closest('#Home');
                window.__glStats.totalDraws += 1;
                if (isHero) {
                    window.__glStats.heroDraws += 1;
                    if (!window.__glStats.heroCanvasRef) window.__glStats.heroCanvasRef = canvas;
                } else {
                    window.__glStats.otherDraws += 1;
                }
                return orig.apply(this, args);
            };
        }
    }
    if (window.WebGLRenderingContext) wrapGL(window.WebGLRenderingContext.prototype);
    if (window.WebGL2RenderingContext) wrapGL(window.WebGL2RenderingContext.prototype);
})();"""


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        pass

    def copyfile(self, source, outputfile):
        try:
            super().copyfile(source, outputfile)
        except (BrokenPipeError, ConnectionAbortedError, ConnectionResetError):
            pass


def measure_gl_window(page, duration_ms=1000):
    before = page.evaluate("({ heroDraws: window.__glStats.heroDraws, otherDraws: window.__glStats.otherDraws })")
    page.wait_for_timeout(duration_ms)
    after = page.evaluate("({ heroDraws: window.__glStats.heroDraws, otherDraws: window.__glStats.otherDraws })")
    return {
        "hero_draws": after["heroDraws"] - before["heroDraws"],
        "other_draws": after["otherDraws"] - before["otherDraws"],
        "window_ms": duration_ms,
    }


def summarize_trace(trace_path):
    with open(trace_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    evs = data.get("traceEvents", [])
    by_name = collections.defaultdict(lambda: {"count": 0, "total_ms": 0.0})
    for e in evs:
        if e.get("ph") != "X":
            continue
        rec = by_name[e.get("name", "")]
        rec["count"] += 1
        rec["total_ms"] += e.get("dur", 0) / 1000.0
    out = {}
    for k in ("FireAnimationFrame", "FunctionCall", "GPUTask", "RunTask"):
        if k in by_name:
            out[k] = {"count": by_name[k]["count"], "total_ms": round(by_name[k]["total_ms"], 2)}
    return {"path": trace_path, "event_count": len(evs), "file_bytes": os.path.getsize(trace_path), "events": out}


parser = argparse.ArgumentParser()
parser.add_argument("--mode", choices=["baseline", "after"], required=True)
args = parser.parse_args()
mode = args.mode

handler = functools.partial(QuietHandler, directory=DIST_DIR)
httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
PORT = httpd.server_address[1]
threading.Thread(target=httpd.serve_forever, daemon=True).start()
print(f"[TASK07-{mode.upper()}] Serving {DIST_DIR} on http://127.0.0.1:{PORT}", flush=True)

report = {"mode": mode, "conditions": {}, "measurements": {}, "errors": []}
browser = None
try:
    with sync_playwright() as p:
        launch_args = ["--use-gl=angle", "--use-angle=d3d11"]
        browser = p.chromium.launch(headless=True, args=launch_args)
        report["conditions"] = {
            "browser": f"Chromium {browser.version}",
            "launch_args": launch_args,
            "network": "unthrottled loopback (127.0.0.1)",
        }

        # -----------------------------------------------------------------
        # 1. DESKTOP (1440x1000): Visible, Offscreen, Hidden, Resume, Pointer, Resize
        # -----------------------------------------------------------------
        ctx = browser.new_context(viewport={"width": 1440, "height": 1000})
        page = ctx.new_page()
        page.set_default_timeout(15000)
        page.add_init_script(WEBGL_COUNTER_INIT_SCRIPT)
        page.on("pageerror", lambda err: report["errors"].append(str(err)))

        page.goto(f"http://127.0.0.1:{PORT}/", wait_until="load")
        page.wait_for_selector("#Home canvas")
        # Wait 1.6s so entrance spring settles into stable comparable pose
        page.wait_for_timeout(1600)

        # Capture settled desktop hero
        desktop_shot = os.path.join(SCREENSHOTS_DIR, f"task07-{mode}-desktop-1440x1000.png")
        page.screenshot(path=desktop_shot)
        print(f" Saved desktop capture: {desktop_shot}", flush=True)

        # 1A. Visible rendering count (1000ms)
        vis = measure_gl_window(page, 1000)
        report["measurements"]["visible_1000ms"] = vis
        print(f" Visible at #Home (1000ms): {vis}", flush=True)

        # 1B. Wholly offscreen at #Contact + offscreen DevTools trace (1000ms)
        page.evaluate("document.querySelector('#Contact').scrollIntoView({ behavior: 'instant', block: 'start' })")
        page.wait_for_timeout(500)
        trace_path = os.path.join(RECEIPTS_DIR, f"task07-{mode}-offscreen-trace.json")
        browser.start_tracing(
            page=page,
            path=trace_path,
            screenshots=False,
            categories=["devtools.timeline", "disabled-by-default-devtools.timeline"],
        )
        offscreen = measure_gl_window(page, 1000)
        browser.stop_tracing()
        report["measurements"]["offscreen_1000ms"] = offscreen
        report["measurements"]["offscreen_trace"] = summarize_trace(trace_path)
        print(f" Offscreen at #Contact (1000ms): {offscreen}", flush=True)
        print(f" Offscreen trace: {report['measurements']['offscreen_trace']['events']}", flush=True)

        # 1C. Repeated return to #Home (verify resume & canvas preservation)
        page.evaluate("window.scrollTo(0, 0)")
        page.wait_for_timeout(300)
        resumed = measure_gl_window(page, 1000)
        canvas_preserved = page.evaluate("document.querySelector('#Home canvas') === window.__glStats.heroCanvasRef")
        report["measurements"]["resumed_1000ms"] = resumed
        report["measurements"]["canvas_preserved"] = canvas_preserved
        print(f" Resumed at #Home (1000ms): {resumed}, canvas_preserved={canvas_preserved}", flush=True)

        # 1D. Document hidden state (synthetic visibilityState='hidden' + visibilitychange)
        page.evaluate("""() => {
            Object.defineProperty(document, 'hidden', { configurable: true, get: () => true });
            Object.defineProperty(document, 'visibilityState', { configurable: true, get: () => 'hidden' });
            document.dispatchEvent(new Event('visibilitychange'));
        }""")
        page.wait_for_timeout(500)
        hidden_draws = measure_gl_window(page, 1000)
        report["measurements"]["hidden_1000ms"] = hidden_draws
        print(f" Document hidden (1000ms): {hidden_draws}", flush=True)

        # Restore document visibility
        page.evaluate("""() => {
            Object.defineProperty(document, 'hidden', { configurable: true, get: () => false });
            Object.defineProperty(document, 'visibilityState', { configurable: true, get: () => 'visible' });
            document.dispatchEvent(new Event('visibilitychange'));
        }""")
        page.wait_for_timeout(300)
        after_unhide = measure_gl_window(page, 800)
        report["measurements"]["after_unhide_800ms"] = after_unhide
        print(f" After unhide (800ms): {after_unhide}", flush=True)

        # 1E. Pointer movement + resize responsiveness
        page.mouse.move(300, 300)
        page.mouse.move(1100, 600)
        page.set_viewport_size({"width": 1280, "height": 800})
        page.wait_for_timeout(200)
        page.set_viewport_size({"width": 1440, "height": 1000})
        page.wait_for_timeout(200)
        after_resize = measure_gl_window(page, 600)
        report["measurements"]["after_pointer_resize_600ms"] = after_resize
        print(f" After pointer + resize (600ms): {after_resize}", flush=True)
        ctx.close()

        # -----------------------------------------------------------------
        # 2. REDUCED MOTION (Initial + Runtime normal -> reduce -> normal)
        # -----------------------------------------------------------------
        ctx_rm = browser.new_context(viewport={"width": 1440, "height": 1000}, reduced_motion="reduce")
        page_rm = ctx_rm.new_page()
        page_rm.set_default_timeout(15000)
        page_rm.add_init_script(WEBGL_COUNTER_INIT_SCRIPT)
        page_rm.goto(f"http://127.0.0.1:{PORT}/", wait_until="load")
        page_rm.wait_for_selector("#Home canvas")
        page_rm.wait_for_timeout(1000)
        rm_idle = measure_gl_window(page_rm, 1000)
        report["measurements"]["reduced_motion_idle_1000ms"] = rm_idle
        print(f" Initial reduced-motion idle (1000ms): {rm_idle}", flush=True)
        # Runtime switch reduce -> no-preference
        page_rm.emulate_media(reduced_motion="no-preference")
        page_rm.wait_for_timeout(300)
        rm_resumed = measure_gl_window(page_rm, 800)
        report["measurements"]["reduced_motion_to_normal_800ms"] = rm_resumed
        print(f" Runtime reduce->normal (800ms): {rm_resumed}", flush=True)
        ctx_rm.close()

        # -----------------------------------------------------------------
        # 3. MOBILE CAPTURE (390x844)
        # -----------------------------------------------------------------
        ctx_mob = browser.new_context(viewport={"width": 390, "height": 844})
        page_mob = ctx_mob.new_page()
        page_mob.set_default_timeout(15000)
        page_mob.goto(f"http://127.0.0.1:{PORT}/", wait_until="load")
        page_mob.wait_for_selector("#Home canvas")
        page_mob.wait_for_timeout(1600)
        mobile_shot = os.path.join(SCREENSHOTS_DIR, f"task07-{mode}-mobile-390x844.png")
        page_mob.screenshot(path=mobile_shot)
        print(f" Saved mobile capture: {mobile_shot}", flush=True)
        ctx_mob.close()

        # Assertions only in 'after' mode
        if mode == "after":
            assert len(report["errors"]) == 0, f"Page errors occurred: {report['errors']}"
            assert vis["hero_draws"] > 0, f"Expected active hero draws while visible, got {vis}"
            assert offscreen["hero_draws"] == 0, f"Expected 0 hero draws when offscreen, got {offscreen}"
            assert hidden_draws["hero_draws"] == 0, f"Expected 0 hero draws when document hidden, got {hidden_draws}"
            assert resumed["hero_draws"] > 0, f"Expected hero draws to resume when scrolled back, got {resumed}"
            assert after_unhide["hero_draws"] > 0, f"Expected hero draws to resume after unhide, got {after_unhide}"
            assert after_resize["hero_draws"] > 0, f"Expected hero draws active after pointer/resize, got {after_resize}"
            assert canvas_preserved is True, "Hero canvas was unexpectedly recreated on scroll!"
            assert rm_idle["hero_draws"] == 0, f"Expected 0 idle hero draws under reduced motion, got {rm_idle}"
            assert rm_resumed["hero_draws"] > 0, f"Expected hero draws to resume on reduce->normal, got {rm_resumed}"
            print("\n>>> ALL TASK 07 AFTER-MODE LIFECYCLE ASSERTIONS PASSED! <<<", flush=True)

        summary_path = os.path.join(RECEIPTS_DIR, f"task07-{mode}-summary.json")
        with open(summary_path, "w", encoding="utf-8") as f:
            json.dump(report, f, indent=2)
        print(f" Summary saved to {summary_path}", flush=True)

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
