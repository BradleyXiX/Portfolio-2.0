import argparse
import base64
import functools
import gzip
import http.server
import json
import re
import statistics
import sys
import tempfile
import threading
import time
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

REPO_DIR = Path(__file__).resolve().parent.parent
DIST_DIR = REPO_DIR / "dist"
CONSTANTS_FILE = REPO_DIR / "src" / "constants" / "index.js"
OFL_FILE = REPO_DIR / "src" / "assets" / "fonts" / "OFL.txt"
DESKTOP_POSTER = REPO_DIR / "public" / "assets" / "optimized" / "hero-astronaut-still.webp"
MOBILE_POSTER = REPO_DIR / "public" / "assets" / "optimized" / "hero-astronaut-still-mobile.webp"

PERF_OBSERVER_INIT = """(() => {
    window.__perfMetrics = { lcp: null, cls: 0, longTasks: [] };
    try {
        new PerformanceObserver((list) => {
            const entries = list.getEntries();
            if (entries.length) {
                window.__perfMetrics.lcp = Math.round(entries[entries.length - 1].startTime * 10) / 10;
            }
        }).observe({ type: 'largest-contentful-paint', buffered: true });
    } catch {}
    try {
        new PerformanceObserver((list) => {
            for (const e of list.getEntries()) {
                if (!e.hadRecentInput) window.__perfMetrics.cls += e.value;
            }
        }).observe({ type: 'layout-shift', buffered: true });
    } catch {}
    try {
        new PerformanceObserver((list) => {
            for (const e of list.getEntries()) {
                window.__perfMetrics.longTasks.push(Math.round(e.duration * 10) / 10);
            }
        }).observe({ type: 'longtask', buffered: true });
    } catch {}
})();"""

WEBGL_DRAW_COUNTER_INIT = """(() => {
    window.__glStats = { heroDraws: 0, globeDraws: 0 };
    function wrapGL(proto) {
        if (!proto || proto.__wrappedV03) return;
        proto.__wrappedV03 = true;
        for (const fn of ['drawElements', 'drawArrays', 'drawElementsInstanced', 'drawArraysInstanced']) {
            const orig = proto[fn];
            if (typeof orig !== 'function') continue;
            proto[fn] = function(...args) {
                const c = this.canvas;
                if (c && c.closest) {
                    if (c.closest('#Home')) window.__glStats.heroDraws += 1;
                    else if (c.closest('#About')) window.__glStats.globeDraws += 1;
                }
                return orig.apply(this, args);
            };
        }
    }
    if (window.WebGLRenderingContext) wrapGL(window.WebGLRenderingContext.prototype);
    if (window.WebGL2RenderingContext) wrapGL(window.WebGL2RenderingContext.prototype);
})();"""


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
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server, f"http://127.0.0.1:{port}"


def wait_until(predicate, page, timeout_s=15.0, step_ms=50):
    deadline = time.perf_counter() + timeout_s
    last = None
    while time.perf_counter() < deadline:
        last = predicate()
        if last:
            return last
        page.wait_for_timeout(step_ms)
    return last


def load_canonical_projects():
    src = CONSTANTS_FILE.read_text(encoding="utf-8")
    projects = []
    for block in re.split(r"\n\s*\{\s*\n\s*id:\s*\d+,", src)[1:]:
        title_m = re.search(r'title:\s*"([^"]+)"', block)
        href_m = re.search(r'href:\s*"([^"]+)"', block)
        if title_m and href_m:
            projects.append({"title": title_m.group(1), "href": href_m.group(1)})
    return projects


def region_opaque_ratio(im: Image.Image, box: tuple[int, int, int, int]) -> float:
    crop = im.crop(box)
    if crop.mode != "RGBA":
        return 1.0
    ab = crop.getchannel("A").tobytes()
    return sum(1 for a in ab if a > 16) / len(ab) if ab else 0.0


def verify_build_and_posters():
    failures = []
    index_html = DIST_DIR / "index.html"
    headers_file = DIST_DIR / "_headers"
    assets_dir = DIST_DIR / "assets"

    html_text = index_html.read_text(encoding="utf-8")
    headers_text = headers_file.read_text(encoding="utf-8") if headers_file.exists() else ""

    js_entry = list(assets_dir.glob("index-*.js"))
    css_entry = list(assets_dir.glob("index-*.css"))
    woff2 = list(assets_dir.glob("funnel-display-latin-*.woff2"))
    hero_chunk = list(assets_dir.glob("HeroScene-*.js"))

    if not (js_entry and css_entry and woff2 and hero_chunk):
        failures.append("Missing expected hashed dist/assets/ artifacts")

    # Verify canonical project URLs in generated dist/index.html
    canonical = load_canonical_projects()
    for p in canonical:
        if p["href"] not in html_text:
            failures.append(f"dist/index.html missing canonical URL for {p['title']}: {p['href']}")

    # Poster pixel/alpha verification
    im_d = Image.open(DESKTOP_POSTER)
    im_m = Image.open(MOBILE_POSTER)
    dw, dh = im_d.size
    mw, mh = im_m.size
    d_nav = region_opaque_ratio(im_d, (0, 0, int(dw * 0.45), int(dh * 0.07)))
    d_head = region_opaque_ratio(im_d, (int(dw * 0.08), int(dh * 0.14), int(dw * 0.46), int(dh * 0.48)))
    m_nav = region_opaque_ratio(im_m, (0, 0, mw, int(mh * 0.07)))
    m_head = region_opaque_ratio(im_m, (int(mw * 0.05), int(mh * 0.08), int(mw * 0.95), int(mh * 0.16)))
    if im_d.mode != "RGBA" or d_nav > 0.01 or d_head > 0.01:
        failures.append(f"Desktop poster not artwork-only: mode={im_d.mode} nav={d_nav} head={d_head}")
    if im_m.mode != "RGBA" or m_nav > 0.01 or m_head > 0.01:
        failures.append(f"Mobile poster not artwork-only: mode={im_m.mode} nav={m_nav} head={m_head}")

    if not OFL_FILE.exists():
        failures.append("Missing bundled src/assets/fonts/OFL.txt")
    if "/assets/*.js" not in headers_text or "/assets/*\n" in headers_text:
        failures.append("dist/_headers scoping invalid")

    return {
        "hashes": {
            "entryJs": js_entry[0].name if js_entry else None,
            "entryCss": css_entry[0].name if css_entry else None,
            "fontWoff2": woff2[0].name if woff2 else None,
            "heroSceneJs": hero_chunk[0].name if hero_chunk else None,
        },
        "posters": {
            "desktop": {"size": [dw, dh], "mode": im_d.mode, "bytes": DESKTOP_POSTER.stat().st_size, "navOpaque": round(d_nav, 4), "headOpaque": round(d_head, 4)},
            "mobile": {"size": [mw, mh], "mode": im_m.mode, "bytes": MOBILE_POSTER.stat().st_size, "navOpaque": round(m_nav, 4), "headOpaque": round(m_head, 4)},
        },
        "failures": failures,
    }


def measure_visit(context, base_url, throttle=None, cpu_rate=1, disable_cache=True):
    page = context.new_page()
    page.add_init_script(PERF_OBSERVER_INIT)
    cdp = context.new_cdp_session(page)
    cdp.send("Network.enable")
    cdp.send("Network.setCacheDisabled", {"cacheDisabled": disable_cache})
    if throttle:
        cdp.send("Network.emulateNetworkConditions", {
            "offline": False,
            "latency": throttle["latency"],
            "downloadThroughput": throttle["down"],
            "uploadThroughput": throttle["up"],
        })
    if cpu_rate > 1:
        cdp.send("Emulation.setCPUThrottlingRate", {"rate": cpu_rate})

    completed = []
    pending = set()
    pageerrors = []

    def on_req(req):
        pending.add(req.url)

    def on_resp(resp):
        pending.discard(resp.url)
        cl = resp.headers.get("content-length")
        completed.append({
            "url": resp.url,
            "type": resp.request.resource_type,
            "bytes": int(cl) if cl and cl.isdigit() else 0,
        })

    page.on("request", on_req)
    page.on("response", on_resp)
    page.on("requestfailed", lambda r: pending.discard(r.url))
    page.on("pageerror", lambda e: pageerrors.append(str(e)))

    t0 = time.perf_counter()
    page.goto(base_url + "/", wait_until="commit", timeout=20000)

    wait_until(lambda: page.evaluate("Boolean(document.querySelector('#Home h1'))"), page, timeout_s=15.0, step_ms=30)
    shell_ms = round((time.perf_counter() - t0) * 1000, 1)

    wait_until(lambda: page.evaluate("!document.querySelector('[data-static-shell]') && document.styleSheets.length > 0"), page, timeout_s=20.0, step_ms=40)
    app_ms = round((time.perf_counter() - t0) * 1000, 1)

    wait_until(lambda: page.evaluate("""() => {
        const bg = document.querySelector('#Home section img');
        const bgOk = bg ? (bg.complete && bg.naturalWidth > 0) : false;
        const poster = document.querySelector('[data-hero-fallback] img');
        const ready = document.getElementById('Home')?.getAttribute('data-hero-scene-state') === 'ready';
        return bgOk && (ready || Boolean(poster && poster.complete && poster.naturalWidth > 0));
    }"""), page, timeout_s=20.0, step_ms=50)
    art_ms = round((time.perf_counter() - t0) * 1000, 1)

    # Allow LCP / longtask observers a brief settle window
    page.wait_for_timeout(350)
    perf = page.evaluate("""() => {
        const nav = performance.getEntriesByType('navigation')[0];
        return {
            ttfbMs: nav ? Math.round((nav.responseStart - nav.requestStart) * 10) / 10 : null,
            lcpMs: window.__perfMetrics?.lcp ?? null,
            cls: Math.round((window.__perfMetrics?.cls ?? 0) * 10000) / 10000,
            longTasks: window.__perfMetrics?.longTasks ?? [],
            sceneState: document.getElementById('Home')?.getAttribute('data-hero-scene-state'),
        };
    }""")

    # Transfer split
    core_b = sum(r["bytes"] for r in completed if r["type"] in ("document", "stylesheet", "font") or ("index-" in r["url"] and r["type"] == "script"))
    hero_art_b = sum(r["bytes"] for r in completed if any(k in r["url"] for k in ("hero-backdrop", "hero-astronaut-still")))
    hero_3d_b = sum(r["bytes"] for r in completed if "HeroScene-" in r["url"] or r["url"].endswith(".glb") or r["url"].startswith("blob:"))
    other_b = sum(r["bytes"] for r in completed) - core_b - hero_art_b - hero_3d_b

    page.close()
    return {
        "ttfbMs": perf["ttfbMs"],
        "shellReadyMs": shell_ms,
        "appCommitMs": app_ms,
        "visualArtReadyMs": art_ms,
        "lcpMs": perf["lcpMs"],
        "cls": perf["cls"],
        "maxLongTaskMs": max(perf["longTasks"]) if perf["longTasks"] else 0.0,
        "longTaskCount": len(perf["longTasks"]),
        "sceneStateAtSample": perf["sceneState"],
        "transferSplitRawBytes": {
            "core": core_b,
            "heroArt": hero_art_b,
            "belowFoldAndIcons": other_b,
            "hero3d": hero_3d_b,
            "totalCompleted": sum(r["bytes"] for r in completed),
        },
        "pendingCountAtSample": len(pending),
        "pageerrors": pageerrors,
    }


def summarize_samples(samples):
    def agg(key):
        vals = [s[key] for s in samples if s[key] is not None]
        if not vals:
            return None
        return {
            "median": round(statistics.median(vals), 1),
            "min": round(min(vals), 1),
            "max": round(max(vals), 1),
        }

    return {
        "count": len(samples),
        "ttfbMs": agg("ttfbMs"),
        "shellReadyMs": agg("shellReadyMs"),
        "appCommitMs": agg("appCommitMs"),
        "visualArtReadyMs": agg("visualArtReadyMs"),
        "lcpMs": agg("lcpMs"),
        "cls": agg("cls"),
        "maxLongTaskMs": agg("maxLongTaskMs"),
        "rawSamples": samples,
    }


def run_timing_matrix(browser, browser_name, base_url, include_mobile=False):
    out = {"browser": browser_name, "version": browser.version, "conditions": {}}
    constrained = {
        "latency": 150,
        "down": int(1.6 * 1024 * 1024 / 8),
        "up": int(750 * 1024 / 8),
    }

    # Normal Desktop: 3 cold + 1 warm
    cold_norm = []
    for _ in range(3):
        ctx = browser.new_context(viewport={"width": 1440, "height": 1000})
        cold_norm.append(measure_visit(ctx, base_url, throttle=None, cpu_rate=1, disable_cache=True))
        ctx.close()
    # Warm revisit in a primed context
    ctx_warm = browser.new_context(viewport={"width": 1440, "height": 1000})
    _prime = measure_visit(ctx_warm, base_url, throttle=None, cpu_rate=1, disable_cache=False)
    warm_norm = measure_visit(ctx_warm, base_url, throttle=None, cpu_rate=1, disable_cache=False)
    ctx_warm.close()
    out["conditions"]["desktop_normal_cold_3x"] = summarize_samples(cold_norm)
    out["conditions"]["desktop_normal_warm"] = warm_norm

    # Constrained Desktop: 3 cold + 1 warm
    cold_con = []
    for _ in range(3):
        ctx = browser.new_context(viewport={"width": 1440, "height": 1000})
        cold_con.append(measure_visit(ctx, base_url, throttle=constrained, cpu_rate=1, disable_cache=True))
        ctx.close()
    ctx_warm_c = browser.new_context(viewport={"width": 1440, "height": 1000})
    _prime_c = measure_visit(ctx_warm_c, base_url, throttle=None, cpu_rate=1, disable_cache=False)
    warm_con = measure_visit(ctx_warm_c, base_url, throttle=constrained, cpu_rate=1, disable_cache=False)
    ctx_warm_c.close()
    out["conditions"]["desktop_constrained_cold_3x"] = summarize_samples(cold_con)
    out["conditions"]["desktop_constrained_warm"] = warm_con

    if include_mobile:
        cold_mob = []
        for _ in range(3):
            ctx = browser.new_context(viewport={"width": 390, "height": 844})
            cold_mob.append(measure_visit(ctx, base_url, throttle=constrained, cpu_rate=4, disable_cache=True))
            ctx.close()
        out["conditions"]["mobile_constrained_4xcpu_cold_3x"] = summarize_samples(cold_mob)

    return out


def run_filmstrip_and_layouts(browser, base_url, out_dir: Path):
    failures = []
    layouts = {}

    # Visual layout checks at 1440x1000, 390x844, 320x800
    for name, vp in [("1440x1000", {"width": 1440, "height": 1000}), ("390x844", {"width": 390, "height": 844}), ("320x800", {"width": 320, "height": 800})]:
        ctx = browser.new_context(viewport=vp)
        page = ctx.new_page()
        page.goto(base_url + "/", wait_until="domcontentloaded", timeout=15000)
        wait_until(lambda: page.evaluate("document.getElementById('Home')?.getAttribute('data-hero-scene-state') === 'ready'"), page, timeout_s=15.0)
        page.wait_for_timeout(400)
        metrics = page.evaluate("""() => ({
            innerWidth: window.innerWidth,
            scrollWidth: document.documentElement.scrollWidth,
            h1Text: document.querySelector('#Home h1')?.textContent?.trim(),
            h1Opacity: parseFloat(getComputedStyle(document.querySelector('#Home h1')).opacity),
            canvasCount: document.querySelectorAll('#Home canvas').length,
        })""")
        page.screenshot(path=str(out_dir / f"03-layout-{name}.png"))
        ctx.close()
        layouts[name] = metrics
        if metrics["scrollWidth"] > metrics["innerWidth"] + 1:
            failures.append(f"Horizontal overflow at {name}: {metrics}")
        if metrics["h1Opacity"] < 0.99 or metrics["canvasCount"] != 1:
            failures.append(f"Layout readiness invalid at {name}: {metrics}")

    # Staged transition filmstrip (1440x1000)
    # Frame 1: Pure static HTML + inline critical CSS (external CSS & JS aborted so compositor paints immediately)
    ctx_html = browser.new_context(viewport={"width": 1440, "height": 1000})
    page_html = ctx_html.new_page()
    page_html.route("**/assets/index-*.css", lambda r: r.abort("failed"))
    page_html.route("**/assets/index-*.js", lambda r: r.abort("failed"))
    page_html.goto(base_url + "/", wait_until="domcontentloaded", timeout=15000)
    page_html.wait_for_timeout(200)
    page_html.screenshot(path=str(out_dir / "03-film-01-first-html.png"))
    page_html.unroute_all(behavior="ignoreErrors")
    ctx_html.close()

    # Frames 2-6: Critical CSS + font -> module pending -> GLB pending -> first model frame -> settled
    ctx = browser.new_context(viewport={"width": 1440, "height": 1000})
    page = ctx.new_page()
    held_js, held_mod, held_glb = [], [], []
    page.route("**/assets/index-*.js", lambda r: held_js.append(r))
    page.route("**/assets/HeroScene-*.js", lambda r: held_mod.append(r))
    page.route("**/*.glb", lambda r: held_glb.append(r))

    page.goto(base_url + "/", wait_until="commit", timeout=15000)
    wait_until(lambda: page.evaluate("document.styleSheets.length > 0 && Boolean(document.querySelector('[data-static-shell]'))"), page, timeout_s=8.0)
    page.wait_for_timeout(300)
    page.screenshot(path=str(out_dir / "03-film-02-critical-css.png"))

    for r in held_js:
        r.continue_()
    held_js.clear()
    wait_until(lambda: page.evaluate("!document.querySelector('[data-static-shell]')"), page, timeout_s=8.0)
    page.wait_for_timeout(400)
    st_mod = page.evaluate("""() => ({
        fallbackAttr: document.querySelector('[data-hero-fallback]')?.getAttribute('data-hero-fallback'),
        hasPercentLoaded: /%\\s*Loaded/i.test(document.body.innerText),
    })""")
    page.screenshot(path=str(out_dir / "03-film-03-module-pending.png"))

    for r in held_mod:
        r.continue_()
    held_mod.clear()
    page.wait_for_timeout(700)
    st_glb = page.evaluate("""() => ({
        fallbackAttr: document.querySelector('[data-hero-fallback]')?.getAttribute('data-hero-fallback'),
        stageOpacity: parseFloat(getComputedStyle(document.querySelector('[data-hero-scene-stage]')).opacity),
        hasPercentLoaded: /%\\s*Loaded/i.test(document.body.innerText),
    })""")
    page.screenshot(path=str(out_dir / "03-film-04-glb-pending.png"))

    for r in held_glb:
        r.continue_()
    held_glb.clear()
    wait_until(lambda: page.evaluate("document.getElementById('Home')?.getAttribute('data-hero-scene-state') === 'ready'"), page, timeout_s=15.0)
    page.screenshot(path=str(out_dir / "03-film-05-first-model-frame.png"))

    page.wait_for_timeout(600)
    page.screenshot(path=str(out_dir / "03-film-06-settled.png"))
    page.unroute_all(behavior="ignoreErrors")
    ctx.close()

    if st_mod["fallbackAttr"] != "loading" or st_mod["hasPercentLoaded"]:
        failures.append(f"Filmstrip module-pending invalid: {st_mod}")
    if st_glb["fallbackAttr"] != "loading" or st_glb["stageOpacity"] != 0 or st_glb["hasPercentLoaded"]:
        failures.append(f"Filmstrip glb-pending invalid: {st_glb}")

    return {"layouts": layouts, "filmstrip": {"modulePending": st_mod, "glbPending": st_glb}, "failures": failures}


def run_fault_matrix(browser, base_url, out_dir: Path):
    canonical = load_canonical_projects()
    results = {}
    failures = []

    def check_essential_readable(page):
        return page.evaluate("""() => ({
            h1: document.querySelector('h1')?.textContent?.trim() || null,
            hasProjects: Boolean(document.getElementById('Projects')),
            hasContact: Boolean(document.getElementById('Contact')),
            bodyLen: (document.body.innerText || '').trim().length,
            sceneState: document.getElementById('Home')?.getAttribute('data-hero-scene-state') || null,
            fallbackAttr: document.querySelector('[data-hero-fallback]')?.getAttribute('data-hero-fallback') || null,
            canvasCount: document.querySelectorAll('#Home canvas').length,
        })""")

    # 1. Disable JS
    ctx = browser.new_context(viewport={"width": 1440, "height": 1000}, java_script_enabled=False)
    page = ctx.new_page()
    page.goto(base_url + "/", wait_until="domcontentloaded", timeout=10000)
    st = check_essential_readable(page)
    links = page.evaluate("Array.from(document.querySelectorAll('#Projects a')).map(a => a.getAttribute('href'))")
    ctx.close()
    ok = st["h1"] == "Hi, I'm Bradley" and all(p["href"] in links for p in canonical)
    results["no_js"] = {"passed": ok, **st}
    if not ok:
        failures.append(f"fault no_js failed: {st}")

    # 2. Abort entry JS
    ctx = browser.new_context(viewport={"width": 1440, "height": 1000})
    page = ctx.new_page()
    page.route("**/assets/index-*.js", lambda r: r.abort("failed"))
    page.goto(base_url + "/", wait_until="domcontentloaded", timeout=10000)
    page.wait_for_timeout(400)
    st = check_essential_readable(page)
    page.unroute_all(behavior="ignoreErrors")
    ctx.close()
    ok = st["h1"] == "Hi, I'm Bradley" and st["hasProjects"] and st["hasContact"]
    results["abort_entry_js"] = {"passed": ok, **st}
    if not ok:
        failures.append(f"fault abort_entry_js failed: {st}")

    # 3. Abort font
    ctx = browser.new_context(viewport={"width": 1440, "height": 1000})
    page = ctx.new_page()
    page.route("**/*.woff2", lambda r: r.abort("failed"))
    page.goto(base_url + "/", wait_until="domcontentloaded", timeout=15000)
    wait_until(lambda: page.evaluate("!document.querySelector('[data-static-shell]')"), page, timeout_s=8.0)
    st = check_essential_readable(page)
    h1_op = page.evaluate("parseFloat(getComputedStyle(document.querySelector('#Home h1')).opacity)")
    page.unroute_all(behavior="ignoreErrors")
    ctx.close()
    ok = h1_op >= 0.99 and st["bodyLen"] > 1000
    results["abort_font"] = {"passed": ok, "h1Opacity": h1_op, **st}
    if not ok:
        failures.append(f"fault abort_font failed: {results['abort_font']}")

    # 4. Abort HeroScene chunk (verify no unbounded retry)
    ctx = browser.new_context(viewport={"width": 1440, "height": 1000})
    page = ctx.new_page()
    chunk_reqs = []
    page.on("request", lambda r: chunk_reqs.append(r.url) if "HeroScene-" in r.url else None)
    page.route("**/assets/HeroScene-*.js", lambda r: r.abort("failed"))
    page.goto(base_url + "/", wait_until="domcontentloaded", timeout=15000)
    wait_until(lambda: page.evaluate("document.getElementById('Home')?.getAttribute('data-hero-scene-state') === 'error'"), page, timeout_s=8.0)
    page.wait_for_timeout(1000)
    st = check_essential_readable(page)
    page.unroute_all(behavior="ignoreErrors")
    ctx.close()
    ok = st["fallbackAttr"] == "error" and st["canvasCount"] == 0 and len(chunk_reqs) == 1
    results["abort_heroscene"] = {"passed": ok, "chunkAttempts": len(chunk_reqs), **st}
    if not ok:
        failures.append(f"fault abort_heroscene failed: {results['abort_heroscene']}")

    # 5. Slow eventual GLB success (2.2s delay then succeed)
    ctx = browser.new_context(viewport={"width": 1440, "height": 1000})
    page = ctx.new_page()
    held_glb = []
    page.route("**/*.glb", lambda r: held_glb.append(r))
    page.goto(base_url + "/", wait_until="domcontentloaded", timeout=15000)
    page.wait_for_timeout(1800)
    mid_st = check_essential_readable(page)
    for r in held_glb:
        r.continue_()
    held_glb.clear()
    ok_ready = wait_until(lambda: page.evaluate("document.getElementById('Home')?.getAttribute('data-hero-scene-state') === 'ready'"), page, timeout_s=15.0)
    end_st = check_essential_readable(page)
    page.unroute_all(behavior="ignoreErrors")
    ctx.close()
    ok = mid_st["fallbackAttr"] == "loading" and bool(ok_ready) and end_st["canvasCount"] == 1
    results["delay_glb_then_succeed"] = {"passed": ok, "duringDelay": mid_st, "afterRelease": end_st}
    if not ok:
        failures.append(f"fault delay_glb_then_succeed failed: {results['delay_glb_then_succeed']}")

    # 6. Reject GLB (verify clean fallback + no retry loop)
    ctx = browser.new_context(viewport={"width": 1440, "height": 1000})
    page = ctx.new_page()
    glb_reqs = []
    page.on("request", lambda r: glb_reqs.append(r.url) if r.url.endswith(".glb") else None)
    page.route("**/*.glb", lambda r: r.abort("failed"))
    page.goto(base_url + "/", wait_until="domcontentloaded", timeout=15000)
    wait_until(lambda: page.evaluate("document.getElementById('Home')?.getAttribute('data-hero-scene-state') === 'error'"), page, timeout_s=8.0)
    page.wait_for_timeout(1000)
    st = check_essential_readable(page)
    page.unroute_all(behavior="ignoreErrors")
    ctx.close()
    ok = st["fallbackAttr"] == "error" and st["canvasCount"] == 0 and len(glb_reqs) <= 2
    results["reject_glb"] = {"passed": ok, "glbAttempts": len(glb_reqs), **st}
    if not ok:
        failures.append(f"fault reject_glb failed: {results['reject_glb']}")

    # 7. WebGL unavailable
    ctx = browser.new_context(viewport={"width": 1440, "height": 1000})
    page = ctx.new_page()
    errs = []
    page.on("pageerror", lambda e: errs.append(str(e)))
    page.add_init_script("""(() => {
        const orig = HTMLCanvasElement.prototype.getContext;
        HTMLCanvasElement.prototype.getContext = function(t, ...a) {
            if (t && (t.includes('webgl') || t === 'experimental-webgl')) return null;
            return orig.call(this, t, ...a);
        };
    })();""")
    page.goto(base_url + "/", wait_until="domcontentloaded", timeout=15000)
    wait_until(lambda: page.evaluate("document.getElementById('Home')?.getAttribute('data-hero-scene-state') === 'error'"), page, timeout_s=8.0)
    st = check_essential_readable(page)
    ctx.close()
    ok = st["fallbackAttr"] == "error" and st["canvasCount"] == 0 and not errs
    results["no_webgl"] = {"passed": ok, "pageerrors": errs, **st}
    if not ok:
        failures.append(f"fault no_webgl failed: {results['no_webgl']}")

    # 8. WebGL context loss
    ctx = browser.new_context(viewport={"width": 1440, "height": 1000})
    page = ctx.new_page()
    errs = []
    page.on("pageerror", lambda e: errs.append(str(e)))
    page.goto(base_url + "/", wait_until="domcontentloaded", timeout=15000)
    wait_until(lambda: page.evaluate("document.getElementById('Home')?.getAttribute('data-hero-scene-state') === 'ready'"), page, timeout_s=15.0)
    page.evaluate("document.querySelector('#Home canvas')?.dispatchEvent(new Event('webglcontextlost', { cancelable: true }))")
    wait_until(lambda: page.evaluate("document.getElementById('Home')?.getAttribute('data-hero-scene-state') === 'error'"), page, timeout_s=5.0)
    st = check_essential_readable(page)
    ctx.close()
    ok = st["fallbackAttr"] == "error" and st["canvasCount"] == 0 and not errs
    results["context_lost"] = {"passed": ok, "pageerrors": errs, **st}
    if not ok:
        failures.append(f"fault context_lost failed: {results['context_lost']}")

    # 9. Image failure (abort hero backdrop + poster)
    ctx = browser.new_context(viewport={"width": 1440, "height": 1000})
    page = ctx.new_page()
    errs = []
    page.on("pageerror", lambda e: errs.append(str(e)))
    page.route("**/assets/optimized/hero-*.webp", lambda r: r.abort("failed"))
    page.goto(base_url + "/", wait_until="domcontentloaded", timeout=15000)
    wait_until(lambda: page.evaluate("!document.querySelector('[data-static-shell]')"), page, timeout_s=8.0)
    st = check_essential_readable(page)
    page.screenshot(path=str(out_dir / "03-fault-image-failure.png"))
    page.unroute_all(behavior="ignoreErrors")
    ctx.close()
    ok = st["h1"] == "Hi, I'm Bradley" and st["hasProjects"] and st["hasContact"] and not errs
    results["image_failure"] = {"passed": ok, "pageerrors": errs, **st}
    if not ok:
        failures.append(f"fault image_failure failed: {results['image_failure']}")

    # 10. Repeated refresh (3x)
    ctx = browser.new_context(viewport={"width": 1440, "height": 1000})
    page = ctx.new_page()
    errs = []
    page.on("pageerror", lambda e: errs.append(str(e)))
    for i in range(3):
        if i == 0:
            page.goto(base_url + "/", wait_until="domcontentloaded", timeout=15000)
        else:
            page.reload(wait_until="domcontentloaded", timeout=15000)
        wait_until(lambda: page.evaluate("document.getElementById('Home')?.getAttribute('data-hero-scene-state') === 'ready'"), page, timeout_s=15.0)
    st = check_essential_readable(page)
    ctx.close()
    ok = st["sceneState"] == "ready" and st["canvasCount"] == 1 and not errs
    results["repeated_refresh_3x"] = {"passed": ok, "pageerrors": errs, **st}
    if not ok:
        failures.append(f"fault repeated_refresh_3x failed: {results['repeated_refresh_3x']}")

    # 11. Leave and re-enter hero during GLB load
    ctx = browser.new_context(viewport={"width": 1440, "height": 1000})
    page = ctx.new_page()
    errs = []
    page.on("pageerror", lambda e: errs.append(str(e)))
    held = []
    page.route("**/*.glb", lambda r: held.append(r))
    page.goto(base_url + "/", wait_until="domcontentloaded", timeout=15000)
    page.wait_for_timeout(800)
    page.evaluate("document.getElementById('About').scrollIntoView({ behavior: 'instant' })")
    page.wait_for_timeout(400)
    for r in held:
        r.continue_()
    held.clear()
    page.wait_for_timeout(500)
    page.evaluate("window.scrollTo({ top: 0, behavior: 'instant' })")
    ok_ready = wait_until(lambda: page.evaluate("document.getElementById('Home')?.getAttribute('data-hero-scene-state') === 'ready'"), page, timeout_s=15.0)
    st = check_essential_readable(page)
    page.unroute_all(behavior="ignoreErrors")
    ctx.close()
    ok = bool(ok_ready) and st["canvasCount"] == 1 and not errs
    results["leave_reenter_during_load"] = {"passed": ok, "pageerrors": errs, **st}
    if not ok:
        failures.append(f"fault leave_reenter_during_load failed: {results['leave_reenter_during_load']}")

    return {"results": results, "failures": failures}


def run_preserved_smoke(browser, base_url):
    failures = []
    smoke = {}

    # 1. Direct #About / #Projects / #Contact + return to #Home
    for frag in ("#About", "#Projects", "#Contact"):
        ctx = browser.new_context(viewport={"width": 1440, "height": 1000})
        page = ctx.new_page()
        reqs = []
        page.on("request", lambda r: reqs.append(r.url))
        page.goto(base_url + "/" + frag, wait_until="domcontentloaded", timeout=15000)
        page.wait_for_timeout(900)
        leaked = [u.split("/")[-1] for u in reqs if any(k in u for k in ("hero-backdrop", "hero-astronaut-still", "HeroScene-", ".glb"))]
        page.evaluate("window.scrollTo({ top: 0, behavior: 'instant' })")
        ret_ready = wait_until(lambda: page.evaluate("document.getElementById('Home')?.getAttribute('data-hero-scene-state') === 'ready'"), page, timeout_s=15.0)
        ctx.close()
        smoke[f"direct_{frag[1:].lower()}"] = {"leakedHeroAssets": leaked, "homeReadyOnReturn": bool(ret_ready)}
        if leaked or not ret_ready:
            failures.append(f"smoke {frag} failed: {smoke[f'direct_{frag[1:].lower()}']}")

    # 2. Interactive smoke: gallery rapid switch, workbench nudge/reset, clipboard failure, Globe & Hero draw pause, contact typing (NO submit)
    ctx = browser.new_context(viewport={"width": 1440, "height": 1000})
    page = ctx.new_page()
    page.add_init_script(WEBGL_DRAW_COUNTER_INIT)
    errs = []
    page.on("pageerror", lambda e: errs.append(str(e)))
    page.goto(base_url + "/", wait_until="domcontentloaded", timeout=15000)
    wait_until(lambda: page.evaluate("document.getElementById('Home')?.getAttribute('data-hero-scene-state') === 'ready'"), page, timeout_s=15.0)

    # Measure Hero draws while visible vs offscreen
    d0 = page.evaluate("window.__glStats.heroDraws")
    page.wait_for_timeout(400)
    d1 = page.evaluate("window.__glStats.heroDraws")
    hero_visible_draws = d1 - d0

    # Scroll to #Projects (both #Home and #About offscreen) and verify Hero draws pause
    page.evaluate("document.getElementById('Projects').scrollIntoView({ behavior: 'instant' })")
    page.wait_for_timeout(300)
    off0 = page.evaluate("({ ...window.__glStats })")
    page.wait_for_timeout(500)
    off1 = page.evaluate("({ ...window.__glStats })")
    hero_offscreen_draws = off1["heroDraws"] - off0["heroDraws"]

    # Gallery rapid switching across all 5 panels
    proj_btns = page.locator('#Projects button[aria-expanded]')
    proj_count = proj_btns.count()
    for i in range(proj_count):
        proj_btns.nth(i).click()
    active_expanded = page.locator('#Projects button[aria-expanded="true"]').count()

    # Workbench controls (open <details> disclosure, nudge, and reset) + Clipboard failure test in #About
    page.evaluate("document.getElementById('About').scrollIntoView({ behavior: 'instant' })")
    page.wait_for_timeout(400)
    details_summary = page.locator('#About details summary').first
    if details_summary.is_visible():
        details_summary.click()
        page.wait_for_timeout(150)
    nudge_btn = page.locator('#About button:has-text("Move right")').first
    if nudge_btn.is_visible():
        nudge_btn.click()
        page.wait_for_timeout(100)
    reset_btn = page.locator('#About button:has-text("Reset")').first
    reset_ok = reset_btn.is_visible()
    if reset_ok:
        reset_btn.click()

    # Mock clipboard rejection and click Copy email button
    page.evaluate("""() => {
        Object.defineProperty(navigator, 'clipboard', {
            configurable: true,
            value: { writeText: () => Promise.reject(new Error('Clipboard blocked')) },
        });
    }""")
    copy_btn = page.locator('#About button:has-text("Copy")').first
    copy_btn.click()
    page.wait_for_timeout(200)
    about_text_after_copy = page.locator("#About").inner_text()

    # Contact typing WITHOUT submission
    page.evaluate("document.getElementById('Contact').scrollIntoView({ behavior: 'instant' })")
    page.wait_for_timeout(200)
    page.fill('#Contact input[name="name"]', "Verification Check")
    page.fill('#Contact input[name="email"]', "verify@example.com")
    page.fill('#Contact textarea[name="message"]', "Typing check only — not submitted.")
    typed_val = page.input_value('#Contact textarea[name="message"]')

    # Return to #Home -> verify no duplicate canvas
    page.evaluate("window.scrollTo({ top: 0, behavior: 'instant' })")
    page.wait_for_timeout(300)
    final_canvases = page.evaluate("document.querySelectorAll('#Home canvas').length")
    ctx.close()

    # 3. Mobile drawer smoke (390x844)
    ctx_m = browser.new_context(viewport={"width": 390, "height": 844})
    page_m = ctx_m.new_page()
    page_m.goto(base_url + "/", wait_until="domcontentloaded", timeout=15000)
    wait_until(lambda: page_m.evaluate("!document.querySelector('[data-static-shell]')"), page_m, timeout_s=8.0)
    toggle = page_m.locator('button img[alt="toggle"]').locator("..")
    toggle.click()
    page_m.wait_for_timeout(300)
    drawer_links = page_m.locator('nav a[href="#Projects"]:visible').count()
    toggle.click()
    page_m.wait_for_timeout(200)
    ctx_m.close()

    smoke["interactive"] = {
        "heroVisibleDraws400ms": hero_visible_draws,
        "heroOffscreenDraws500ms": hero_offscreen_draws,
        "galleryPanelCount": proj_count,
        "galleryActiveAfterRapidSwitch": active_expanded,
        "workbenchResetVisible": reset_ok,
        "clipboardHandledWithoutCrash": len(errs) == 0 and len(about_text_after_copy) > 100,
        "contactTypingOk": typed_val == "Typing check only — not submitted.",
        "finalHeroCanvasCount": final_canvases,
        "mobileDrawerVisibleProjectsLinks": drawer_links,
        "pageerrors": errs,
    }
    if hero_offscreen_draws != 0:
        failures.append(f"Hero WebGL did not pause offscreen: {hero_offscreen_draws} draws")
    if active_expanded != 1 or not reset_ok or not smoke["interactive"]["contactTypingOk"] or final_canvases != 1 or drawer_links < 1 or errs:
        failures.append(f"Interactive smoke check failed: {smoke['interactive']}")

    return {"smoke": smoke, "failures": failures}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out-dir", type=str, default="")
    parser.add_argument("--smoke-only", action="store_true", help="Rerun only preserved smoke checks after a targeted fix")
    args = parser.parse_args()

    out_dir = Path(args.out_dir) if args.out_dir else Path(tempfile.mkdtemp(prefix="loading-verify-03-"))
    out_dir.mkdir(parents=True, exist_ok=True)

    build_res = verify_build_and_posters()
    server, base_url = start_server(DIST_DIR)

    if args.smoke_only:
        try:
            with sync_playwright() as p:
                cr = p.chromium.launch(headless=True, args=["--use-gl=angle", "--use-angle=d3d11"])
                sm = run_preserved_smoke(cr, base_url)
                cr.close()
        finally:
            server.shutdown()
        out_smoke = out_dir / "03-smoke-rerun-raw.json"
        out_smoke.write_text(json.dumps(sm, indent=2), encoding="utf-8")
        print(f"WROTE {out_smoke}", flush=True)
        if sm["failures"]:
            print("FAILURES:", sm["failures"])
            sys.exit(1)
        print("SMOKE RERUN PASSED", flush=True)
        sys.exit(0)
    report = {
        "baseUrl": base_url,
        "buildAndPosters": build_res,
        "timingMatrix": {},
        "filmstripAndLayouts": {},
        "faultMatrix": {},
        "preservedSmoke": {},
        "failures": list(build_res["failures"]),
    }

    try:
        with sync_playwright() as p:
            # 1. Chromium consolidated pass
            print("Launching Chromium...", flush=True)
            cr = p.chromium.launch(headless=True, args=["--use-gl=angle", "--use-angle=d3d11"])
            report["timingMatrix"]["chromium"] = run_timing_matrix(cr, "Chromium", base_url, include_mobile=True)
            print("Done Chromium timing matrix", flush=True)

            fl = run_filmstrip_and_layouts(cr, base_url, out_dir)
            report["filmstripAndLayouts"] = fl
            report["failures"].extend(fl["failures"])
            print("Done filmstrip & layouts", flush=True)

            fm = run_fault_matrix(cr, base_url, out_dir)
            report["faultMatrix"] = fm["results"]
            report["failures"].extend(fm["failures"])
            print("Done fault matrix", flush=True)

            sm = run_preserved_smoke(cr, base_url)
            report["preservedSmoke"] = sm["smoke"]
            report["failures"].extend(sm["failures"])
            print("Done preserved smoke", flush=True)
            cr.close()

            # 2. Microsoft Edge timing matrix (if installed)
            try:
                print("Launching Microsoft Edge...", flush=True)
                edge = p.chromium.launch(channel="msedge", headless=True, args=["--use-gl=angle", "--use-angle=d3d11"])
                report["timingMatrix"]["msedge"] = run_timing_matrix(edge, "Microsoft Edge", base_url, include_mobile=False)
                print("Done Edge timing matrix", flush=True)
                edge.close()
            except Exception as exc:
                report["timingMatrix"]["msedge"] = {"skipped": True, "reason": str(exc)}
    finally:
        server.shutdown()

    out_json = out_dir / "03-verification-raw.json"
    out_json.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"WROTE {out_json}", flush=True)
    if report["failures"]:
        print("FAILURES:")
        for f in report["failures"]:
            print(" -", f)
        sys.exit(1)
    print("ALL CONSOLIDATED TASK 03 VERIFICATION CHECKS PASSED", flush=True)
    sys.exit(0)


if __name__ == "__main__":
    main()
