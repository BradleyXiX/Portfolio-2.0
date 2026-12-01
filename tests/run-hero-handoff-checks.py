import argparse
import functools
import http.server
import json
import os
import sys
import tempfile
import threading
import time
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

REPO_DIR = Path(__file__).resolve().parent.parent
DIST_DIR = REPO_DIR / "dist"
DESKTOP_POSTER = REPO_DIR / "public" / "assets" / "optimized" / "hero-astronaut-still.webp"
MOBILE_POSTER = REPO_DIR / "public" / "assets" / "optimized" / "hero-astronaut-still-mobile.webp"


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    extensions_map = {
        **http.server.SimpleHTTPRequestHandler.extensions_map,
        ".js": "application/javascript",
        ".mjs": "application/javascript",
        ".css": "text/css",
        ".svg": "image/svg+xml",
        ".webp": "image/webp",
        ".glb": "model/gltf-binary",
        ".png": "image/png",
        ".jpg": "image/jpeg",
    }

    def log_message(self, format, *args):
        pass

    def copyfile(self, source, outputfile):
        try:
            super().copyfile(source, outputfile)
        except (BrokenPipeError, ConnectionAbortedError, ConnectionResetError):
            pass


def start_server(directory: Path):
    handler = functools.partial(QuietHandler, directory=str(directory))
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    port = server.server_address[1]
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server, f"http://127.0.0.1:{port}"


def region_opaque_ratio(im: Image.Image, box: tuple[int, int, int, int], alpha_threshold: int = 16) -> float:
    crop = im.crop(box)
    if crop.mode != "RGBA":
        return 1.0
    alpha_bytes = crop.getchannel("A").tobytes()
    total = len(alpha_bytes)
    if total == 0:
        return 0.0
    opaque = sum(1 for a in alpha_bytes if a > alpha_threshold)
    return opaque / total


def check_posters():
    report = {"desktop": {}, "mobile": {}, "passed": True, "failures": []}

    # Desktop poster check (1440x1000)
    if not DESKTOP_POSTER.exists():
        report["passed"] = False
        report["failures"].append(f"Missing desktop poster: {DESKTOP_POSTER}")
    else:
        im = Image.open(DESKTOP_POSTER)
        w, h = im.size
        has_alpha = "A" in im.getbands()
        navbar_left_opaque = region_opaque_ratio(im, (0, 0, int(w * 0.45), int(h * 0.07)))
        heading_opaque = region_opaque_ratio(im, (int(w * 0.08), int(h * 0.14), int(w * 0.46), int(h * 0.48)))
        art_opaque = region_opaque_ratio(im, (int(w * 0.48), int(h * 0.05), int(w * 0.96), int(h * 0.96)))
        report["desktop"] = {
            "path": str(DESKTOP_POSTER),
            "bytes": DESKTOP_POSTER.stat().st_size,
            "size": [w, h],
            "mode": im.mode,
            "hasAlpha": has_alpha,
            "navbarLeftOpaqueRatio": round(navbar_left_opaque, 4),
            "headingRegionOpaqueRatio": round(heading_opaque, 4),
            "artRegionOpaqueRatio": round(art_opaque, 4),
        }
        if not has_alpha:
            report["passed"] = False
            report["failures"].append(f"Desktop poster lacks alpha channel (mode={im.mode}); likely full-page screenshot.")
        if navbar_left_opaque > 0.01:
            report["passed"] = False
            report["failures"].append(f"Desktop poster has opaque pixels in navbar region ({navbar_left_opaque:.2%}); baked-in UI detected.")
        if heading_opaque > 0.01:
            report["passed"] = False
            report["failures"].append(f"Desktop poster has opaque pixels in hero heading region ({heading_opaque:.2%}); baked-in copy detected.")
        if art_opaque < 0.08:
            report["passed"] = False
            report["failures"].append(f"Desktop poster lacks sufficient astronaut artwork in right region ({art_opaque:.2%}).")

    # Mobile poster check (390x844)
    if not MOBILE_POSTER.exists():
        report["passed"] = False
        report["failures"].append(f"Missing mobile poster: {MOBILE_POSTER}")
    else:
        im = Image.open(MOBILE_POSTER)
        w, h = im.size
        has_alpha = "A" in im.getbands()
        navbar_opaque = region_opaque_ratio(im, (0, 0, w, int(h * 0.07)))
        heading_opaque = region_opaque_ratio(im, (int(w * 0.05), int(h * 0.08), int(w * 0.95), int(h * 0.16)))
        overall_opaque = region_opaque_ratio(im, (0, 0, w, h))
        art_opaque = region_opaque_ratio(im, (int(w * 0.05), int(h * 0.42), int(w * 0.95), int(h * 0.98)))
        report["mobile"] = {
            "path": str(MOBILE_POSTER),
            "bytes": MOBILE_POSTER.stat().st_size,
            "size": [w, h],
            "mode": im.mode,
            "hasAlpha": has_alpha,
            "navbarOpaqueRatio": round(navbar_opaque, 4),
            "headingRegionOpaqueRatio": round(heading_opaque, 4),
            "overallOpaqueRatio": round(overall_opaque, 4),
            "artRegionOpaqueRatio": round(art_opaque, 4),
        }
        if not has_alpha or overall_opaque > 0.6:
            report["passed"] = False
            report["failures"].append(f"Mobile poster lacks transparent background (mode={im.mode}, opaque={overall_opaque:.2%}).")
        if navbar_opaque > 0.01:
            report["passed"] = False
            report["failures"].append(f"Mobile poster has opaque pixels in navbar region ({navbar_opaque:.2%}).")
        if heading_opaque > 0.01:
            report["passed"] = False
            report["failures"].append(f"Mobile poster has opaque pixels in mobile heading region ({heading_opaque:.2%}).")
        if art_opaque < 0.08:
            report["passed"] = False
            report["failures"].append(f"Mobile poster lacks sufficient astronaut artwork in lower region ({art_opaque:.2%}).")

    return report


def sample_state(page):
    return page.evaluate("""() => {
        const home = document.getElementById('Home');
        const h1 = document.querySelector('#Home h1, #Home p');
        const fallback = document.querySelector('[data-hero-fallback]');
        const fallbackImg = document.querySelector('[data-hero-fallback] img');
        const sceneStage = document.querySelector('[data-hero-scene-stage]');
        const canvas = document.querySelector('#Home canvas');
        const retryBtn = document.querySelector('[data-hero-retry]');
        const bodyText = (document.body.innerText || '').trim();
        const hasZeroLoaded = /\\d+(?:\\.\\d+)?%\\s*Loaded/i.test(bodyText);
        const fbStyle = fallback ? getComputedStyle(fallback) : null;
        const stageStyle = sceneStage ? getComputedStyle(sceneStage) : null;
        return {
            hash: window.location.hash,
            scrollY: Math.round(window.scrollY),
            sceneState: home ? home.getAttribute('data-hero-scene-state') : null,
            fallbackAttr: fallback ? fallback.getAttribute('data-hero-fallback') : null,
            fallbackOpacity: fbStyle ? parseFloat(fbStyle.opacity) : null,
            fallbackVisible: Boolean(fallback && fbStyle && parseFloat(fbStyle.opacity) > 0.05 && fbStyle.visibility !== 'hidden'),
            fallbackImgSrc: fallbackImg ? fallbackImg.currentSrc || fallbackImg.getAttribute('src') : null,
            fallbackImgNaturalWidth: fallbackImg ? fallbackImg.naturalWidth : 0,
            stageOpacity: stageStyle ? parseFloat(stageStyle.opacity) : null,
            canvasCount: document.querySelectorAll('#Home canvas').length,
            hasCanvas: Boolean(canvas),
            hasRetryButton: Boolean(retryBtn),
            hasPercentLoadedText: hasZeroLoaded,
            headingVisible: Boolean(h1 && parseFloat(getComputedStyle(h1).opacity) >= 0.5),
        };
    }""")


def wait_until(predicate, timeout_s=12.0, step_s=0.1):
    deadline = time.perf_counter() + timeout_s
    last = None
    while time.perf_counter() < deadline:
        last = predicate()
        if last:
            return last
        time.sleep(step_s)
    return last


def run_browser_checks(out_dir: Path):
    if not DIST_DIR.is_dir():
        raise RuntimeError(f"dist directory not found at {DIST_DIR}. Run npm run build first.")

    server, base_url = start_server(DIST_DIR)
    results = {"baseUrl": base_url, "checks": {}, "failures": []}

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True, args=["--use-gl=angle", "--use-angle=d3d11"])
            results["browserVersion"] = browser.version

            # 1. Desktop staged handoff (hold module -> release module, hold model -> release model)
            for label, vp in [("desktop_staged", {"width": 1440, "height": 1000}), ("mobile_staged", {"width": 390, "height": 844})]:
                ctx = browser.new_context(viewport=vp)
                page = ctx.new_page()
                cdp = ctx.new_cdp_session(page)
                cdp.send("Network.enable")
                cdp.send("Network.setCacheDisabled", {"cacheDisabled": True})

                pageerrors = []
                page.on("pageerror", lambda e: pageerrors.append(str(e)))

                held_mod = []
                held_glb = []
                page.route("**/assets/HeroScene-*.js", lambda r: held_mod.append(r))
                page.route("**/*.glb", lambda r: held_glb.append(r))

                page.goto(base_url + "/", wait_until="domcontentloaded", timeout=15000)
                time.sleep(2.3)
                st_mod = sample_state(page)
                page.screenshot(path=str(out_dir / f"01-{label}-module-pending.png"))

                # Release module, keep GLB held
                for r in held_mod:
                    r.continue_()
                held_mod.clear()
                time.sleep(1.2)
                st_glb = sample_state(page)
                page.screenshot(path=str(out_dir / f"01-{label}-model-pending.png"))

                # Release GLB, wait for ready handoff
                for r in held_glb:
                    r.continue_()
                held_glb.clear()
                ready_ok = wait_until(lambda: sample_state(page)["sceneState"] == "ready", timeout_s=15.0)
                time.sleep(0.5)
                st_ready = sample_state(page)
                page.screenshot(path=str(out_dir / f"01-{label}-ready.png"))

                page.unroute_all(behavior="ignoreErrors")
                ctx.close()

                results["checks"][label] = {
                    "modulePending": st_mod,
                    "modelPending": st_glb,
                    "ready": st_ready,
                    "readyReached": bool(ready_ok),
                    "pageerrors": pageerrors,
                }
                if not st_mod["fallbackVisible"] or st_mod["hasPercentLoadedText"]:
                    results["failures"].append(f"{label}: modulePending fallback invalid: {st_mod}")
                if not st_glb["fallbackVisible"] or st_glb["hasPercentLoadedText"]:
                    results["failures"].append(f"{label}: modelPending dropped poster or showed % Loaded: {st_glb}")
                if not ready_ok or st_ready["fallbackVisible"] or not st_ready["hasCanvas"] or st_ready["canvasCount"] != 1:
                    results["failures"].append(f"{label}: ready handoff invalid: {st_ready}")
                if pageerrors:
                    results["failures"].append(f"{label}: pageerrors: {pageerrors}")

            # 2. Failure cases: module abort, GLB abort, unsupported WebGL, context lost
            for fail_name, route_pattern in [("fail_module", "**/assets/HeroScene-*.js"), ("fail_model", "**/*.glb")]:
                ctx = browser.new_context(viewport={"width": 1440, "height": 1000})
                page = ctx.new_page()
                pageerrors = []
                console_msgs = []
                page.on("pageerror", lambda e: pageerrors.append(str(e)))
                page.on("console", lambda m: console_msgs.append({"type": m.type, "text": m.text}))
                page.route(route_pattern, lambda r: r.abort("failed"))
                page.goto(base_url + "/", wait_until="domcontentloaded", timeout=15000)
                wait_until(lambda: sample_state(page)["sceneState"] == "error", timeout_s=5.0)
                time.sleep(2.0)
                st = sample_state(page)
                # Verify navbar link is clickable and not blocked
                nav_href = page.locator('a[href="#Projects"]').first.get_attribute("href")
                page.screenshot(path=str(out_dir / f"01-{fail_name}.png"))
                page.unroute_all(behavior="ignoreErrors")
                ctx.close()
                results["checks"][fail_name] = {"state": st, "navHref": nav_href, "pageerrors": pageerrors, "console": console_msgs}
                if st["fallbackAttr"] != "error" or not st["fallbackVisible"] or st["hasPercentLoadedText"]:
                    results["failures"].append(f"{fail_name}: expected clean error fallback, got {st}")
                if st["fallbackImgNaturalWidth"] <= 0:
                    results["failures"].append(f"{fail_name}: fallback image did not load: {st}")

            # Unsupported WebGL check
            ctx = browser.new_context(viewport={"width": 1440, "height": 1000})
            page = ctx.new_page()
            pageerrors = []
            page.on("pageerror", lambda e: pageerrors.append(str(e)))
            page.add_init_script("""(() => {
                const orig = HTMLCanvasElement.prototype.getContext;
                HTMLCanvasElement.prototype.getContext = function(type, ...args) {
                    if (type && (type.includes('webgl') || type === 'experimental-webgl')) return null;
                    return orig.call(this, type, ...args);
                };
            })();""")
            page.goto(base_url + "/", wait_until="domcontentloaded", timeout=15000)
            time.sleep(2.2)
            st_nowebgl = sample_state(page)
            page.screenshot(path=str(out_dir / "01-fail-no-webgl.png"))
            ctx.close()
            results["checks"]["fail_no_webgl"] = {"state": st_nowebgl, "pageerrors": pageerrors}
            if st_nowebgl["fallbackAttr"] != "error" or not st_nowebgl["fallbackVisible"] or st_nowebgl["hasCanvas"]:
                results["failures"].append(f"fail_no_webgl: expected clean fallback without canvas, got {st_nowebgl}")

            # WebGL context lost check
            ctx = browser.new_context(viewport={"width": 1440, "height": 1000})
            page = ctx.new_page()
            pageerrors = []
            page.on("pageerror", lambda e: pageerrors.append(str(e)))
            page.goto(base_url + "/", wait_until="domcontentloaded", timeout=15000)
            wait_until(lambda: sample_state(page)["sceneState"] == "ready", timeout_s=15.0)
            page.evaluate("""() => {
                const canvas = document.querySelector('#Home canvas');
                if (canvas) {
                    canvas.dispatchEvent(new Event('webglcontextlost', { cancelable: true }));
                }
            }""")
            wait_until(lambda: sample_state(page)["sceneState"] == "error", timeout_s=5.0)
            time.sleep(0.4)
            st_ctx_lost = sample_state(page)
            page.screenshot(path=str(out_dir / "01-fail-context-lost.png"))
            ctx.close()
            results["checks"]["fail_context_lost"] = {"state": st_ctx_lost, "pageerrors": pageerrors}
            if st_ctx_lost["fallbackAttr"] != "error" or not st_ctx_lost["fallbackVisible"] or st_ctx_lost["hasCanvas"]:
                results["failures"].append(f"fail_context_lost: expected clean fallback after context lost, got {st_ctx_lost}")

            # 3. Reduced motion (first load in demand mode)
            ctx = browser.new_context(viewport={"width": 1440, "height": 1000}, reduced_motion="reduce")
            page = ctx.new_page()
            pageerrors = []
            page.on("pageerror", lambda e: pageerrors.append(str(e)))
            page.goto(base_url + "/", wait_until="domcontentloaded", timeout=15000)
            rm_ready = wait_until(lambda: sample_state(page)["sceneState"] == "ready", timeout_s=15.0)
            time.sleep(0.5)
            st_rm = sample_state(page)
            page.screenshot(path=str(out_dir / "01-reduced-motion-ready.png"))
            ctx.close()
            results["checks"]["reduced_motion"] = {"readyReached": bool(rm_ready), "state": st_rm, "pageerrors": pageerrors}
            if not rm_ready or st_rm["fallbackVisible"] or not st_rm["hasCanvas"] or pageerrors:
                results["failures"].append(f"reduced_motion: failed to hand off cleanly: {st_rm}, errors={pageerrors}")

            # 4. Direct #About entry (offscreen deferral) -> scroll to #Home -> scroll away -> back
            ctx = browser.new_context(viewport={"width": 1440, "height": 1000})
            page = ctx.new_page()
            req_urls = []
            page.on("request", lambda r: req_urls.append(r.url))
            page.goto(base_url + "/#About", wait_until="domcontentloaded", timeout=15000)
            time.sleep(1.2)
            hero_on_about = any("HeroScene-" in u or u.endswith(".glb") for u in req_urls)
            # Scroll back to #Home
            page.evaluate("window.scrollTo(0, 0)")
            home_ready = wait_until(lambda: sample_state(page)["sceneState"] == "ready", timeout_s=15.0)
            st_home_once = sample_state(page)
            # Scroll away to #About and back to #Home
            page.evaluate("document.getElementById('About').scrollIntoView()")
            time.sleep(0.4)
            page.evaluate("window.scrollTo(0, 0)")
            time.sleep(0.6)
            st_home_twice = sample_state(page)
            ctx.close()
            results["checks"]["offscreen_and_return"] = {
                "heroFetchedOnAbout": hero_on_about,
                "homeReadyAfterScroll": bool(home_ready),
                "stateFirstReturn": st_home_once,
                "stateSecondReturn": st_home_twice,
            }
            if hero_on_about:
                results["failures"].append("offscreen_and_return: HeroScene/GLB was fetched while starting on #About")
            if not home_ready or st_home_twice["canvasCount"] != 1 or st_home_twice["sceneState"] != "ready":
                results["failures"].append(f"offscreen_and_return: invalid state after return: {st_home_twice}")

            # 5. Unmount while pending (navigate away while GLB is held)
            ctx = browser.new_context(viewport={"width": 1440, "height": 1000})
            page = ctx.new_page()
            pageerrors = []
            page.on("pageerror", lambda e: pageerrors.append(str(e)))
            held = []
            page.route("**/*.glb", lambda r: held.append(r))
            page.goto(base_url + "/", wait_until="domcontentloaded", timeout=15000)
            time.sleep(1.0)
            page.goto("about:blank")
            for r in held:
                try:
                    r.abort("aborted")
                except Exception:
                    pass
            page.unroute_all(behavior="ignoreErrors")
            time.sleep(0.3)
            ctx.close()
            results["checks"]["unmount_while_pending"] = {"pageerrors": pageerrors}
            if pageerrors:
                results["failures"].append(f"unmount_while_pending: pageerrors={pageerrors}")

            browser.close()
    finally:
        server.shutdown()

    return results


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--poster-only", action="store_true", help="Only run poster cleanliness checks")
    parser.add_argument("--out-dir", type=str, default="", help="Directory to write screenshots and JSON report")
    args = parser.parse_args()

    out_dir = Path(args.out_dir) if args.out_dir else Path(tempfile.mkdtemp(prefix="hero-handoff-"))
    out_dir.mkdir(parents=True, exist_ok=True)

    poster_res = check_posters()
    print("POSTER CHECK:", json.dumps(poster_res, indent=2))

    if args.poster_only:
        sys.exit(0 if poster_res["passed"] else 1)

    browser_res = run_browser_checks(out_dir)
    combined = {"poster": poster_res, "browser": browser_res}
    report_path = out_dir / "01-hero-handoff-raw.json"
    report_path.write_text(json.dumps(combined, indent=2), encoding="utf-8")
    print(f"WROTE {report_path}")

    all_failures = list(poster_res["failures"]) + list(browser_res["failures"])
    if all_failures:
        print("FAILURES:")
        for f in all_failures:
            print(" -", f)
        sys.exit(1)
    print("ALL HERO HANDOFF CHECKS PASSED")
    sys.exit(0)


if __name__ == "__main__":
    main()
