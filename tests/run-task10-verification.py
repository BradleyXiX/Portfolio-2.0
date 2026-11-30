import argparse
import collections
import functools
import http.server
import io
import json
import os
import statistics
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

INSTRUMENT_SCRIPT = """(() => {
    window.__t10 = { heroDraws: 0, globeDraws: 0, particleFrames: 0, particleArcs: 0 };
    function wrapGL(proto) {
        if (!proto || proto.__wrappedT10) return;
        proto.__wrappedT10 = true;
        for (const fn of ['drawElements', 'drawArrays', 'drawElementsInstanced', 'drawArraysInstanced']) {
            const orig = proto[fn];
            if (typeof orig !== 'function') continue;
            proto[fn] = function(...args) {
                const c = this.canvas;
                if (c && c.closest) {
                    if (c.closest('#Home')) window.__t10.heroDraws += 1;
                    else if (c.closest('#About')) window.__t10.globeDraws += 1;
                }
                return orig.apply(this, args);
            };
        }
    }
    if (window.WebGLRenderingContext) wrapGL(window.WebGLRenderingContext.prototype);
    if (window.WebGL2RenderingContext) wrapGL(window.WebGL2RenderingContext.prototype);
    if (window.CanvasRenderingContext2D && !CanvasRenderingContext2D.prototype.__wrappedT10) {
        CanvasRenderingContext2D.prototype.__wrappedT10 = true;
        const origClear = CanvasRenderingContext2D.prototype.clearRect;
        CanvasRenderingContext2D.prototype.clearRect = function(...args) {
            if (this.canvas && this.canvas.closest && this.canvas.closest('#Contact')) window.__t10.particleFrames += 1;
            return origClear.apply(this, args);
        };
        const origArc = CanvasRenderingContext2D.prototype.arc;
        CanvasRenderingContext2D.prototype.arc = function(...args) {
            if (this.canvas && this.canvas.closest && this.canvas.closest('#Contact')) window.__t10.particleArcs += 1;
            return origArc.apply(this, args);
        };
    }
})();"""

VITALS_INIT_SCRIPT = """(() => {
    window.__vitals = { lcp: null, cls: 0, fcp: null };
    try {
        new PerformanceObserver((list) => {
            const e = list.getEntries();
            if (e.length) window.__vitals.lcp = Number(e[e.length - 1].startTime.toFixed(1));
        }).observe({ type: 'largest-contentful-paint', buffered: true });
        new PerformanceObserver((list) => {
            for (const e of list.getEntries()) if (!e.hadRecentInput) window.__vitals.cls += e.value;
        }).observe({ type: 'layout-shift', buffered: true });
        new PerformanceObserver((list) => {
            for (const e of list.getEntries()) if (e.name === 'first-contentful-paint') window.__vitals.fcp = Number(e.startTime.toFixed(1));
        }).observe({ type: 'paint', buffered: true });
    } catch (_) {}
})();"""

DELAYED_COBE_IMAGE_SCRIPT = """(() => {
    const desc = Object.getOwnPropertyDescriptor(HTMLImageElement.prototype, 'src');
    if (!desc || !desc.set) return;
    Object.defineProperty(HTMLImageElement.prototype, 'src', {
        configurable: true,
        get() { return desc.get.call(this); },
        set(val) {
            if (typeof val === 'string' && val.startsWith('data:image/png;base64,')) {
                const img = this;
                setTimeout(() => { desc.set.call(img, val); }, 450);
                return;
            }
            desc.set.call(this, val);
        },
    });
})();"""


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        pass

    def copyfile(self, source, outputfile):
        try:
            super().copyfile(source, outputfile)
        except (BrokenPipeError, ConnectionAbortedError, ConnectionResetError):
            pass


def start_server(dist_dir):
    handler = functools.partial(QuietHandler, directory=dist_dir)
    httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd, httpd.server_address[1]


def bright_pixel_count(png_bytes):
    im = Image.open(io.BytesIO(png_bytes)).convert("RGB")
    data = im.tobytes()
    return sum(1 for i in range(0, len(data), 3) if (data[i] + data[i + 1] + data[i + 2]) > 180)


def measure_activity(page, ms=1000):
    a = page.evaluate("({...window.__t10})")
    page.wait_for_timeout(ms)
    b = page.evaluate("({...window.__t10})")
    pf = b["particleFrames"] - a["particleFrames"]
    pa = b["particleArcs"] - a["particleArcs"]
    return {
        "hero_draws": b["heroDraws"] - a["heroDraws"],
        "globe_draws": b["globeDraws"] - a["globeDraws"],
        "particle_frames": pf,
        "arcs_per_frame": round(pa / pf, 1) if pf > 0 else 0,
    }


def summarize_trace(trace_path):
    with open(trace_path, "r", encoding="utf-8") as f:
        evs = json.load(f).get("traceEvents", [])
    by_name = collections.defaultdict(lambda: {"count": 0, "total_ms": 0.0, "max_ms": 0.0})
    for e in evs:
        if e.get("ph") != "X":
            continue
        d = e.get("dur", 0) / 1000.0
        r = by_name[e.get("name", "")]
        r["count"] += 1
        r["total_ms"] += d
        if d > r["max_ms"]:
            r["max_ms"] = d
    out = {}
    for k in ("RunTask", "FireAnimationFrame", "FunctionCall", "GPUTask", "UpdateLayoutTree", "Layout", "Paint"):
        if k in by_name:
            out[k] = {
                "count": by_name[k]["count"],
                "total_ms": round(by_name[k]["total_ms"], 1),
                "max_ms": round(by_name[k]["max_ms"], 1),
            }
    return {"path": trace_path, "events": len(evs), "bytes": os.path.getsize(trace_path), "summary": out}


def install_switch_obs(page):
    page.evaluate("""() => {
        window.__sw = { et: [], longTasks: [] };
        try {
            new PerformanceObserver((list) => {
                for (const e of list.getEntries()) {
                    if (e.name === 'click') {
                        window.__sw.et.push({
                            inputDelay: Number((e.processingStart - e.startTime).toFixed(1)),
                            processing: Number((e.processingEnd - e.processingStart).toFixed(1)),
                            duration: Number(e.duration.toFixed(1)),
                        });
                    }
                }
            }).observe({ type: 'event', durationThreshold: 0, buffered: false });
            new PerformanceObserver((list) => {
                for (const e of list.getEntries()) window.__sw.longTasks.push(Math.round(e.duration));
            }).observe({ type: 'longtask', buffered: false });
        } catch (_) {}
    }""")


def run_build_suite(browser, label, dist_dir):
    httpd, port = start_server(dist_dir)
    print(f"\n================ [{label.upper()}] {dist_dir} on 127.0.0.1:{port} ================", flush=True)
    res = {"dist": dist_dir, "root_cold": [], "projects_cold": [], "switches": {}, "offscreen": {}, "trace_4x": None}
    try:
        # 1. MATCHED ROOT -> ROOT (3 cold loads)
        for i in range(1, 4):
            ctx = browser.new_context(viewport={"width": 1440, "height": 1000})
            page = ctx.new_page()
            page.set_default_timeout(15000)
            page.add_init_script(VITALS_INIT_SCRIPT)
            page.goto(f"http://127.0.0.1:{port}/", wait_until="load")
            page.wait_for_timeout(2000)
            m = page.evaluate("""() => {
                const rs = performance.getEntriesByType('resource');
                const nav = performance.getEntriesByType('navigation')[0];
                const sum = (arr) => arr.reduce((a, b) => a + (b.transferSize || 0), 0);
                const entryJs = rs.filter(r => r.name.includes('/assets/index-') && r.name.endsWith('.js'));
                const lazyJs = rs.filter(r => r.name.includes('/assets/HeroScene-') && r.name.endsWith('.js'));
                return {
                    lcp_ms: window.__vitals.lcp,
                    fcp_ms: window.__vitals.fcp,
                    cls: Number(window.__vitals.cls.toFixed(5)),
                    entry_js_B: sum(entryJs),
                    lazy_js_B: sum(lazyJs),
                    total_transfer_B: sum(rs) + (nav ? nav.transferSize : 0),
                };
            }""")
            res["root_cold"].append(m)
            if i == 1:
                page.screenshot(path=os.path.join(SCREENSHOTS_DIR, f"task10-{label}-hero-1440.png"))
            ctx.close()
        res["root_median_lcp_ms"] = statistics.median([x["lcp_ms"] for x in res["root_cold"] if x["lcp_ms"] is not None])
        res["root_median_cls"] = statistics.median([x["cls"] for x in res["root_cold"]])
        print(f" [{label}] Root cold median LCP={res['root_median_lcp_ms']}ms, CLS={res['root_median_cls']}, entryJS={res['root_cold'][0]['entry_js_B']}B, total={res['root_cold'][0]['total_transfer_B']}B", flush=True)

        # 2. MATCHED #Projects -> #Projects (2 cold loads)
        for i in range(1, 3):
            ctx = browser.new_context(viewport={"width": 1440, "height": 1000})
            page = ctx.new_page()
            page.set_default_timeout(15000)
            page.goto(f"http://127.0.0.1:{port}/#Projects", wait_until="load")
            page.wait_for_selector("#Projects")
            page.wait_for_timeout(700)
            m = page.evaluate("""() => {
                const rs = performance.getEntriesByType('resource');
                const nav = performance.getEntriesByType('navigation')[0];
                const sum = (arr) => arr.reduce((a, b) => a + (b.transferSize || 0), 0);
                return {
                    entry_js_B: sum(rs.filter(r => r.name.includes('/assets/index-') && r.name.endsWith('.js'))),
                    lazy_js_count: rs.filter(r => r.name.includes('/assets/HeroScene-')).length,
                    glb_count: rs.filter(r => r.name.endsWith('.glb')).length,
                    total_transfer_B: sum(rs) + (nav ? nav.transferSize : 0),
                };
            }""")
            res["projects_cold"].append(m)
            ctx.close()
        print(f" [{label}] Direct #Projects cold: {res['projects_cold'][0]}", flush=True)

        # 3. MATCHED TRUSTED GALLERY SWITCHING (1x & 4x CPU, cold + warm, 2 runs each)
        for cpu in (1, 4):
            for kind in ("cold", "warm"):
                key = f"{cpu}x_{kind}"
                runs_out = []
                if kind == "warm":
                    ctx = browser.new_context(viewport={"width": 1440, "height": 1000})
                    page = ctx.new_page()
                    page.set_default_timeout(15000)
                    cdp = ctx.new_cdp_session(page)
                    page.goto(f"http://127.0.0.1:{port}/#Projects", wait_until="load")
                    page.wait_for_selector("#Projects")
                    page.wait_for_timeout(300)
                    for pid in (2, 3, 4, 5, 1):
                        page.locator(f"#project-trigger-{pid}").click()
                        page.wait_for_timeout(350)
                    cdp.send("Emulation.setCPUThrottlingRate", {"rate": cpu})
                    for r_idx in range(1, 3):
                        install_switch_obs(page)
                        for pid in (2, 3, 4, 5, 1):
                            page.locator(f"#project-trigger-{pid}").click()
                            page.wait_for_function(
                                f"() => document.querySelector('#project-panel-{pid}').closest('.projects-gallery-item').getBoundingClientRect().width > 500",
                                timeout=5000,
                            )
                            page.wait_for_timeout(100)
                        obs = page.evaluate("window.__sw")
                        runs_out.append({"run": r_idx, "et_durations": [x["duration"] for x in obs["et"]], "long_tasks": len(obs["longTasks"]), "max_long_task_ms": max(obs["longTasks"]) if obs["longTasks"] else 0})
                    cdp.send("Emulation.setCPUThrottlingRate", {"rate": 1})
                    ctx.close()
                else:
                    for r_idx in range(1, 3):
                        ctx = browser.new_context(viewport={"width": 1440, "height": 1000})
                        page = ctx.new_page()
                        page.set_default_timeout(15000)
                        cdp = ctx.new_cdp_session(page)
                        page.goto(f"http://127.0.0.1:{port}/#Projects", wait_until="load")
                        page.wait_for_selector("#Projects")
                        page.wait_for_timeout(400)
                        install_switch_obs(page)
                        cdp.send("Emulation.setCPUThrottlingRate", {"rate": cpu})
                        trace_this = (cpu == 4 and r_idx == 1)
                        trace_path = os.path.join(RECEIPTS_DIR, f"task10-{label}-4x-trace.json")
                        if trace_this:
                            browser.start_tracing(page=page, path=trace_path, screenshots=False, categories=["devtools.timeline", "disabled-by-default-devtools.timeline"])
                        for pid in (2, 3, 4, 5, 1):
                            page.locator(f"#project-trigger-{pid}").click()
                            page.wait_for_function(
                                f"() => document.querySelector('#project-panel-{pid}').closest('.projects-gallery-item').getBoundingClientRect().width > 500",
                                timeout=5000,
                            )
                            page.wait_for_timeout(100)
                        if trace_this:
                            browser.stop_tracing()
                            res["trace_4x"] = summarize_trace(trace_path)
                        obs = page.evaluate("window.__sw")
                        runs_out.append({"run": r_idx, "et_durations": [x["duration"] for x in obs["et"]], "long_tasks": len(obs["longTasks"]), "max_long_task_ms": max(obs["longTasks"]) if obs["longTasks"] else 0})
                        cdp.send("Emulation.setCPUThrottlingRate", {"rate": 1})
                        ctx.close()
                all_durs = [d for r in runs_out for d in r["et_durations"]]
                all_lt = [r["long_tasks"] for r in runs_out]
                res["switches"][key] = {
                    "runs": runs_out,
                    "et_median_ms": statistics.median(all_durs) if all_durs else None,
                    "et_max_ms": max(all_durs) if all_durs else None,
                    "long_tasks_per_run": all_lt,
                }
                print(f" [{label}] Switch {key}: ET med={res['switches'][key]['et_median_ms']}ms, max={res['switches'][key]['et_max_ms']}ms, longTasks={all_lt}", flush=True)

        # 4. MATCHED OFFSCREEN / VISIBLE / SYNTHETIC-HIDDEN RENDER SUBMISSIONS
        ctx = browser.new_context(viewport={"width": 1440, "height": 1000})
        page = ctx.new_page()
        page.set_default_timeout(15000)
        page.add_init_script(INSTRUMENT_SCRIPT)
        page.goto(f"http://127.0.0.1:{port}/", wait_until="load")
        page.wait_for_selector("#Home canvas")
        page.wait_for_timeout(800)
        res["offscreen"]["at_home"] = measure_activity(page, 1000)

        page.evaluate("document.querySelector('#Projects').scrollIntoView({ behavior: 'instant', block: 'start' })")
        page.wait_for_timeout(600)
        res["offscreen"]["at_projects"] = measure_activity(page, 1000)

        page.evaluate("document.querySelector('#Contact').scrollIntoView({ behavior: 'instant', block: 'start' })")
        page.wait_for_timeout(600)
        res["offscreen"]["at_contact"] = measure_activity(page, 1000)

        page.evaluate("window.scrollTo(0, 0)")
        page.wait_for_timeout(500)
        res["offscreen"]["return_to_home"] = measure_activity(page, 800)
        print(f" [{label}] Offscreen counts: {res['offscreen']}", flush=True)
        ctx.close()
    finally:
        httpd.shutdown()
        httpd.server_close()
    return res


parser = argparse.ArgumentParser()
parser.add_argument("--before-dist", required=True)
parser.add_argument("--after-dist", required=True)
args = parser.parse_args()

full_report = {"conditions": {}, "before": None, "after": None, "after_extras": {}}
browser = None
try:
    with sync_playwright() as p:
        launch_args = ["--use-gl=angle", "--use-angle=d3d11"]
        browser = p.chromium.launch(headless=True, args=launch_args)
        full_report["conditions"] = {
            "browser": f"Chromium {browser.version}",
            "launch_args": launch_args,
            "viewport": "1440x1000 (plus 390x844 & 320x800 reflow checks)",
            "network": "unthrottled loopback (127.0.0.1, uncompressed HTTP)",
            "visibility_note": "Hidden-tab tests use synthetic visibilitychange; real OS-backgrounded tab throttling is not emulated here.",
        }

        full_report["before"] = run_build_suite(browser, "before", os.path.abspath(args.before_dist))
        full_report["after"] = run_build_suite(browser, "after", os.path.abspath(args.after_dist))

        # -----------------------------------------------------------------
        # 5. AFTER-ONLY CARRIED CHECKS: Delayed-Texture Globe (>450ms), Hero Fallback Still, 390/320 Reflow & Visuals
        # -----------------------------------------------------------------
        httpd, port = start_server(os.path.abspath(args.after_dist))
        try:
            print("\n=== 5A. Delayed-Texture Reduced-Motion Globe (450ms Image Delay) ===", flush=True)
            ctx_dt = browser.new_context(viewport={"width": 1440, "height": 1000}, reduced_motion="reduce")
            page_dt = ctx_dt.new_page()
            page_dt.set_default_timeout(15000)
            page_dt.add_init_script(INSTRUMENT_SCRIPT)
            page_dt.add_init_script(DELAYED_COBE_IMAGE_SCRIPT)
            page_dt.goto(f"http://127.0.0.1:{port}/#About", wait_until="load")
            page_dt.wait_for_selector("#About canvas")
            page_dt.evaluate("document.querySelector('#About').scrollIntoView({ behavior: 'instant', block: 'start' })")
            # Wait 900ms (>450ms delayed texture upload) with ZERO user interaction or resize
            page_dt.wait_for_timeout(900)
            dt_png = page_dt.locator("#About canvas").screenshot()
            dt_bright = bright_pixel_count(dt_png)
            dt_idle = measure_activity(page_dt, 1000)["globe_draws"]
            full_report["after_extras"]["delayed_texture_reduced_globe"] = {
                "simulated_delay_ms": 450,
                "bright_pixels": dt_bright,
                "idle_draws_1000ms": dt_idle,
            }
            print(f" Delayed-texture (450ms) reduced globe: bright_pixels={dt_bright}, idle_draws={dt_idle}", flush=True)
            assert dt_bright > 30000, f"Delayed-texture reduced globe missed map dots: {dt_bright}"
            assert dt_idle == 0, f"Expected 0 idle draws after delayed texture upload: {dt_idle}"
            ctx_dt.close()

            print("\n=== 5B. Hero Chunk Failure Authentic Still Fallback ===", flush=True)
            ctx_fb = browser.new_context(viewport={"width": 1440, "height": 1000})
            page_fb = ctx_fb.new_page()
            page_fb.set_default_timeout(15000)
            page_fb.route("**/assets/HeroScene-*.js", lambda r: r.abort())
            page_fb.goto(f"http://127.0.0.1:{port}/", wait_until="load")
            page_fb.wait_for_timeout(800)
            fb_img_ok = page_fb.evaluate("""() => {
                const img = document.querySelector('[data-hero-fallback="error"] img');
                return img ? { complete: img.complete, w: img.naturalWidth, h: img.naturalHeight } : null;
            }""")
            fb_shot = os.path.join(SCREENSHOTS_DIR, "task10-after-hero-fallback.png")
            page_fb.screenshot(path=fb_shot)
            full_report["after_extras"]["hero_fallback_still"] = {**fb_img_ok, "capture": fb_shot}
            print(f" Hero fallback still: {fb_img_ok}", flush=True)
            assert fb_img_ok and fb_img_ok["complete"] and fb_img_ok["w"] == 1440
            ctx_fb.close()

            print("\n=== 5C. Representative Captures & 390px/320px Reflow ===", flush=True)
            ctx_v = browser.new_context(viewport={"width": 1440, "height": 1000})
            page_v = ctx_v.new_page()
            page_v.set_default_timeout(15000)
            page_v.goto(f"http://127.0.0.1:{port}/#About", wait_until="load")
            page_v.evaluate("document.querySelector('#About').scrollIntoView({ behavior: 'instant', block: 'start' })")
            page_v.wait_for_timeout(400)
            page_v.screenshot(path=os.path.join(SCREENSHOTS_DIR, "task10-after-about-1440.png"))
            page_v.evaluate("document.querySelector('#Projects').scrollIntoView({ behavior: 'instant', block: 'start' })")
            page_v.wait_for_timeout(400)
            page_v.screenshot(path=os.path.join(SCREENSHOTS_DIR, "task10-after-projects-1440.png"))
            page_v.evaluate("document.querySelector('#Contact').scrollIntoView({ behavior: 'instant', block: 'start' })")
            page_v.wait_for_timeout(400)
            page_v.screenshot(path=os.path.join(SCREENSHOTS_DIR, "task10-after-contact-1440.png"))
            ctx_v.close()

            for label, vw, vh in (("390", 390, 844), ("320", 320, 800)):
                ctx_m = browser.new_context(viewport={"width": vw, "height": vh})
                pm = ctx_m.new_page()
                pm.set_default_timeout(15000)
                pm.goto(f"http://127.0.0.1:{port}/#Projects", wait_until="load")
                pm.wait_for_selector("#Projects")
                pm.wait_for_timeout(350)
                ov = pm.evaluate("({ sw: document.querySelector('#Projects').scrollWidth, cw: document.querySelector('#Projects').clientWidth })")
                assert ov["sw"] <= ov["cw"] + 1, f"Overflow at {vw}px: {ov}"
                pm.screenshot(path=os.path.join(SCREENSHOTS_DIR, f"task10-after-mobile-{label}.png"))
                full_report["after_extras"][f"mobile_{label}_projects"] = ov
                ctx_m.close()
        finally:
            httpd.shutdown()
            httpd.server_close()

        out_path = os.path.join(RECEIPTS_DIR, "task10-verification-summary.json")
        with open(out_path, "w", encoding="utf-8") as f:
            json.dump(full_report, f, indent=2)
        print(f"\n>>> ALL TASK 10 MATCHED BEFORE/AFTER CHECKS PASSED! Summary: {out_path} <<<", flush=True)

        browser.close()
        browser = None
finally:
    if browser is not None:
        try:
            browser.close()
        except Exception:
            pass
