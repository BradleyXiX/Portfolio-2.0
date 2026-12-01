import argparse
import functools
import gzip
import http.server
import json
import re
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

REPO_DIR = Path(__file__).resolve().parent.parent
DIST_DIR = REPO_DIR / "dist"
CONSTANTS_FILE = REPO_DIR / "src" / "constants" / "index.js"
OFL_LICENSE_FILE = REPO_DIR / "src" / "assets" / "fonts" / "OFL.txt"
NOTICES_FILE = REPO_DIR / "THIRD_PARTY_NOTICES.md"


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


def load_canonical_data():
    """Extract canonical myProjects, CONTACT_EMAIL, and mySocials from src/constants/index.js."""
    src = CONSTANTS_FILE.read_text(encoding="utf-8")
    # Parse titles & hrefs deterministically from the canonical module
    projects = []
    for block in re.split(r"\n\s*\{\s*\n\s*id:\s*\d+,", src)[1:]:
        title_m = re.search(r'title:\s*"([^"]+)"', block)
        href_m = re.search(r'href:\s*"([^"]+)"', block)
        cat_m = re.search(r'category:\s*"([^"]+)"', block)
        if title_m and href_m:
            projects.append({
                "title": title_m.group(1),
                "href": href_m.group(1),
                "category": cat_m.group(1) if cat_m else "",
            })
    email_m = re.search(r'export const CONTACT_EMAIL\s*=\s*"([^"]+)"', src)
    email = email_m.group(1) if email_m else ""
    return {"projects": projects, "email": email}


def gzip_size(path: Path) -> int:
    return len(gzip.compress(path.read_bytes(), compresslevel=9))


def check_static_contracts_and_headers():
    failures = []
    index_html = DIST_DIR / "index.html"
    headers_file = DIST_DIR / "_headers"
    css_files = list((DIST_DIR / "assets").glob("index-*.css"))
    js_files = list((DIST_DIR / "assets").glob("index-*.js"))
    woff2_files = list((DIST_DIR / "assets").glob("funnel-display-latin-*.woff2"))
    desktop_poster = DIST_DIR / "assets" / "optimized" / "hero-astronaut-still.webp"
    mobile_poster = DIST_DIR / "assets" / "optimized" / "hero-astronaut-still-mobile.webp"
    desktop_backdrop = DIST_DIR / "assets" / "optimized" / "hero-backdrop-desktop.webp"
    mobile_backdrop = DIST_DIR / "assets" / "optimized" / "hero-backdrop-mobile.webp"

    html_text = index_html.read_text(encoding="utf-8") if index_html.exists() else ""

    # 1. Verify bundled OFL license text exists and is linked from THIRD_PARTY_NOTICES.md
    ofl_ok = OFL_LICENSE_FILE.exists() and "SIL OPEN FONT LICENSE Version 1.1" in OFL_LICENSE_FILE.read_text(encoding="utf-8")
    notices_text = NOTICES_FILE.read_text(encoding="utf-8") if NOTICES_FILE.exists() else ""
    ofl_linked = "src/assets/fonts/OFL.txt" in notices_text
    if not ofl_ok:
        failures.append("Missing official upstream SIL OFL 1.1 license text at src/assets/fonts/OFL.txt")
    if not ofl_linked:
        failures.append("THIRD_PARTY_NOTICES.md does not link bundled src/assets/fonts/OFL.txt")

    # 2. Verify reduced motion respected in inline shell styling
    inline_rm_ok = "prefers-reduced-motion: reduce" in html_text
    if not inline_rm_ok:
        failures.append("dist/index.html inline shell styles do not respect prefers-reduced-motion: reduce")

    # 3. Verify Netlify _headers scoping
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

    # 4. Separate core-asset gzip estimates from full initial complete usable presentation
    core_allocations = {
        "htmlGzipBytes": gzip_size(index_html) if index_html.exists() else 0,
        "cssGzipBytes": gzip_size(css_files[0]) if css_files else 0,
        "entryJsGzipBytes": gzip_size(js_files[0]) if js_files else 0,
        "fontWoff2Bytes": woff2_files[0].stat().st_size if woff2_files else 0,
        "desktopPosterBytes": desktop_poster.stat().st_size if desktop_poster.exists() else 0,
        "mobilePosterBytes": mobile_poster.stat().st_size if mobile_poster.exists() else 0,
        "desktopBackdropBytes": desktop_backdrop.stat().st_size if desktop_backdrop.exists() else None,
        "mobileBackdropBytes": mobile_backdrop.stat().st_size if mobile_backdrop.exists() else None,
    }
    # If composited backdrop isn't present yet, account for the 5 legacy raw backdrop layers honestly!
    if core_allocations["desktopBackdropBytes"] is None:
        legacy_bg_paths = [
            DIST_DIR / "assets" / "sky.jpg",
            DIST_DIR / "assets" / "optimized" / "mountain-3.webp",
            DIST_DIR / "assets" / "optimized" / "planets.webp",
            DIST_DIR / "assets" / "optimized" / "mountain-2.webp",
            DIST_DIR / "assets" / "optimized" / "mountain-1.webp",
        ]
        legacy_bg_bytes = sum(p.stat().st_size for p in legacy_bg_paths if p.exists())
        core_allocations["legacy5LayerBackdropBytes"] = legacy_bg_bytes
        desktop_bg_bytes = legacy_bg_bytes
        mobile_bg_bytes = legacy_bg_bytes
    else:
        desktop_bg_bytes = core_allocations["desktopBackdropBytes"]
        mobile_bg_bytes = core_allocations["mobileBackdropBytes"]

    core_desktop_no_bg = (
        core_allocations["htmlGzipBytes"]
        + core_allocations["cssGzipBytes"]
        + core_allocations["entryJsGzipBytes"]
        + core_allocations["fontWoff2Bytes"]
        + core_allocations["desktopPosterBytes"]
    )
    complete_desktop = core_desktop_no_bg + desktop_bg_bytes
    complete_mobile = (
        core_allocations["htmlGzipBytes"]
        + core_allocations["cssGzipBytes"]
        + core_allocations["entryJsGzipBytes"]
        + core_allocations["fontWoff2Bytes"]
        + core_allocations["mobilePosterBytes"]
        + mobile_bg_bytes
    )

    core_allocations["coreEstimateDesktopKiB"] = round(core_desktop_no_bg / 1024, 2)
    core_allocations["completeInitialDesktopKiB"] = round(complete_desktop / 1024, 2)
    core_allocations["completeInitialMobileKiB"] = round(complete_mobile / 1024, 2)
    core_allocations["meets400KiBDesktopTarget"] = core_allocations["completeInitialDesktopKiB"] <= 400.0
    core_allocations["meets400KiBMobileTarget"] = core_allocations["completeInitialMobileKiB"] <= 400.0

    if not woff2_files:
        failures.append("Missing self-hosted funnel-display-latin-*.woff2 in dist/assets/")

    return {
        "allocations": core_allocations,
        "oflBundledAndLinked": ofl_ok and ofl_linked,
        "inlineReducedMotion": inline_rm_ok,
        "headersValid": all("dist/_headers" not in f for f in failures),
        "failures": failures,
    }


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


def attach_inventory(page, cdp=None):
    inv = {"requested": {}, "completed": [], "failed": []}

    def on_req(req):
        inv["requested"][req] = {
            "url": req.url,
            "resourceType": req.resource_type,
            "startedAt": time.perf_counter(),
        }

    def on_resp(resp):
        req = resp.request
        cl = resp.headers.get("content-length")
        size = int(cl) if cl and cl.isdigit() else None
        inv["completed"].append({
            "url": resp.url,
            "status": resp.status,
            "resourceType": req.resource_type,
            "rawBytes": size,
        })
        inv["requested"].pop(req, None)

    def on_fail(req):
        inv["failed"].append({
            "url": req.url,
            "resourceType": req.resource_type,
            "failure": req.failure,
        })
        inv["requested"].pop(req, None)

    page.on("request", on_req)
    page.on("response", on_resp)
    page.on("requestfailed", on_fail)
    if cdp is not None:
        cdp.send("Network.enable")
        cdp.send("Network.setCacheDisabled", {"cacheDisabled": True})
    return inv


def summarize_inventory(inv):
    completed_bytes = sum(r["rawBytes"] or 0 for r in inv["completed"])
    pending_list = [
        {"url": v["url"], "resourceType": v["resourceType"]}
        for v in inv["requested"].values()
    ]
    return {
        "completedCount": len(inv["completed"]),
        "completedRawBytes": completed_bytes,
        "completedRawKiB": round(completed_bytes / 1024, 2),
        "pendingCount": len(pending_list),
        "pendingUrls": [p["url"].split("/")[-1] or "/" for p in pending_list],
        "failedCount": len(inv["failed"]),
        "completedAssets": [
            {
                "name": r["url"].split("/")[-1] or "/",
                "type": r["resourceType"],
                "rawBytes": r["rawBytes"],
            }
            for r in inv["completed"]
        ],
    }


def compare_project_links(found_links, canonical_projects):
    mismatches = []
    by_title = {item["title"]: item["href"] for item in found_links}
    for proj in canonical_projects:
        actual = by_title.get(proj["title"])
        if actual != proj["href"]:
            mismatches.append({
                "title": proj["title"],
                "expected": proj["href"],
                "actual": actual,
            })
    return mismatches


def run_checks(out_dir: Path, links_only: bool = False):
    if not DIST_DIR.is_dir():
        raise RuntimeError(f"dist directory not found at {DIST_DIR}")

    canonical = load_canonical_data()
    static_res = check_static_contracts_and_headers()
    results = {
        "canonicalProjectCount": len(canonical["projects"]),
        "staticContracts": static_res,
        "checks": {},
        "failures": list(static_res["failures"]),
    }

    server, base_url = start_server(DIST_DIR)
    results["baseUrl"] = base_url

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True, args=["--use-gl=angle", "--use-angle=d3d11"])
            results["browserVersion"] = browser.version

            # 1. No-JS check (/ and /#Projects) + canonical project URL identity match
            ctx = browser.new_context(viewport={"width": 1440, "height": 1000}, java_script_enabled=False)
            page = ctx.new_page()
            page.goto(base_url + "/", wait_until="domcontentloaded", timeout=10000)
            st_nojs = page.evaluate("""() => ({
                hasStaticShell: Boolean(document.querySelector('[data-static-shell="true"]')),
                h1Text: document.querySelector('h1')?.textContent?.trim() || null,
                mailtoHref: document.querySelector('a[href^="mailto:"]')?.getAttribute('href') || null,
                projects: Array.from(document.querySelectorAll('#Projects a')).map(a => ({
                    title: a.textContent.trim(),
                    href: a.getAttribute('href'),
                    rel: a.getAttribute('rel'),
                    target: a.getAttribute('target'),
                })),
                dupIds: ['Home', 'About', 'Projects', 'Contact'].filter(id => document.querySelectorAll('#' + id).length !== 1),
            })""")
            mismatches_nojs = compare_project_links(st_nojs["projects"], canonical["projects"])
            page.screenshot(path=str(out_dir / "02A-no-js-desktop.png"))
            page.goto(base_url + "/#Projects", wait_until="domcontentloaded", timeout=10000)
            proj_top_nojs = page.evaluate("Math.round(document.getElementById('Projects').getBoundingClientRect().top)")
            ctx.close()
            results["checks"]["no_js"] = {
                **st_nojs,
                "urlMismatches": mismatches_nojs,
                "projectsTopOnHash": proj_top_nojs,
            }
            if mismatches_nojs:
                results["failures"].append(f"no_js project URL drift vs src/constants/index.js: {mismatches_nojs}")
            if not st_nojs["hasStaticShell"] or st_nojs["h1Text"] != "Hi, I'm Bradley" or st_nojs["mailtoHref"] != f"mailto:{canonical['email']}" or st_nojs["dupIds"]:
                results["failures"].append(f"no_js structure invalid: {st_nojs}")

            # 2. Blocked entry JS check (JS enabled, index-*.js aborted) + URL identity check
            ctx = browser.new_context(viewport={"width": 1440, "height": 1000})
            page = ctx.new_page()
            page.route("**/assets/index-*.js", lambda r: r.abort("failed"))
            page.goto(base_url + "/", wait_until="domcontentloaded", timeout=10000)
            page.wait_for_timeout(400)
            st_blocked = page.evaluate("""() => ({
                hasStaticShell: Boolean(document.querySelector('[data-static-shell="true"]')),
                h1Text: document.querySelector('h1')?.textContent?.trim() || null,
                mailtoHref: document.querySelector('a[href^="mailto:"]')?.getAttribute('href') || null,
                projects: Array.from(document.querySelectorAll('#Projects a')).map(a => ({
                    title: a.textContent.trim(),
                    href: a.getAttribute('href'),
                })),
            })""")
            mismatches_blocked = compare_project_links(st_blocked["projects"], canonical["projects"])
            page.screenshot(path=str(out_dir / "02A-blocked-entry-js.png"))
            page.unroute_all(behavior="ignoreErrors")
            ctx.close()
            results["checks"]["blocked_entry_js"] = {
                **st_blocked,
                "urlMismatches": mismatches_blocked,
            }
            if mismatches_blocked:
                results["failures"].append(f"blocked_entry_js project URL drift: {mismatches_blocked}")

            if links_only:
                browser.close()
                return results

            # 3. Normal desktop: shell -> React replacement, focus usability, CSS loaded, full inventory
            ctx = browser.new_context(viewport={"width": 1440, "height": 1000})
            page = ctx.new_page()
            cdp = ctx.new_cdp_session(page)
            inv = attach_inventory(page, cdp)
            pageerrors = []
            page.on("pageerror", lambda e: pageerrors.append(str(e)))

            t0 = time.perf_counter()
            page.goto(base_url + "/", wait_until="domcontentloaded", timeout=15000)
            wait_until(lambda: page.evaluate("!document.querySelector('[data-static-shell]')"), page=page, timeout_s=8.0)
            app_usable_ms = round((time.perf_counter() - t0) * 1000, 1)

            # Verify focus usability and single authoritative tree with CSS loaded
            st_handoff = page.evaluate("""() => {
                const navLink = document.querySelector('nav a[href="#Projects"]');
                if (navLink) navLink.focus();
                const focusedHref = document.activeElement?.getAttribute?.('href') || null;
                const cssLoaded = document.styleSheets.length > 0;
                const h1s = document.querySelectorAll('#Home h1');
                const pLast = Array.from(document.querySelectorAll('#Home p')).find(p => p.textContent.includes('Web Solutions'));
                return {
                    hasStaticShell: Boolean(document.querySelector('[data-static-shell]')),
                    cssLoaded,
                    focusedHref,
                    h1Count: h1s.length,
                    h1Opacity: h1s[0] ? parseFloat(getComputedStyle(h1s[0]).opacity) : 0,
                    webSolutionsOpacity: pLast ? parseFloat(getComputedStyle(pLast).opacity) : 0,
                    dupIds: ['Home', 'About', 'Projects', 'Contact'].filter(id => document.querySelectorAll('#' + id).length !== 1),
                };
            }""")

            # Wait for visual art (backdrop + poster or ready 3D)
            art_ok = wait_until(lambda: page.evaluate("""() => {
                const bg = document.querySelector('#Home section img');
                const bgReady = bg ? (bg.complete && bg.naturalWidth > 0) : false;
                const poster = document.querySelector('[data-hero-fallback] img');
                const sceneReady = document.getElementById('Home')?.getAttribute('data-hero-scene-state') === 'ready';
                const artReady = sceneReady || Boolean(poster && poster.complete && poster.naturalWidth > 0);
                return bgReady && artReady;
            }"""), page=page, timeout_s=8.0)
            visual_art_ms = round((time.perf_counter() - t0) * 1000, 1)

            page.wait_for_timeout(500)
            page.screenshot(path=str(out_dir / "02A-normal-desktop.png"))
            norm_inv = summarize_inventory(inv)
            google_fonts = [r["url"] for r in inv["completed"] if "fonts.googleapis.com" in r["url"] or "fonts.gstatic.com" in r["url"]]
            self_fonts = [r["url"] for r in inv["completed"] if "funnel-display-latin" in r["url"] and r["url"].endswith(".woff2")]
            coding_pov_on_root = any("coding-pov" in r["url"] for r in inv["completed"]) or any("coding-pov" in u for u in norm_inv["pendingUrls"])

            # Scroll to #About and verify coding-pov loads on viewport eligibility
            page.evaluate("document.getElementById('About').scrollIntoView({ behavior: 'instant' })")
            coding_pov_after_scroll = wait_until(lambda: any("coding-pov" in r["url"] for r in inv["completed"]), page=page, timeout_s=5.0)
            ctx.close()

            results["checks"]["normal_desktop"] = {
                "appUsableMs": app_usable_ms,
                "visualArtReadyMs": visual_art_ms,
                "artReady": bool(art_ok),
                "handoff": st_handoff,
                "googleFontRequests": google_fonts,
                "selfHostedFontRequests": len(self_fonts),
                "codingPovOnRoot": coding_pov_on_root,
                "codingPovAfterScroll": bool(coding_pov_after_scroll),
                "inventoryBeforeScroll": norm_inv,
                "pageerrors": pageerrors,
            }
            if google_fonts or len(self_fonts) != 1:
                results["failures"].append(f"Font contract failed: google={google_fonts}, self={len(self_fonts)}")
            if st_handoff["hasStaticShell"] or not st_handoff["cssLoaded"] or st_handoff["focusedHref"] != "#Projects" or st_handoff["h1Count"] != 1 or st_handoff["h1Opacity"] < 0.99 or st_handoff["webSolutionsOpacity"] < 0.99 or st_handoff["dupIds"]:
                results["failures"].append(f"Shell-to-React handoff failed: {st_handoff}")
            if coding_pov_on_root or not coding_pov_after_scroll:
                results["failures"].append(f"coding-pov gating failed: onRoot={coding_pov_on_root}, afterScroll={coding_pov_after_scroll}")

            # 4. Constrained cold root visit (1.6 Mbps / 750 kbps / 150 ms RTT) with full pending inventory
            ctx = browser.new_context(viewport={"width": 1440, "height": 1000})
            page = ctx.new_page()
            cdp = ctx.new_cdp_session(page)
            inv_c = attach_inventory(page, cdp)
            cdp.send("Network.emulateNetworkConditions", {
                "offline": False,
                "latency": 150,
                "downloadThroughput": int(1.6 * 1024 * 1024 / 8),
                "uploadThroughput": int(750 * 1024 / 8),
            })

            t0 = time.perf_counter()
            page.goto(base_url + "/", wait_until="commit", timeout=15000)

            # Phase A: Static shell DOM readiness
            shell_ok = wait_until(lambda: page.evaluate("""() => {
                const h1 = document.querySelector('#Home h1');
                const contact = document.querySelector('#Contact a[href^="mailto:"]');
                return Boolean(h1 && contact);
            }"""), page=page, timeout_s=10.0)
            shell_ready_ms = round((time.perf_counter() - t0) * 1000, 1)
            inv_at_shell = summarize_inventory(inv_c)
            page.screenshot(path=str(out_dir / "02A-constrained-shell.png"))

            # Phase B: React app commit + CSS loaded + usable UI
            app_ok = wait_until(lambda: page.evaluate("""() => {
                return !document.querySelector('[data-static-shell]') && document.styleSheets.length > 0 && Boolean(document.querySelector('#Home h1'));
            }"""), page=page, timeout_s=15.0)
            app_commit_ms = round((time.perf_counter() - t0) * 1000, 1)
            inv_at_app = summarize_inventory(inv_c)
            page.screenshot(path=str(out_dir / "02A-constrained-app-commit.png"))

            # Phase C: Visual art ready (backdrop + poster or 3D)
            art_c_ok = wait_until(lambda: page.evaluate("""() => {
                const bg = document.querySelector('#Home section img');
                const bgReady = bg ? (bg.complete && bg.naturalWidth > 0) : false;
                const poster = document.querySelector('[data-hero-fallback] img');
                const sceneReady = document.getElementById('Home')?.getAttribute('data-hero-scene-state') === 'ready';
                return bgReady && (sceneReady || Boolean(poster && poster.complete && poster.naturalWidth > 0));
            }"""), page=page, timeout_s=15.0)
            art_c_ms = round((time.perf_counter() - t0) * 1000, 1)
            inv_at_art = summarize_inventory(inv_c)
            page.screenshot(path=str(out_dir / "02A-constrained-visual-art.png"))
            ctx.close()

            results["checks"]["constrained_cold_root"] = {
                "networkProfile": "1.6Mbps down / 750kbps up / 150ms RTT (empty cache, raw local HTTP)",
                "shellDomReady": bool(shell_ok),
                "shellDomReadyMs": shell_ready_ms,
                "appCommitReady": bool(app_ok),
                "appCommitMs": app_commit_ms,
                "visualArtReady": bool(art_c_ok),
                "visualArtReadyMs": art_c_ms,
                "inventoryAtShell": inv_at_shell,
                "inventoryAtAppCommit": inv_at_app,
                "inventoryAtVisualArt": inv_at_art,
            }
            if not shell_ok or shell_ready_ms > 2500:
                results["failures"].append(f"Constrained shell readiness failed: {shell_ready_ms}ms")
            if not app_ok or not art_c_ok:
                results["failures"].append(f"Constrained app/art readiness failed: app={app_ok}, art={art_c_ok}")

            # 5. Mobile desktop/phone responsive visual check (390x844)
            ctx = browser.new_context(viewport={"width": 390, "height": 844})
            page = ctx.new_page()
            cdp = ctx.new_cdp_session(page)
            inv_m = attach_inventory(page, cdp)
            page.goto(base_url + "/", wait_until="domcontentloaded", timeout=15000)
            wait_until(lambda: page.evaluate("document.getElementById('Home')?.getAttribute('data-hero-scene-state') === 'ready'"), page=page, timeout_s=15.0)
            page.wait_for_timeout(400)
            page.screenshot(path=str(out_dir / "02A-mobile-settled.png"))
            mob_inv = summarize_inventory(inv_m)
            ctx.close()
            results["checks"]["mobile_visual"] = {"inventory": mob_inv}

            # 6. Direct #About and #Projects with pending resources recorded
            for frag in ("#About", "#Projects"):
                ctx = browser.new_context(viewport={"width": 1440, "height": 1000})
                page = ctx.new_page()
                cdp = ctx.new_cdp_session(page)
                inv_h = attach_inventory(page, cdp)
                page.goto(base_url + "/" + frag, wait_until="domcontentloaded", timeout=15000)
                page.wait_for_timeout(1200)
                sum_h = summarize_inventory(inv_h)
                all_urls = [r["url"] for r in inv_h["completed"]] + [v["url"] for v in inv_h["requested"].values()]
                hero_bg = [u.split("/")[-1] for u in all_urls if any(k in u for k in ("sky.jpg", "mountain-", "planets.", "hero-backdrop", "hero-astronaut-still"))]
                hero_3d = [u.split("/")[-1] for u in all_urls if "HeroScene-" in u or u.endswith(".glb")]
                target_top = page.evaluate(f"Math.round(document.getElementById('{frag[1:]}').getBoundingClientRect().top)")

                # Scroll back to #Home and verify backdrop loads cleanly
                page.evaluate("window.scrollTo({ top: 0, behavior: 'instant' })")
                returned_ok = wait_until(lambda: any(("hero-backdrop" in r["url"] or "sky.jpg" in r["url"]) for r in inv_h["completed"]), page=page, timeout_s=8.0)
                ctx.close()
                results["checks"][f"direct_{frag[1:].lower()}"] = {
                    "targetTopPx": target_top,
                    "heroBgFetchedOffscreen": hero_bg,
                    "hero3dFetchedOffscreen": hero_3d,
                    "backdropLoadedOnReturnHome": bool(returned_ok),
                    "inventory": sum_h,
                }
                if hero_bg or hero_3d:
                    results["failures"].append(f"direct_{frag}: leaked offscreen hero assets bg={hero_bg} 3d={hero_3d}")
                if not returned_ok:
                    results["failures"].append(f"direct_{frag}: hero backdrop did not load on return to #Home")

            # 7. Save-Data deferral + explicit user-initiated 3D load
            ctx = browser.new_context(viewport={"width": 1440, "height": 1000})
            page = ctx.new_page()
            inv_sd = attach_inventory(page)
            page.add_init_script("""(() => {
                Object.defineProperty(navigator, 'connection', {
                    configurable: true,
                    get: () => ({ saveData: true, effectiveType: '4g' }),
                });
            })();""")
            page.goto(base_url + "/", wait_until="domcontentloaded", timeout=15000)
            page.wait_for_timeout(1000)
            st_sd = page.evaluate("""() => ({
                sceneState: document.getElementById('Home')?.getAttribute('data-hero-scene-state'),
                hasLoadBtn: Boolean(document.querySelector('[data-hero-load-3d="true"]')),
                fallbackAttr: document.querySelector('[data-hero-fallback]')?.getAttribute('data-hero-fallback'),
            })""")
            all_sd = [r["url"] for r in inv_sd["completed"]] + [v["url"] for v in inv_sd["requested"].values()]
            fetched_3d_auto = any("HeroScene-" in u or u.endswith(".glb") for u in all_sd)
            page.locator('[data-hero-load-3d="true"]').click()
            sd_ready = wait_until(lambda: page.evaluate("document.getElementById('Home')?.getAttribute('data-hero-scene-state') === 'ready'"), page=page, timeout_s=15.0)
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
    parser.add_argument("--links-only", action="store_true", help="Only run static contracts + no-JS/blocked-entry URL drift checks")
    args = parser.parse_args()

    out_dir = Path(args.out_dir) if args.out_dir else Path(tempfile.mkdtemp(prefix="first-paint-02a-"))
    out_dir.mkdir(parents=True, exist_ok=True)

    res = run_checks(out_dir, links_only=args.links_only)
    out_json = out_dir / ("02A-failing-before-raw.json" if args.links_only else "02A-first-paint-raw.json")
    out_json.write_text(json.dumps(res, indent=2), encoding="utf-8")
    print(f"WROTE {out_json}")
    print("ALLOCATIONS:", json.dumps(res["staticContracts"]["allocations"], indent=2))
    if res["failures"]:
        print("FAILURES:")
        for f in res["failures"]:
            print(" -", f)
        sys.exit(1)
    print("ALL 02A FIRST-PAINT, LINK-IDENTITY, AND ACCOUNTING CHECKS PASSED")
    sys.exit(0)


if __name__ == "__main__":
    main()
