import argparse
import functools
import gzip
import http.server
import json
import sys
import tempfile
import threading
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

REPO_DIR = Path(__file__).resolve().parent.parent
DIST_DIR = REPO_DIR / "dist"


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    extensions_map = {
        **http.server.SimpleHTTPRequestHandler.extensions_map,
        ".js": "application/javascript",
        ".mjs": "application/javascript",
        ".css": "text/css",
        ".svg": "image/svg+xml",
        ".webp": "image/webp",
        ".woff2": "font/woff2",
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


def gzip_size(path: Path) -> int:
    return len(gzip.compress(path.read_bytes(), compresslevel=9))


def check_budget_and_headers():
    failures = []
    index_html = DIST_DIR / "index.html"
    headers_file = DIST_DIR / "_headers"
    css_files = list((DIST_DIR / "assets").glob("index-*.css"))
    js_files = list((DIST_DIR / "assets").glob("index-*.js"))
    woff2_files = list((DIST_DIR / "assets").glob("funnel-display-latin-*.woff2"))
    desktop_poster = DIST_DIR / "assets" / "optimized" / "hero-astronaut-still.webp"
    mobile_poster = DIST_DIR / "assets" / "optimized" / "hero-astronaut-still-mobile.webp"

    if not headers_file.exists():
        failures.append("Missing dist/_headers")
        headers_text = ""
    else:
        headers_text = headers_file.read_text(encoding="utf-8")
        if "/assets/*\n" in headers_text or "/assets/*\r\n" in headers_text:
            failures.append("dist/_headers must not impose immutable caching on all /assets/*")
        for req_rule in ("/assets/*.js", "/assets/*.css", "/assets/*.woff2", "max-age=0, must-revalidate"):
            if req_rule not in headers_text:
                failures.append(f"dist/_headers missing expected rule: {req_rule}")

    allocations = {
        "htmlGzipBytes": gzip_size(index_html),
        "cssGzipBytes": gzip_size(css_files[0]) if css_files else 0,
        "entryJsGzipBytes": gzip_size(js_files[0]) if js_files else 0,
        "fontWoff2Bytes": woff2_files[0].stat().st_size if woff2_files else 0,
        "desktopPosterBytes": desktop_poster.stat().st_size if desktop_poster.exists() else 0,
        "mobilePosterBytes": mobile_poster.stat().st_size if mobile_poster.exists() else 0,
    }
    desktop_total = (
        allocations["htmlGzipBytes"]
        + allocations["cssGzipBytes"]
        + allocations["entryJsGzipBytes"]
        + allocations["fontWoff2Bytes"]
        + allocations["desktopPosterBytes"]
    )
    mobile_total = (
        allocations["htmlGzipBytes"]
        + allocations["cssGzipBytes"]
        + allocations["entryJsGzipBytes"]
        + allocations["fontWoff2Bytes"]
        + allocations["mobilePosterBytes"]
    )
    allocations["desktopCriticalTotalKiB"] = round(desktop_total / 1024, 2)
    allocations["mobileCriticalTotalKiB"] = round(mobile_total / 1024, 2)

    if allocations["desktopCriticalTotalKiB"] > 400:
        failures.append(f"Desktop critical budget exceeded 400 KiB: {allocations['desktopCriticalTotalKiB']} KiB")
    if not woff2_files:
        failures.append("Missing self-hosted funnel-display-latin-*.woff2 in dist/assets/")

    return {"allocations": allocations, "headersValid": len(failures) == 0, "failures": failures}


def wait_until(predicate, page=None, timeout_s=12.0, step_s=0.05):
    deadline = time.perf_counter() + timeout_s
    last = None
    while time.perf_counter() < deadline:
        last = predicate()
        if last:
            return last
        if page is not None:
            page.wait_for_timeout(int(step_s * 1000))
        else:
            time.sleep(step_s)
    return last


def run_checks(out_dir: Path):
    if not DIST_DIR.is_dir():
        raise RuntimeError(f"dist directory not found at {DIST_DIR}")

    budget_res = check_budget_and_headers()
    server, base_url = start_server(DIST_DIR)
    results = {"baseUrl": base_url, "budget": budget_res, "checks": {}, "failures": list(budget_res["failures"])}

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True, args=["--use-gl=angle", "--use-angle=d3d11"])
            results["browserVersion"] = browser.version

            # 1. No-JS check (/ and /#Projects)
            ctx = browser.new_context(viewport={"width": 1440, "height": 1000}, java_script_enabled=False)
            page = ctx.new_page()
            page.goto(base_url + "/", wait_until="domcontentloaded", timeout=10000)
            st_nojs = page.evaluate("""() => ({
                hasStaticShell: Boolean(document.querySelector('[data-static-shell="true"]')),
                h1Text: document.querySelector('h1')?.textContent?.trim() || null,
                mailtoHref: document.querySelector('a[href^="mailto:"]')?.getAttribute('href') || null,
                projectLinks: document.querySelectorAll('#Projects a').length,
                dupIds: ['Home', 'About', 'Projects', 'Contact'].filter(id => document.querySelectorAll('#' + id).length !== 1),
            })""")
            page.screenshot(path=str(out_dir / "02-no-js-desktop.png"))
            page.goto(base_url + "/#Projects", wait_until="domcontentloaded", timeout=10000)
            proj_top_nojs = page.evaluate("Math.round(document.getElementById('Projects').getBoundingClientRect().top)")
            ctx.close()
            results["checks"]["no_js"] = {**st_nojs, "projectsTopOnHash": proj_top_nojs}
            if not st_nojs["hasStaticShell"] or st_nojs["h1Text"] != "Hi, I'm Bradley" or not st_nojs["mailtoHref"] or st_nojs["projectLinks"] < 5 or st_nojs["dupIds"]:
                results["failures"].append(f"no_js failed: {st_nojs}")

            # 2. Blocked entry JS check (JS enabled, index-*.js aborted)
            ctx = browser.new_context(viewport={"width": 1440, "height": 1000})
            page = ctx.new_page()
            page.route("**/assets/index-*.js", lambda r: r.abort("failed"))
            page.goto(base_url + "/", wait_until="domcontentloaded", timeout=10000)
            time.sleep(0.5)
            st_blocked = page.evaluate("""() => ({
                hasStaticShell: Boolean(document.querySelector('[data-static-shell="true"]')),
                h1Text: document.querySelector('h1')?.textContent?.trim() || null,
                mailtoHref: document.querySelector('a[href^="mailto:"]')?.getAttribute('href') || null,
                projectLinks: document.querySelectorAll('#Projects a').length,
            })""")
            page.screenshot(path=str(out_dir / "02-blocked-entry-js.png"))
            page.unroute_all(behavior="ignoreErrors")
            ctx.close()
            results["checks"]["blocked_entry_js"] = st_blocked
            if not st_blocked["hasStaticShell"] or st_blocked["h1Text"] != "Hi, I'm Bradley" or not st_blocked["mailtoHref"]:
                results["failures"].append(f"blocked_entry_js failed: {st_blocked}")

            # 3. Normal desktop: self-hosted font, instant HeroText, single h1, no coding-pov on root
            ctx = browser.new_context(viewport={"width": 1440, "height": 1000})
            page = ctx.new_page()
            cdp = ctx.new_cdp_session(page)
            cdp.send("Network.enable")
            cdp.send("Network.setCacheDisabled", {"cacheDisabled": True})
            req_urls = []
            pageerrors = []
            page.on("request", lambda r: req_urls.append(r.url))
            page.on("pageerror", lambda e: pageerrors.append(str(e)))

            t0 = time.perf_counter()
            page.goto(base_url + "/", wait_until="domcontentloaded", timeout=15000)
            # Wait for React to replace static shell
            wait_until(lambda: page.evaluate("!document.querySelector('[data-static-shell]')"), timeout_s=5.0)
            react_ready_ms = round((time.perf_counter() - t0) * 1000, 1)

            st_norm = page.evaluate("""() => {
                const h1s = document.querySelectorAll('#Home h1');
                const pLast = Array.from(document.querySelectorAll('#Home p')).find(p => p.textContent.includes('Web Solutions'));
                return {
                    hasStaticShell: Boolean(document.querySelector('[data-static-shell]')),
                    h1Count: h1s.length,
                    h1Opacity: h1s[0] ? parseFloat(getComputedStyle(h1s[0]).opacity) : 0,
                    webSolutionsOpacity: pLast ? parseFloat(getComputedStyle(pLast).opacity) : 0,
                    dupIds: ['Home', 'About', 'Projects', 'Contact'].filter(id => document.querySelectorAll('#' + id).length !== 1),
                };
            }""")
            time.sleep(0.8)
            google_font_reqs = [u for u in req_urls if "fonts.googleapis.com" in u or "fonts.gstatic.com" in u]
            self_font_reqs = [u for u in req_urls if "funnel-display-latin" in u and u.endswith(".woff2")]
            coding_pov_on_root = any("coding-pov" in u for u in req_urls)

            # Now scroll to #About and verify coding-pov loads on viewport eligibility
            page.evaluate("document.getElementById('About').scrollIntoView({ behavior: 'instant' })")
            coding_pov_after_scroll = wait_until(lambda: any("coding-pov" in u for u in req_urls), page=page, timeout_s=5.0)
            ctx.close()

            results["checks"]["normal_first_paint"] = {
                "reactReadyMs": react_ready_ms,
                "dom": st_norm,
                "googleFontRequests": google_font_reqs,
                "selfHostedFontRequests": len(self_font_reqs),
                "codingPovOnRoot": coding_pov_on_root,
                "codingPovAfterScroll": bool(coding_pov_after_scroll),
                "pageerrors": pageerrors,
            }
            if google_font_reqs:
                results["failures"].append(f"Unexpected Google Fonts requests: {google_font_reqs}")
            if len(self_font_reqs) != 1:
                results["failures"].append(f"Expected 1 self-hosted WOFF2 request, got {len(self_font_reqs)}")
            if st_norm["h1Count"] != 1 or st_norm["h1Opacity"] < 0.99 or st_norm["webSolutionsOpacity"] < 0.99 or st_norm["dupIds"]:
                results["failures"].append(f"Instant HeroText/DOM contract failed: {st_norm}")
            if coding_pov_on_root:
                results["failures"].append("coding-pov.webp was fetched eagerly on root / entry")
            if not coding_pov_after_scroll:
                results["failures"].append("coding-pov.webp did not load after scrolling to #About")

            # 4. Constrained desktop (1.6 Mbps / 750 kbps / 150 ms RTT): text & contact <= 2.5s
            ctx = browser.new_context(viewport={"width": 1440, "height": 1000})
            page = ctx.new_page()
            cdp = ctx.new_cdp_session(page)
            cdp.send("Network.enable")
            cdp.send("Network.setCacheDisabled", {"cacheDisabled": True})
            cdp.send("Network.emulateNetworkConditions", {
                "offline": False,
                "latency": 150,
                "downloadThroughput": int(1.6 * 1024 * 1024 / 8),
                "uploadThroughput": int(750 * 1024 / 8),
            })

            t0 = time.perf_counter()
            page.goto(base_url + "/", wait_until="commit", timeout=15000)
            text_visible = wait_until(lambda: page.evaluate("""() => {
                const h1 = document.querySelector('#Home h1');
                const contact = document.querySelector('#Contact');
                return Boolean(h1 && parseFloat(getComputedStyle(h1).opacity) >= 0.9 && contact);
            }"""), timeout_s=10.0)
            text_ready_ms = round((time.perf_counter() - t0) * 1000, 1)
            page.screenshot(path=str(out_dir / "02-constrained-early.png"))
            time.sleep(1.5)
            page.screenshot(path=str(out_dir / "02-constrained-mid.png"))
            ctx.close()
            results["checks"]["constrained_first_paint"] = {
                "networkProfile": "1.6Mbps down / 750kbps up / 150ms RTT (empty cache)",
                "textVisible": bool(text_visible),
                "textReadyMs": text_ready_ms,
            }
            if not text_visible or text_ready_ms > 2500:
                results["failures"].append(f"Constrained text readiness exceeded 2500ms: {text_ready_ms}ms")

            # 5. Direct #About and #Projects: ZERO hero background images or 3D fetched offscreen
            for frag in ("#About", "#Projects"):
                ctx = browser.new_context(viewport={"width": 1440, "height": 1000})
                page = ctx.new_page()
                req_urls = []
                page.on("request", lambda r: req_urls.append(r.url))
                page.goto(base_url + "/" + frag, wait_until="domcontentloaded", timeout=15000)
                time.sleep(1.2)
                hero_bg = [u.split("/")[-1] for u in req_urls if any(k in u for k in ("sky.jpg", "mountain-", "planets.", "hero-astronaut-still"))]
                hero_3d = [u.split("/")[-1] for u in req_urls if "HeroScene-" in u or u.endswith(".glb")]

                # Scroll back to #Home and verify backdrop + 3D load cleanly
                page.evaluate("window.scrollTo({ top: 0, behavior: 'instant' })")
                returned_ok = wait_until(lambda: any("sky.jpg" in u for u in req_urls), page=page, timeout_s=8.0)
                ctx.close()
                results["checks"][f"direct_{frag[1:].lower()}"] = {
                    "heroBgFetchedOffscreen": hero_bg,
                    "hero3dFetchedOffscreen": hero_3d,
                    "skyLoadedOnReturnHome": bool(returned_ok),
                }
                if hero_bg or hero_3d:
                    results["failures"].append(f"direct_{frag}: leaked offscreen hero assets bg={hero_bg} 3d={hero_3d}")
                if not returned_ok:
                    results["failures"].append(f"direct_{frag}: hero backdrop did not load when returning to #Home")

            # 6. Save-Data deferral + explicit user-initiated 3D load
            ctx = browser.new_context(viewport={"width": 1440, "height": 1000})
            page = ctx.new_page()
            req_urls = []
            page.on("request", lambda r: req_urls.append(r.url))
            page.add_init_script("""(() => {
                Object.defineProperty(navigator, 'connection', {
                    configurable: true,
                    get: () => ({ saveData: true, effectiveType: '4g' }),
                });
            })();""")
            page.goto(base_url + "/", wait_until="domcontentloaded", timeout=15000)
            time.sleep(1.0)
            st_sd = page.evaluate("""() => ({
                sceneState: document.getElementById('Home')?.getAttribute('data-hero-scene-state'),
                hasLoadBtn: Boolean(document.querySelector('[data-hero-load-3d="true"]')),
                fallbackAttr: document.querySelector('[data-hero-fallback]')?.getAttribute('data-hero-fallback'),
            })""")
            fetched_3d_auto = any("HeroScene-" in u or u.endswith(".glb") for u in req_urls)
            page.screenshot(path=str(out_dir / "02-save-data-deferred.png"))

            # Click explicit Load 3D scene button
            page.locator('[data-hero-load-3d="true"]').click()
            sd_ready = wait_until(lambda: page.evaluate("document.getElementById('Home')?.getAttribute('data-hero-scene-state') === 'ready'"), timeout_s=15.0)
            ctx.close()
            results["checks"]["save_data_policy"] = {
                "initial": st_sd,
                "fetched3dAutomatically": fetched_3d_auto,
                "readyAfterUserClick": bool(sd_ready),
            }
            if st_sd["sceneState"] != "deferred" or not st_sd["hasLoadBtn"] or fetched_3d_auto or not sd_ready:
                results["failures"].append(f"save_data_policy failed: {results['checks']['save_data_policy']}")

            browser.close()
    finally:
        server.shutdown()

    return results


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out-dir", type=str, default="")
    args = parser.parse_args()

    out_dir = Path(args.out_dir) if args.out_dir else Path(tempfile.mkdtemp(prefix="first-paint-"))
    out_dir.mkdir(parents=True, exist_ok=True)

    res = run_checks(out_dir)
    out_json = out_dir / "02-first-paint-raw.json"
    out_json.write_text(json.dumps(res, indent=2), encoding="utf-8")
    print(f"WROTE {out_json}")
    print("BUDGET:", json.dumps(res["budget"]["allocations"], indent=2))
    if res["failures"]:
        print("FAILURES:")
        for f in res["failures"]:
            print(" -", f)
        sys.exit(1)
    print("ALL FIRST-PAINT & INDEPENDENT-CONTENT CHECKS PASSED")
    sys.exit(0)


if __name__ == "__main__":
    main()
