import argparse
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

INSTRUMENT_INIT_SCRIPT = """(() => {
    window.__t08 = {
        globeDraws: 0,
        heroDraws: 0,
        particleFrames: 0,
        particleArcs: 0,
        particleCanvasRef: null,
        globeCanvasRef: null,
        domMutationsOnMouseMove: 0,
    };

    function wrapGL(proto) {
        if (!proto || proto.__wrappedT08) return;
        proto.__wrappedT08 = true;
        for (const fnName of ['drawElements', 'drawArrays', 'drawElementsInstanced', 'drawArraysInstanced']) {
            const orig = proto[fnName];
            if (typeof orig !== 'function') continue;
            proto[fnName] = function(...args) {
                const canvas = this.canvas;
                if (canvas && canvas.closest) {
                    if (canvas.closest('#About')) {
                        window.__t08.globeDraws += 1;
                        if (!window.__t08.globeCanvasRef) window.__t08.globeCanvasRef = canvas;
                    } else if (canvas.closest('#Home')) {
                        window.__t08.heroDraws += 1;
                    }
                }
                return orig.apply(this, args);
            };
        }
    }
    if (window.WebGLRenderingContext) wrapGL(window.WebGLRenderingContext.prototype);
    if (window.WebGL2RenderingContext) wrapGL(window.WebGL2RenderingContext.prototype);

    if (window.CanvasRenderingContext2D && !CanvasRenderingContext2D.prototype.__wrappedT08) {
        CanvasRenderingContext2D.prototype.__wrappedT08 = true;
        const origClear = CanvasRenderingContext2D.prototype.clearRect;
        CanvasRenderingContext2D.prototype.clearRect = function(...args) {
            if (this.canvas && this.canvas.closest && this.canvas.closest('#Contact')) {
                window.__t08.particleFrames += 1;
                if (!window.__t08.particleCanvasRef) window.__t08.particleCanvasRef = this.canvas;
            }
            return origClear.apply(this, args);
        };
        const origArc = CanvasRenderingContext2D.prototype.arc;
        CanvasRenderingContext2D.prototype.arc = function(...args) {
            if (this.canvas && this.canvas.closest && this.canvas.closest('#Contact')) {
                window.__t08.particleArcs += 1;
            }
            return origArc.apply(this, args);
        };
    }
})();"""


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        pass

    def copyfile(self, source, outputfile):
        try:
            super().copyfile(source, outputfile)
        except (BrokenPipeError, ConnectionAbortedError, ConnectionResetError):
            pass


def snap_stats(page):
    return page.evaluate("""() => ({
        globeDraws: window.__t08.globeDraws,
        heroDraws: window.__t08.heroDraws,
        particleFrames: window.__t08.particleFrames,
        particleArcs: window.__t08.particleArcs,
    })""")


def measure_window(page, ms=1000):
    a = snap_stats(page)
    page.wait_for_timeout(ms)
    b = snap_stats(page)
    p_frames = b["particleFrames"] - a["particleFrames"]
    p_arcs = b["particleArcs"] - a["particleArcs"]
    return {
        "globe_draws": b["globeDraws"] - a["globeDraws"],
        "hero_draws": b["heroDraws"] - a["heroDraws"],
        "particle_frames": p_frames,
        "particle_arcs": p_arcs,
        "arcs_per_frame": round(p_arcs / p_frames, 1) if p_frames > 0 else 0,
        "window_ms": ms,
    }


parser = argparse.ArgumentParser()
parser.add_argument("--mode", choices=["baseline", "after"], required=True)
args = parser.parse_args()
mode = args.mode

handler = functools.partial(QuietHandler, directory=DIST_DIR)
httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
PORT = httpd.server_address[1]
threading.Thread(target=httpd.serve_forever, daemon=True).start()
print(f"[TASK08-{mode.upper()}] Serving {DIST_DIR} on http://127.0.0.1:{PORT}", flush=True)

report = {"mode": mode, "conditions": {}, "measurements": {}, "errors": []}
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

        ctx = browser.new_context(viewport={"width": 1440, "height": 1000})
        page = ctx.new_page()
        page.set_default_timeout(15000)
        page.add_init_script(INSTRUMENT_INIT_SCRIPT)
        page.on("pageerror", lambda err: report["errors"].append(str(err)))

        # -----------------------------------------------------------------
        # 1. AT #Home: Globe & Particles should be offscreen; Hero active
        # -----------------------------------------------------------------
        page.goto(f"http://127.0.0.1:{PORT}/", wait_until="load")
        page.wait_for_selector("#Home canvas")
        page.wait_for_timeout(1000)

        at_home = measure_window(page, 1000)
        orbit_at_home = page.evaluate("""() => {
            const el = document.querySelector('#About .animate-orbit');
            return el ? getComputedStyle(el).animationPlayState : 'missing';
        }""")
        report["measurements"]["at_home_1000ms"] = {**at_home, "orbit_play_state": orbit_at_home}
        print(f" At #Home (1000ms): {at_home}, orbit={orbit_at_home}", flush=True)

        # -----------------------------------------------------------------
        # 2. AT #About: Globe & OrbitingCircles visible; Hero & Particles offscreen
        # -----------------------------------------------------------------
        page.evaluate("document.querySelector('#About').scrollIntoView({ behavior: 'instant', block: 'start' })")
        page.wait_for_timeout(500)
        at_about = measure_window(page, 1000)
        orbit_at_about = page.evaluate("""() => {
            const el = document.querySelector('#About .animate-orbit');
            return el ? getComputedStyle(el).animationPlayState : 'missing';
        }""")
        report["measurements"]["at_about_1000ms"] = {**at_about, "orbit_play_state": orbit_at_about}
        print(f" At #About (1000ms): {at_about}, orbit={orbit_at_about}", flush=True)

        # Capture #About (Globe + OrbitingCircles + Drag Cards + CopyEmailButton)
        about_shot = os.path.join(SCREENSHOTS_DIR, f"task08-{mode}-about-1440x1000.png")
        page.screenshot(path=about_shot)
        print(f" Saved: {about_shot}", flush=True)

        # Verify Globe drag interaction while visible
        globe_box = page.locator("#About canvas").bounding_box()
        if globe_box:
            cx, cy = globe_box["x"] + globe_box["width"] / 2, globe_box["y"] + globe_box["height"] / 2
            page.mouse.move(cx, cy)
            page.mouse.down()
            page.mouse.move(cx + 80, cy, steps=5)
            page.mouse.up()

        # Verify CopyEmailButton remains interactive
        copy_btn = page.locator("#About button:has-text('Copy Email')")
        assert copy_btn.count() >= 1, "Copy Email button missing in #About"

        # -----------------------------------------------------------------
        # 3. AT #Contact: Particles visible; Hero & Globe offscreen; Form typing & Resize
        # -----------------------------------------------------------------
        page.evaluate("document.querySelector('#Contact').scrollIntoView({ behavior: 'instant', block: 'start' })")
        page.wait_for_timeout(650)
        at_contact = measure_window(page, 1000)
        report["measurements"]["at_contact_1000ms"] = at_contact
        print(f" At #Contact (1000ms): {at_contact}", flush=True)

        # Capture #Contact (Particles + Form)
        contact_shot = os.path.join(SCREENSHOTS_DIR, f"task08-{mode}-contact-1440x1000.png")
        page.screenshot(path=contact_shot)
        print(f" Saved: {contact_shot}", flush=True)

        # Move pointer across #Contact and verify typing in contact input (NO submit!)
        for x in range(300, 900, 60):
            page.mouse.move(x, 500)
        name_input = page.locator("#Contact input#name")
        name_input.click()
        name_input.fill("Test Typing Check")
        assert name_input.input_value() == "Test Typing Check"
        name_input.fill("")

        # Verify particle count stays bounded across viewport resize
        page.set_viewport_size({"width": 1280, "height": 800})
        page.wait_for_timeout(350)
        page.set_viewport_size({"width": 1440, "height": 1000})
        page.wait_for_timeout(350)
        after_resize_contact = measure_window(page, 800)
        report["measurements"]["contact_after_resize_800ms"] = after_resize_contact
        print(f" #Contact after resize (800ms): {after_resize_contact}", flush=True)

        # -----------------------------------------------------------------
        # 4. SYNTHETIC DOCUMENT HIDDEN AT #About: Globe & Orbit should pause
        # -----------------------------------------------------------------
        page.evaluate("document.querySelector('#About').scrollIntoView({ behavior: 'instant', block: 'start' })")
        page.wait_for_timeout(400)
        page.evaluate("""() => {
            Object.defineProperty(document, 'hidden', { configurable: true, get: () => true });
            Object.defineProperty(document, 'visibilityState', { configurable: true, get: () => 'hidden' });
            document.dispatchEvent(new Event('visibilitychange'));
        }""")
        page.wait_for_timeout(500)
        hidden_at_about = measure_window(page, 1000)
        orbit_hidden = page.evaluate("""() => {
            const el = document.querySelector('#About .animate-orbit');
            return el ? getComputedStyle(el).animationPlayState : 'missing';
        }""")
        report["measurements"]["synthetic_hidden_at_about_1000ms"] = {**hidden_at_about, "orbit_play_state": orbit_hidden}
        print(f" Synthetic hidden at #About (1000ms): {hidden_at_about}, orbit={orbit_hidden}", flush=True)

        # Restore visibility & verify Globe resumes without recreating canvas
        page.evaluate("""() => {
            Object.defineProperty(document, 'hidden', { configurable: true, get: () => false });
            Object.defineProperty(document, 'visibilityState', { configurable: true, get: () => 'visible' });
            document.dispatchEvent(new Event('visibilitychange'));
        }""")
        page.wait_for_timeout(400)
        unhidden_at_about = measure_window(page, 800)
        globe_preserved = page.evaluate("document.querySelector('#About canvas') === window.__t08.globeCanvasRef")
        report["measurements"]["unhidden_at_about_800ms"] = {**unhidden_at_about, "globe_canvas_preserved": globe_preserved}
        print(f" Unhidden at #About (800ms): {unhidden_at_about}, globe_preserved={globe_preserved}", flush=True)

        # -----------------------------------------------------------------
        # 5. FLIPWORDS OFFSCREEN CHECK: Word sequence stays paused at #Contact
        # -----------------------------------------------------------------
        page.evaluate("document.querySelector('#Contact').scrollIntoView({ behavior: 'instant', block: 'start' })")
        page.wait_for_timeout(300)
        word_before = page.evaluate("""() => {
            const el = document.querySelector('#Home .md\\\\:flex .z-10.inline-block');
            return el ? el.textContent.trim() : '';
        }""")
        page.wait_for_timeout(3400)
        word_after = page.evaluate("""() => {
            const el = document.querySelector('#Home .md\\\\:flex .z-10.inline-block');
            return el ? el.textContent.trim() : '';
        }""")
        report["measurements"]["flipwords_offscreen_3400ms"] = {
            "word_before": word_before,
            "word_after": word_after,
            "stayed_paused": word_before == word_after,
        }
        print(f" FlipWords offscreen 3.4s: before={word_before!r}, after={word_after!r}", flush=True)

        # -----------------------------------------------------------------
        # 6. HERO REPEATED PAUSE/RESUME CONTINUITY CHECK (Carried Task 07 note)
        # -----------------------------------------------------------------
        page.evaluate("window.scrollTo(0, 0)")
        page.wait_for_timeout(500)
        hero_return_1 = measure_window(page, 600)
        page.evaluate("document.querySelector('#Contact').scrollIntoView({ behavior: 'instant', block: 'start' })")
        page.wait_for_timeout(500)
        hero_off_2 = measure_window(page, 600)
        page.evaluate("window.scrollTo(0, 0)")
        page.wait_for_timeout(500)
        hero_return_2 = measure_window(page, 600)
        report["measurements"]["hero_repeated_cycle"] = {
            "return_1_draws": hero_return_1["hero_draws"],
            "offscreen_2_draws": hero_off_2["hero_draws"],
            "return_2_draws": hero_return_2["hero_draws"],
        }
        print(f" Hero repeated cycle: {report['measurements']['hero_repeated_cycle']}", flush=True)

        ctx.close()

        if mode == "after":
            assert len(report["errors"]) == 0, f"Page errors: {report['errors']}"
            assert at_home["globe_draws"] == 0, f"Expected 0 globe draws at #Home, got {at_home}"
            assert at_home["particle_frames"] == 0, f"Expected 0 particle frames at #Home, got {at_home}"
            assert orbit_at_home == "paused", f"Expected orbit paused at #Home, got {orbit_at_home}"
            assert at_about["globe_draws"] > 0, f"Expected active globe draws at #About, got {at_about}"
            assert at_about["particle_frames"] == 0, f"Expected 0 particle frames at #About, got {at_about}"
            assert orbit_at_about == "running", f"Expected orbit running at #About, got {orbit_at_about}"
            assert at_contact["particle_frames"] > 0, f"Expected active particles at #Contact, got {at_contact}"
            assert at_contact["globe_draws"] == 0, f"Expected 0 globe draws at #Contact, got {at_contact}"
            assert at_contact["hero_draws"] == 0, f"Expected 0 hero draws at #Contact, got {at_contact}"
            assert 190 <= at_contact["arcs_per_frame"] <= 210, f"Expected bounded ~200 particles/frame, got {at_contact['arcs_per_frame']}"
            assert 190 <= after_resize_contact["arcs_per_frame"] <= 210, f"Particle count drifted after resize: {after_resize_contact['arcs_per_frame']}"
            assert hidden_at_about["globe_draws"] == 0, f"Expected 0 globe draws when hidden, got {hidden_at_about}"
            assert orbit_hidden == "paused", f"Expected orbit paused when hidden, got {orbit_hidden}"
            assert unhidden_at_about["globe_draws"] > 0, f"Expected globe to resume on unhide, got {unhidden_at_about}"
            assert globe_preserved is True, "Globe canvas was unexpectedly recreated!"
            assert report["measurements"]["flipwords_offscreen_3400ms"]["stayed_paused"], "FlipWords advanced while offscreen!"
            assert hero_return_1["hero_draws"] > 0 and hero_off_2["hero_draws"] == 0 and hero_return_2["hero_draws"] > 0
            print("\n>>> ALL TASK 08 AFTER-MODE LIFECYCLE ASSERTIONS PASSED! <<<", flush=True)

        summary_path = os.path.join(RECEIPTS_DIR, f"task08-{mode}-summary.json")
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
