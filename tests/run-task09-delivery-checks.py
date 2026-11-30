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


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        pass

    def copyfile(self, source, outputfile):
        try:
            super().copyfile(source, outputfile)
        except (BrokenPipeError, ConnectionAbortedError, ConnectionResetError):
            pass


def collect_resources(page):
    return page.evaluate("""() => performance.getEntriesByType('resource').map(r => ({
        name: r.name.replace(/^https?:\\/\\/[^/]+/, ''),
        transferSize: r.transferSize,
        encodedBodySize: r.encodedBodySize,
        decodedBodySize: r.decodedBodySize,
        duration: Number(r.duration.toFixed(1)),
    }))""")


handler = functools.partial(QuietHandler, directory=DIST_DIR)
httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
PORT = httpd.server_address[1]
threading.Thread(target=httpd.serve_forever, daemon=True).start()
print(f"[TASK09] Serving {DIST_DIR} on http://127.0.0.1:{PORT}", flush=True)

report = {"conditions": {}, "root_load": {}, "projects_direct_load": {}, "failure_fallback": {}, "cached_and_mobile": {}, "errors": []}
browser = None
try:
    with sync_playwright() as p:
        launch_args = ["--use-gl=angle", "--use-angle=d3d11"]
        browser = p.chromium.launch(headless=True, args=launch_args)
        report["conditions"] = {
            "browser": f"Chromium {browser.version}",
            "launch_args": launch_args,
            "network": "unthrottled loopback (127.0.0.1, uncompressed HTTP)",
        }

        # -----------------------------------------------------------------
        # 1. FRESH ROOT LOAD (1440x1000)
        # -----------------------------------------------------------------
        print("\n=== 1. Fresh Root Load (1440x1000) ===", flush=True)
        ctx_root = browser.new_context(viewport={"width": 1440, "height": 1000})
        page_root = ctx_root.new_page()
        page_root.set_default_timeout(15000)
        page_root.on("pageerror", lambda e: report["errors"].append(f"root: {e}"))

        page_root.goto(f"http://127.0.0.1:{PORT}/", wait_until="load")
        page_root.wait_for_selector("#Home canvas")
        page_root.wait_for_timeout(1600)

        res_root = collect_resources(page_root)
        names_root = [r["name"] for r in res_root]
        entry_js = [r for r in res_root if "/assets/index-" in r["name"] and r["name"].endswith(".js")]
        lazy_js = [r for r in res_root if "/assets/HeroScene-" in r["name"] and r["name"].endswith(".js")]
        glb_res = [r for r in res_root if r["name"].endswith(".glb")]
        opt_hero = [r for r in res_root if "/assets/optimized/mountain-" in r["name"] or "/assets/optimized/planets.webp" in r["name"]]
        raw_png_hero = [r for r in res_root if "/assets/mountain-" in r["name"] or "/assets/planets.png" in r["name"]]
        about_img_before_scroll = [r for r in res_root if "coding-pov" in r["name"]]

        report["root_load"] = {
            "entry_js_bytes": sum(r["transferSize"] for r in entry_js),
            "lazy_hero_js_bytes": sum(r["transferSize"] for r in lazy_js),
            "glb_bytes": sum(r["transferSize"] for r in glb_res),
            "optimized_hero_webp_count": len(opt_hero),
            "optimized_hero_webp_bytes": sum(r["transferSize"] for r in opt_hero),
            "fallback_hero_png_count": len(raw_png_hero),
            "about_coding_pov_loaded_at_top": len(about_img_before_scroll) > 0,
            "total_transfer_bytes": sum(r["transferSize"] for r in res_root),
        }
        print(f" Root load summary: {report['root_load']}", flush=True)
        assert len(entry_js) == 1, f"Expected 1 entry JS chunk, got {entry_js}"
        assert len(lazy_js) == 1, f"Expected 1 lazy HeroScene JS chunk on root load, got {lazy_js}"
        assert len(glb_res) == 1, f"Expected GLB loaded on root entry, got {glb_res}"
        assert len(opt_hero) == 4, f"Expected 4 optimized hero WebPs, got {opt_hero}"
        assert len(raw_png_hero) == 0, f"Unexpected fallback PNGs fetched in WebP-capable browser: {raw_png_hero}"

        root_shot = os.path.join(SCREENSHOTS_DIR, "task09-desktop-root-1440x1000.png")
        page_root.screenshot(path=root_shot)
        print(f" Saved: {root_shot}", flush=True)

        # Scroll to #About and verify coding-pov.webp loads cleanly
        page_root.evaluate("document.querySelector('#About').scrollIntoView({ behavior: 'instant', block: 'start' })")
        page_root.wait_for_timeout(600)
        res_after_about = collect_resources(page_root)
        coding_webp = [r for r in res_after_about if "/assets/optimized/coding-pov.webp" in r["name"]]
        coding_png = [r for r in res_after_about if "/assets/coding-pov.png" in r["name"]]
        assert len(coding_webp) == 1 and len(coding_png) == 0, f"Expected coding-pov.webp on #About, got webp={coding_webp}, png={coding_png}"
        report["root_load"]["about_coding_pov_webp_bytes"] = coding_webp[0]["transferSize"]
        about_shot = os.path.join(SCREENSHOTS_DIR, "task09-desktop-about-1440x1000.png")
        page_root.screenshot(path=about_shot)
        print(f" Saved: {about_shot} (coding-pov.webp={coding_webp[0]['transferSize']}B)", flush=True)

        # Cached return reload in same context
        page_root.reload(wait_until="load")
        page_root.wait_for_selector("#Home canvas")
        page_root.wait_for_timeout(600)
        report["cached_and_mobile"]["cached_reload_canvas_ok"] = page_root.locator("#Home canvas").count() == 1
        ctx_root.close()

        # -----------------------------------------------------------------
        # 2. DIRECT /#Projects ENTRY (No HeroScene JS or GLB fetched initially!)
        # -----------------------------------------------------------------
        print("\n=== 2. Direct /#Projects Entry (Deferred Heavy 3D Scene) ===", flush=True)
        ctx_proj = browser.new_context(viewport={"width": 1440, "height": 1000})
        page_proj = ctx_proj.new_page()
        page_proj.set_default_timeout(15000)
        page_proj.on("pageerror", lambda e: report["errors"].append(f"projects: {e}"))

        page_proj.goto(f"http://127.0.0.1:{PORT}/#Projects", wait_until="load")
        page_proj.wait_for_selector("#Projects")
        page_proj.wait_for_timeout(600)

        res_proj = collect_resources(page_proj)
        lazy_on_proj = [r for r in res_proj if "/assets/HeroScene-" in r["name"]]
        glb_on_proj = [r for r in res_proj if r["name"].endswith(".glb")]
        entry_on_proj = [r for r in res_proj if "/assets/index-" in r["name"] and r["name"].endswith(".js")]

        # Verify gallery is immediately interactive without HeroScene
        page_proj.locator("#project-trigger-2").click()
        page_proj.wait_for_function(
            "() => document.querySelector('#project-panel-2').closest('.projects-gallery-item').getBoundingClientRect().width > 500",
            timeout=3000,
        )

        # Now scroll up to #Home -> HeroScene + GLB should load ONCE and render canvas
        page_proj.evaluate("window.scrollTo(0, 0)")
        page_proj.wait_for_selector("#Home canvas", timeout=8000)
        page_proj.wait_for_timeout(800)
        res_after_scroll_home = collect_resources(page_proj)
        lazy_after_home = [r for r in res_after_scroll_home if "/assets/HeroScene-" in r["name"]]
        glb_after_home = [r for r in res_after_scroll_home if r["name"].endswith(".glb")]

        # Scroll back to #Projects and back to #Home -> must NOT reload module
        page_proj.evaluate("document.querySelector('#Projects').scrollIntoView({ behavior: 'instant', block: 'start' })")
        page_proj.wait_for_timeout(200)
        page_proj.evaluate("window.scrollTo(0, 0)")
        page_proj.wait_for_timeout(300)
        res_after_repeat = collect_resources(page_proj)
        lazy_after_repeat = [r for r in res_after_repeat if "/assets/HeroScene-" in r["name"]]

        report["projects_direct_load"] = {
            "entry_js_bytes": sum(r["transferSize"] for r in entry_on_proj),
            "lazy_hero_js_count_initial": len(lazy_on_proj),
            "glb_count_initial": len(glb_on_proj),
            "total_transfer_initial_bytes": sum(r["transferSize"] for r in res_proj),
            "lazy_hero_js_count_after_scroll_home": len(lazy_after_home),
            "glb_count_after_scroll_home": len(glb_after_home),
            "lazy_hero_js_count_after_repeat_scroll": len(lazy_after_repeat),
        }
        print(f" Direct /#Projects summary: {report['projects_direct_load']}", flush=True)
        assert len(lazy_on_proj) == 0, f"HeroScene chunk should NOT load on direct /#Projects: {lazy_on_proj}"
        assert len(glb_on_proj) == 0, f"GLB should NOT load on direct /#Projects: {glb_on_proj}"
        assert len(lazy_after_home) == 1, f"HeroScene chunk did not load on scroll to #Home: {lazy_after_home}"
        assert len(glb_after_home) == 1, f"GLB did not load on scroll to #Home: {glb_after_home}"
        assert len(lazy_after_repeat) == 1, f"HeroScene chunk reloaded unexpectedly: {lazy_after_repeat}"
        ctx_proj.close()

        # -----------------------------------------------------------------
        # 3. HERO SCENE CHUNK FAILURE FALLBACK
        # -----------------------------------------------------------------
        print("\n=== 3. HeroScene Failure Graceful Fallback ===", flush=True)
        ctx_fail = browser.new_context(viewport={"width": 1440, "height": 1000})
        page_fail = ctx_fail.new_page()
        page_fail.set_default_timeout(15000)
        page_fail.route("**/assets/HeroScene-*.js", lambda route: route.abort())
        page_fail.goto(f"http://127.0.0.1:{PORT}/", wait_until="load")
        page_fail.wait_for_timeout(800)

        hero_text_ok = page_fail.locator("#Home h1").is_visible()
        fallback_el = page_fail.locator("#Home [aria-label='3D astronaut scene unavailable']").count() == 1
        projects_ok = page_fail.locator("#Projects #project-trigger-1").count() == 1
        report["failure_fallback"] = {
            "hero_text_visible": hero_text_ok,
            "error_boundary_fallback_rendered": fallback_el,
            "projects_section_intact": projects_ok,
        }
        print(f" Failure fallback summary: {report['failure_fallback']}", flush=True)
        assert hero_text_ok and fallback_el and projects_ok, f"Fallback failed: {report['failure_fallback']}"
        ctx_fail.close()

        # -----------------------------------------------------------------
        # 4. MOBILE LOAD & RESIZE (390x844)
        # -----------------------------------------------------------------
        print("\n=== 4. Mobile Load & Resize (390x844) ===", flush=True)
        ctx_mob = browser.new_context(viewport={"width": 390, "height": 844})
        page_mob = ctx_mob.new_page()
        page_mob.set_default_timeout(15000)
        page_mob.on("pageerror", lambda e: report["errors"].append(f"mobile: {e}"))
        page_mob.goto(f"http://127.0.0.1:{PORT}/", wait_until="load")
        page_mob.wait_for_selector("#Home canvas")
        page_mob.wait_for_timeout(1600)
        mob_shot = os.path.join(SCREENSHOTS_DIR, "task09-mobile-root-390x844.png")
        page_mob.screenshot(path=mob_shot)
        print(f" Saved: {mob_shot}", flush=True)
        page_mob.set_viewport_size({"width": 1440, "height": 1000})
        page_mob.wait_for_timeout(250)
        page_mob.set_viewport_size({"width": 390, "height": 844})
        page_mob.wait_for_timeout(250)
        report["cached_and_mobile"]["mobile_canvas_ok"] = page_mob.locator("#Home canvas").count() == 1
        ctx_mob.close()

        assert len(report["errors"]) == 0, f"Unexpected page errors: {report['errors']}"
        out_path = os.path.join(RECEIPTS_DIR, "task09-delivery-summary.json")
        with open(out_path, "w", encoding="utf-8") as f:
            json.dump(report, f, indent=2)
        print(f"\n>>> ALL TASK 09 DELIVERY CHECKS PASSED! Summary: {out_path} <<<", flush=True)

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
