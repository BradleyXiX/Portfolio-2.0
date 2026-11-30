import argparse
import functools
import http.server
import io
import json
import os
import sys
import threading
from PIL import Image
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

GL_INIT_SCRIPT = """(() => {
    window.__t08a = { globeDraws: 0, heroDraws: 0 };
    function wrapGL(proto) {
        if (!proto || proto.__wrappedT08a) return;
        proto.__wrappedT08a = true;
        for (const fnName of ['drawElements', 'drawArrays', 'drawElementsInstanced', 'drawArraysInstanced']) {
            const orig = proto[fnName];
            if (typeof orig !== 'function') continue;
            proto[fnName] = function(...args) {
                const canvas = this.canvas;
                if (canvas && canvas.closest) {
                    if (canvas.closest('#About')) window.__t08a.globeDraws += 1;
                    else if (canvas.closest('#Home')) window.__t08a.heroDraws += 1;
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


def globe_pixel_stats(png_bytes):
    """Count bright globe pixels (R+G+B > 180) inside canvas capture to verify non-blank rendering."""
    im = Image.open(io.BytesIO(png_bytes)).convert("RGB")
    px = list(im.getdata())
    bright = sum(1 for (r, g, b) in px if (r + g + b) > 180)
    return {"width": im.width, "height": im.height, "bright_pixels": bright, "total_pixels": len(px)}


def pixel_diff_count(png_a, png_b):
    """Count pixels whose RGB channel sum differs by > 24 between two same-size captures."""
    im_a = Image.open(io.BytesIO(png_a)).convert("RGB")
    im_b = Image.open(io.BytesIO(png_b)).convert("RGB")
    if im_a.size != im_b.size:
        return -1
    pa = list(im_a.getdata())
    pb = list(im_b.getdata())
    return sum(
        1 for (r1, g1, b1), (r2, g2, b2) in zip(pa, pb)
        if abs(r1 - r2) + abs(g1 - g2) + abs(b1 - b2) > 24
    )


def get_draws(page):
    return page.evaluate("({ globe: window.__t08a.globeDraws, hero: window.__t08a.heroDraws })")


def measure_globe_draws(page, ms=1000):
    a = get_draws(page)["globe"]
    page.wait_for_timeout(ms)
    b = get_draws(page)["globe"]
    return b - a


parser = argparse.ArgumentParser()
parser.add_argument("--mode", choices=["baseline", "after"], required=True)
args = parser.parse_args()
mode = args.mode

handler = functools.partial(QuietHandler, directory=DIST_DIR)
httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
PORT = httpd.server_address[1]
threading.Thread(target=httpd.serve_forever, daemon=True).start()
print(f"[TASK08A-{mode.upper()}] Serving {DIST_DIR} on http://127.0.0.1:{PORT}", flush=True)

report = {"mode": mode, "conditions": {}, "results": {}, "errors": []}
browser = None
try:
    with sync_playwright() as p:
        launch_args = ["--use-gl=angle", "--use-angle=d3d11"]
        browser = p.chromium.launch(headless=True, args=launch_args)
        report["conditions"] = {
            "browser": f"Chromium {browser.version}",
            "launch_args": launch_args,
            "viewport": "1440x1000",
            "network": "unthrottled loopback (127.0.0.1)",
            "visibility_note": "Hidden check uses synthetic document.visibilityState='hidden' + visibilitychange event (distinct from OS-backgrounded tab).",
        }

        # -----------------------------------------------------------------
        # 1. INITIAL REDUCED MOTION DIRECTLY AT #About (Visible + Texture + Idle + Resize + Drag)
        # -----------------------------------------------------------------
        print("\n=== 1. Initial Reduced Motion directly at #About ===", flush=True)
        ctx_rm = browser.new_context(viewport={"width": 1440, "height": 1000}, reduced_motion="reduce")
        page_rm = ctx_rm.new_page()
        page_rm.set_default_timeout(15000)
        page_rm.add_init_script(GL_INIT_SCRIPT)
        page_rm.on("pageerror", lambda e: report["errors"].append(str(e)))
        page_rm.goto(f"http://127.0.0.1:{PORT}/#About", wait_until="load")
        page_rm.wait_for_selector("#About canvas")
        page_rm.evaluate("document.querySelector('#About').scrollIntoView({ behavior: 'instant', block: 'start' })")
        page_rm.wait_for_timeout(600)

        canvas_loc = page_rm.locator("#About canvas")
        png_init = canvas_loc.screenshot()
        init_stats = globe_pixel_stats(png_init)
        init_shot_path = os.path.join(SCREENSHOTS_DIR, f"task08a-{mode}-globe-reduced-initial.png")
        with open(init_shot_path, "wb") as f:
            f.write(png_init)
        idle_init = measure_globe_draws(page_rm, 1000)
        report["results"]["reduced_initial_at_about"] = {
            "pixel_stats": init_stats,
            "idle_draws_1000ms": idle_init,
            "capture": init_shot_path,
        }
        print(f" Initial reduced at #About: bright_pixels={init_stats['bright_pixels']}, idle_draws={idle_init}", flush=True)

        # Resize while visible & reduced
        draws_before_resize = get_draws(page_rm)["globe"]
        page_rm.set_viewport_size({"width": 1280, "height": 800})
        page_rm.wait_for_timeout(300)
        page_rm.set_viewport_size({"width": 1440, "height": 1000})
        page_rm.wait_for_timeout(300)
        draws_after_resize = get_draws(page_rm)["globe"]
        png_post_resize = canvas_loc.screenshot()
        resize_stats = globe_pixel_stats(png_post_resize)
        idle_post_resize = measure_globe_draws(page_rm, 1000)
        report["results"]["reduced_resize"] = {
            "resize_draws": draws_after_resize - draws_before_resize,
            "pixel_stats": resize_stats,
            "idle_draws_1000ms": idle_post_resize,
        }
        print(f" Reduced resize: draws={draws_after_resize - draws_before_resize}, bright_pixels={resize_stats['bright_pixels']}, idle={idle_post_resize}", flush=True)

        # Direct drag under reduced motion
        png_before_drag = canvas_loc.screenshot()
        draws_before_drag = get_draws(page_rm)["globe"]
        box = canvas_loc.bounding_box()
        cx, cy = box["x"] + box["width"] / 2, box["y"] + box["height"] / 2
        page_rm.mouse.move(cx, cy)
        page_rm.mouse.down()
        page_rm.mouse.move(cx + 180, cy, steps=10)
        page_rm.mouse.up()
        page_rm.wait_for_timeout(200)
        draws_after_drag = get_draws(page_rm)["globe"]
        png_after_drag = canvas_loc.screenshot()
        drag_diff = pixel_diff_count(png_before_drag, png_after_drag)
        drag_shot_path = os.path.join(SCREENSHOTS_DIR, f"task08a-{mode}-globe-reduced-after-drag.png")
        with open(drag_shot_path, "wb") as f:
            f.write(png_after_drag)
        idle_post_drag = measure_globe_draws(page_rm, 1000)
        report["results"]["reduced_drag"] = {
            "drag_draws": draws_after_drag - draws_before_drag,
            "pixel_diff_count": drag_diff,
            "idle_after_release_1000ms": idle_post_drag,
            "capture": drag_shot_path,
        }
        print(f" Reduced drag: draws={draws_after_drag - draws_before_drag}, pixel_diff={drag_diff}, idle_after_release={idle_post_drag}", flush=True)
        ctx_rm.close()

        # -----------------------------------------------------------------
        # 2. INITIAL REDUCED MOTION ENTERING #About FROM OFFSCREEN (#Home)
        # -----------------------------------------------------------------
        print("\n=== 2. Reduced Motion Entering #About from Offscreen (#Home) ===", flush=True)
        ctx_off = browser.new_context(viewport={"width": 1440, "height": 1000}, reduced_motion="reduce")
        page_off = ctx_off.new_page()
        page_off.set_default_timeout(15000)
        page_off.add_init_script(GL_INIT_SCRIPT)
        page_off.goto(f"http://127.0.0.1:{PORT}/", wait_until="load")
        page_off.wait_for_selector("#Home canvas")
        page_off.wait_for_timeout(400)
        offscreen_draws_at_home = measure_globe_draws(page_off, 800)

        page_off.evaluate("document.querySelector('#About').scrollIntoView({ behavior: 'instant', block: 'start' })")
        page_off.wait_for_timeout(600)
        png_entered = page_off.locator("#About canvas").screenshot()
        entered_stats = globe_pixel_stats(png_entered)
        entered_path = os.path.join(SCREENSHOTS_DIR, f"task08a-{mode}-globe-reduced-from-offscreen.png")
        with open(entered_path, "wb") as f:
            f.write(png_entered)
        idle_entered = measure_globe_draws(page_off, 1000)
        report["results"]["reduced_from_offscreen"] = {
            "offscreen_draws_at_home_800ms": offscreen_draws_at_home,
            "entered_pixel_stats": entered_stats,
            "idle_after_entry_1000ms": idle_entered,
            "capture": entered_path,
        }
        print(f" Reduced from offscreen: draws_at_home={offscreen_draws_at_home}, entered_bright={entered_stats['bright_pixels']}, idle={idle_entered}", flush=True)
        ctx_off.close()

        # -----------------------------------------------------------------
        # 3. RUNTIME normal -> reduce -> normal + NORMAL DRAG + SYNTHETIC HIDDEN
        # -----------------------------------------------------------------
        print("\n=== 3. Runtime normal -> reduce -> normal, Normal Drag & Synthetic Hidden ===", flush=True)
        ctx_rt = browser.new_context(viewport={"width": 1440, "height": 1000})
        page_rt = ctx_rt.new_page()
        page_rt.set_default_timeout(15000)
        page_rt.add_init_script(GL_INIT_SCRIPT)
        page_rt.goto(f"http://127.0.0.1:{PORT}/#About", wait_until="load")
        page_rt.wait_for_selector("#About canvas")
        page_rt.evaluate("document.querySelector('#About').scrollIntoView({ behavior: 'instant', block: 'start' })")
        page_rt.wait_for_timeout(400)

        normal_draws = measure_globe_draws(page_rt, 800)
        # Normal drag check
        c_rt = page_rt.locator("#About canvas")
        png_n1 = c_rt.screenshot()
        box_rt = c_rt.bounding_box()
        page_rt.mouse.move(box_rt["x"] + box_rt["width"] / 2, box_rt["y"] + box_rt["height"] / 2)
        page_rt.mouse.down()
        page_rt.mouse.move(box_rt["x"] + box_rt["width"] / 2 + 160, box_rt["y"] + box_rt["height"] / 2, steps=8)
        page_rt.mouse.up()
        page_rt.wait_for_timeout(200)
        png_n2 = c_rt.screenshot()
        normal_drag_diff = pixel_diff_count(png_n1, png_n2)

        # Runtime normal -> reduce
        page_rt.emulate_media(reduced_motion="reduce")
        page_rt.wait_for_timeout(400)
        rt_reduced_idle = measure_globe_draws(page_rt, 1000)
        rt_reduced_stats = globe_pixel_stats(c_rt.screenshot())

        # Runtime reduce -> normal
        page_rt.emulate_media(reduced_motion="no-preference")
        page_rt.wait_for_timeout(300)
        rt_resumed_draws = measure_globe_draws(page_rt, 800)

        # Synthetic hidden -> unhide
        page_rt.evaluate("""() => {
            Object.defineProperty(document, 'hidden', { configurable: true, get: () => true });
            Object.defineProperty(document, 'visibilityState', { configurable: true, get: () => 'hidden' });
            document.dispatchEvent(new Event('visibilitychange'));
        }""")
        page_rt.wait_for_timeout(500)
        rt_hidden_draws = measure_globe_draws(page_rt, 800)
        page_rt.evaluate("""() => {
            Object.defineProperty(document, 'hidden', { configurable: true, get: () => false });
            Object.defineProperty(document, 'visibilityState', { configurable: true, get: () => 'visible' });
            document.dispatchEvent(new Event('visibilitychange'));
        }""")
        page_rt.wait_for_timeout(400)
        rt_unhidden_draws = measure_globe_draws(page_rt, 800)

        report["results"]["runtime_transitions"] = {
            "normal_draws_800ms": normal_draws,
            "normal_drag_pixel_diff": normal_drag_diff,
            "after_normal_to_reduce_idle_1000ms": rt_reduced_idle,
            "after_normal_to_reduce_bright_pixels": rt_reduced_stats["bright_pixels"],
            "after_reduce_to_normal_draws_800ms": rt_resumed_draws,
            "synthetic_hidden_draws_800ms": rt_hidden_draws,
            "after_unhide_draws_800ms": rt_unhidden_draws,
        }
        print(f" Runtime transitions: {report['results']['runtime_transitions']}", flush=True)
        ctx_rt.close()

        # -----------------------------------------------------------------
        # 4. CARRIED HERO MID-ENTRANCE PAUSE & PHASE CONTINUITY CHECK
        # -----------------------------------------------------------------
        print("\n=== 4. Carried Hero Mid-Entrance Pause & Resume Continuity Check ===", flush=True)
        ctx_h = browser.new_context(viewport={"width": 1440, "height": 1000})
        page_h = ctx_h.new_page()
        page_h.set_default_timeout(15000)
        page_h.add_init_script(GL_INIT_SCRIPT)
        page_h.goto(f"http://127.0.0.1:{PORT}/", wait_until="load")
        page_h.wait_for_selector("#Home canvas")
        # Pause mid-entrance (~250ms after load) by scrolling offscreen to #Contact
        page_h.wait_for_timeout(250)
        page_h.evaluate("document.querySelector('#Contact').scrollIntoView({ behavior: 'instant', block: 'start' })")
        page_h.wait_for_timeout(500)
        h_off_draws = get_draws(page_h)["hero"]
        page_h.wait_for_timeout(800)
        h_off_delta = get_draws(page_h)["hero"] - h_off_draws

        # Return to #Home and verify hero resumes cleanly and renders non-blank astronaut
        page_h.evaluate("window.scrollTo(0, 0)")
        page_h.wait_for_timeout(800)
        h_res_start = get_draws(page_h)["hero"]
        page_h.wait_for_timeout(600)
        h_res_delta = get_draws(page_h)["hero"] - h_res_start
        hero_png = page_h.locator("#Home canvas").screenshot()
        hero_stats = globe_pixel_stats(hero_png)
        report["results"]["hero_mid_entrance_pause_resume"] = {
            "offscreen_hero_draws_800ms": h_off_delta,
            "resumed_hero_draws_600ms": h_res_delta,
            "resumed_bright_pixels": hero_stats["bright_pixels"],
        }
        print(f" Hero mid-entrance pause/resume: {report['results']['hero_mid_entrance_pause_resume']}", flush=True)
        ctx_h.close()

        if mode == "after":
            assert len(report["errors"]) == 0, f"Page errors: {report['errors']}"
            assert init_stats["bright_pixels"] > 30000, f"Initial reduced globe missing map dots (expected >30000): {init_stats}"
            assert idle_init == 0, f"Expected 0 idle draws after initial reduced globe, got {idle_init}"
            assert draws_after_resize - draws_before_resize > 0, "Expected redraw on resize while reduced"
            assert resize_stats["bright_pixels"] > 30000, f"Post-resize reduced globe missing map dots: {resize_stats}"
            assert idle_post_resize == 0, f"Expected 0 idle draws after resize, got {idle_post_resize}"
            assert draws_after_drag - draws_before_drag > 0, "Expected redraw during drag while reduced"
            assert drag_diff > 5000, f"Expected visible rotation pixel change after reduced drag, got {drag_diff}"
            assert idle_post_drag == 0, f"Expected 0 idle draws after reduced drag release, got {idle_post_drag}"
            assert offscreen_draws_at_home == 0, f"Expected 0 offscreen globe draws at #Home, got {offscreen_draws_at_home}"
            assert entered_stats["bright_pixels"] > 30000, f"Reduced globe entered from offscreen missing map dots: {entered_stats}"
            assert idle_entered == 0, f"Expected 0 idle draws after offscreen entry, got {idle_entered}"
            assert normal_draws > 0 and normal_drag_diff > 500
            assert rt_reduced_idle == 0 and rt_reduced_stats["bright_pixels"] > 2000
            assert rt_resumed_draws > 0
            assert rt_hidden_draws == 0 and rt_unhidden_draws > 0
            assert h_off_delta == 0 and h_res_delta > 0 and hero_stats["bright_pixels"] > 2000
            print("\n>>> ALL TASK 08A AFTER-MODE ASSERTIONS PASSED! <<<", flush=True)

        summary_path = os.path.join(RECEIPTS_DIR, f"task08a-{mode}-summary.json")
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
