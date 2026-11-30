import argparse
import collections
import functools
import gzip
import hashlib
import http.server
import io
import json
import os
import statistics
import subprocess
import tempfile
import threading
import time
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright

REPO_DIR = Path(__file__).resolve().parent.parent
EXTERNAL_RECEIPTS_DIR = Path(
    os.environ.get(
        "ABOUT_RECEIPTS_DIR",
        r"C:\Users\Admin\Documents\Codex\2026-11-20\i-was-to-give-you-the\outputs\portfolio-about-redesign\receipts",
    )
)
SHOTS_DIR = EXTERNAL_RECEIPTS_DIR / "screenshots"
SHOTS_DIR.mkdir(parents=True, exist_ok=True)

INSTRUMENT_SCRIPT = """(() => {
    window.__t05 = { heroDraws: 0, globeDraws: 0, particleFrames: 0, particleArcs: 0 };
    function wrapGL(proto) {
        if (!proto || proto.__wrappedT05) return;
        proto.__wrappedT05 = true;
        for (const fn of ['drawElements', 'drawArrays', 'drawElementsInstanced', 'drawArraysInstanced']) {
            const orig = proto[fn];
            if (typeof orig !== 'function') continue;
            proto[fn] = function(...args) {
                const c = this.canvas;
                if (c && c.closest) {
                    if (c.closest('#Home')) window.__t05.heroDraws += 1;
                    else if (c.closest('#About')) window.__t05.globeDraws += 1;
                }
                return orig.apply(this, args);
            };
        }
    }
    if (window.WebGLRenderingContext) wrapGL(window.WebGLRenderingContext.prototype);
    if (window.WebGL2RenderingContext) wrapGL(window.WebGL2RenderingContext.prototype);
    if (window.CanvasRenderingContext2D && !CanvasRenderingContext2D.prototype.__wrappedT05) {
        CanvasRenderingContext2D.prototype.__wrappedT05 = true;
        const origClear = CanvasRenderingContext2D.prototype.clearRect;
        CanvasRenderingContext2D.prototype.clearRect = function(...args) {
            if (this.canvas && this.canvas.closest && this.canvas.closest('#Contact')) window.__t05.particleFrames += 1;
            return origClear.apply(this, args);
        };
        const origArc = CanvasRenderingContext2D.prototype.arc;
        CanvasRenderingContext2D.prototype.arc = function(...args) {
            if (this.canvas && this.canvas.closest && this.canvas.closest('#Contact')) window.__t05.particleArcs += 1;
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


def start_server(directory: Path):
    handler = functools.partial(QuietHandler, directory=str(directory))
    httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd, httpd.server_address[1]


def bright_pixel_count(png_bytes):
    im = Image.open(io.BytesIO(png_bytes)).convert("RGB")
    data = im.tobytes()
    return sum(1 for i in range(0, len(data), 3) if (data[i] + data[i + 1] + data[i + 2]) > 180)


def measure_activity(page, ms=1000):
    a = page.evaluate("({...window.__t05})")
    page.wait_for_timeout(ms)
    b = page.evaluate("({...window.__t05})")
    pf = b["particleFrames"] - a["particleFrames"]
    pa = b["particleArcs"] - a["particleArcs"]
    orbits = page.evaluate(
        "() => Array.from(document.querySelectorAll('#About .animate-orbit')).map(el => getComputedStyle(el).animationPlayState)"
    )
    return {
        "hero_draws": b["heroDraws"] - a["heroDraws"],
        "globe_draws": b["globeDraws"] - a["globeDraws"],
        "particle_frames": pf,
        "arcs_per_frame": round(pa / pf, 1) if pf > 0 else 0,
        "orbit_running": sum(1 for s in orbits if s == "running"),
        "orbit_paused": sum(1 for s in orbits if s == "paused"),
    }


def summarize_trace(trace_path: Path):
    evs = json.loads(trace_path.read_text(encoding="utf-8")).get("traceEvents", [])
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
    return {"path": str(trace_path), "events": len(evs), "bytes": trace_path.stat().st_size, "summary": out}


def dist_core_sizes(dist_dir: Path):
    out = []
    for p in sorted((dist_dir / "assets").glob("*")):
        if p.name.startswith(("index-", "HeroScene-")) and p.suffix in (".js", ".css"):
            data = p.read_bytes()
            out.append({
                "file": p.name,
                "raw_bytes": len(data),
                "gzip9_bytes": len(gzip.compress(data, compresslevel=9)),
                "sha256": hashlib.sha256(data).hexdigest(),
            })
    return out


def run_real_react_copy_unmount_harness(browser):
    """Mounts real CopyEmailButton via React 19 createRoot + StrictMode and tests genuine React unmount cleanup."""
    with tempfile.TemporaryDirectory(prefix="t05-react-harness-") as tmp:
        tmp_path = Path(tmp)
        entry = tmp_path / "harness.jsx"
        bundle = tmp_path / "harness.bundle.js"
        html = tmp_path / "index.html"
        comp_path = str(REPO_DIR / "src" / "components" / "CopyEmailButton.jsx").replace("\\", "/")

        entry.write_text(
            f"""
import React, {{ StrictMode, useState }} from "react";
import {{ createRoot }} from "react-dom/client";
import CopyEmailButton from "{comp_path}";

function Harness() {{
  const [mounted, setMounted] = useState(true);
  return (
    <div>
      <button type="button" data-testid="toggle-mount" onClick={{() => setMounted((m) => !m)}}>
        {{mounted ? "Unmount" : "Mount"}}
      </button>
      {{mounted ? <CopyEmailButton className="about-copy-btn" /> : null}}
    </div>
  );
}}

const root = createRoot(document.getElementById("root"));
window.__unmountRoot = () => root.unmount();
root.render(
  <StrictMode>
    <Harness />
  </StrictMode>
);
""",
            encoding="utf-8",
        )

        # Bundle using esbuild already installed via vite in node_modules
        esbuild_cmd = [
            "node",
            "-e",
            f"""
const esbuild = require({json.dumps(str(REPO_DIR / "node_modules" / "esbuild"))});
esbuild.buildSync({{
  entryPoints: [{json.dumps(str(entry))}],
  outfile: {json.dumps(str(bundle))},
  bundle: true,
  format: "iife",
  jsx: "automatic",
  nodePaths: [{json.dumps(str(REPO_DIR / "node_modules"))}],
}});
""",
        ]
        subprocess.run(esbuild_cmd, check=True, cwd=str(REPO_DIR))

        assets_dir = tmp_path / "assets"
        assets_dir.mkdir(exist_ok=True)
        for svg_name in ("copy.svg", "copy-done.svg"):
            (assets_dir / svg_name).write_bytes((REPO_DIR / "public" / "assets" / svg_name).read_bytes())

        html.write_text(
            '<!doctype html><html><head><link rel="icon" href="data:,"></head><body><div id="root"></div><script src="/harness.bundle.js"></script></body></html>',
            encoding="utf-8",
        )

        httpd, port = start_server(tmp_path)
        try:
            ctx = browser.new_context(viewport={"width": 800, "height": 600})
            pg = ctx.new_page()
            pg.set_default_timeout(15000)
            console_errors = []
            page_errors = []
            pg.on("console", lambda m: console_errors.append(m.text) if m.type == "error" else None)
            pg.on("pageerror", lambda e: page_errors.append(str(e)))
            pg.add_init_script(
                """(() => {
                    window.__timers = { set: [], cleared: [] };
                    const origSet = window.setTimeout.bind(window);
                    const origClear = window.clearTimeout.bind(window);
                    window.setTimeout = (fn, ms, ...rest) => {
                        const id = origSet(fn, ms, ...rest);
                        window.__timers.set.push({ id, ms });
                        return id;
                    };
                    window.clearTimeout = (id) => {
                        window.__timers.cleared.push(id);
                        return origClear(id);
                    };
                    window.__clipMode = 'resolve';
                    window.__pending = [];
                    window.__payloads = [];
                    Object.defineProperty(navigator, 'clipboard', {
                        configurable: true,
                        value: {
                            writeText: (txt) => {
                                window.__payloads.push(txt);
                                if (window.__clipMode === 'resolve') return Promise.resolve();
                                if (window.__clipMode === 'reject') return Promise.reject(new Error('denied'));
                                return new Promise((resolve, reject) => window.__pending.push({ resolve, reject }));
                            },
                        },
                    });
                })();"""
            )
            pg.goto(f"http://127.0.0.1:{port}/", wait_until="load")
            pg.wait_for_selector(".about-copy-btn")

            # Case 1 (StrictMode active + real conditional unmount while 2500ms success-reset timer is active)
            pg.locator(".about-copy-btn").click()
            pg.wait_for_timeout(80)
            assert pg.locator(".about-copy-btn").get_attribute("data-copy-status") == "copied"
            t_before = pg.evaluate("window.__timers.set.filter(t => t.ms === 2500).map(t => t.id)")
            assert len(t_before) >= 1, f"Expected 2500ms reset timer, got {t_before}"
            reset_timer_id = t_before[-1]

            # Trigger genuine React conditional unmount -> runs useEffect cleanup
            pg.locator("[data-testid='toggle-mount']").click()
            pg.wait_for_timeout(80)
            assert pg.locator(".about-copy-btn").count() == 0
            cleared = pg.evaluate("window.__timers.cleared")
            assert reset_timer_id in cleared, f"Real React unmount did NOT clear timer {reset_timer_id}: {cleared}"

            # Case 2: Remount, click with pending clipboard promise, then real root.unmount(), then settle promise
            pg.locator("[data-testid='toggle-mount']").click()
            pg.wait_for_selector(".about-copy-btn")
            pg.evaluate("window.__clipMode = 'pending';")
            pg.locator(".about-copy-btn").click()
            pg.wait_for_timeout(60)
            set_count_before_unmount = pg.evaluate("window.__timers.set.filter(t => t.ms === 2500).length")
            pg.evaluate("window.__unmountRoot();")
            pg.wait_for_timeout(60)
            assert pg.locator(".about-copy-btn").count() == 0
            # Settle the pending clipboard promise AFTER real React root.unmount()
            pg.evaluate("window.__pending[0].resolve();")
            pg.wait_for_timeout(100)
            set_count_after_settle = pg.evaluate("window.__timers.set.filter(t => t.ms === 2500).length")
            assert set_count_after_settle == set_count_before_unmount, (
                f"Post-unmount clipboard resolution scheduled a new timer: {set_count_before_unmount} -> {set_count_after_settle}"
            )
            assert not console_errors and not page_errors, f"Errors: console={console_errors}, page={page_errors}"
            payloads = pg.evaluate("window.__payloads")
            assert all(x == "BradJohn70@gmail.com" for x in payloads)
            ctx.close()
            return {
                "strict_mode_mounted_copy_ok": True,
                "conditional_unmount_cleared_timer_id": reset_timer_id,
                "root_unmount_blocked_post_unmount_timer": True,
                "console_errors": 0,
                "page_errors": 0,
            }
        finally:
            httpd.shutdown()
            httpd.server_close()


def run_matched_perf(browser, label, dist_dir: Path, is_after: bool):
    httpd, port = start_server(dist_dir)
    base_url = f"http://127.0.0.1:{port}"
    print(f"\n=== [{label.upper()}] Matched Perf ({dist_dir}) ===", flush=True)
    res = {
        "dist_core": dist_core_sizes(dist_dir),
        "root_cold": [],
        "about_cold": [],
        "activity_windows": {},
        "about_interactions": {},
        "projects_switches": {},
        "trace_4x": None,
    }
    try:
        # 1. Root (/) and Direct /#About cold transfer (2 runs each)
        for route_key, url_path in [("root_cold", "/"), ("about_cold", "/#About")]:
            for _ in range(2):
                ctx = browser.new_context(viewport={"width": 1440, "height": 1000})
                pg = ctx.new_page()
                pg.set_default_timeout(15000)
                pg.add_init_script(VITALS_INIT_SCRIPT)
                pg.goto(f"{base_url}{url_path}", wait_until="load")
                pg.wait_for_selector("#About")
                pg.wait_for_timeout(1800)
                m = pg.evaluate(
                    """() => {
                        const rs = performance.getEntriesByType('resource');
                        const nav = performance.getEntriesByType('navigation')[0];
                        const sum = (a) => a.reduce((acc, r) => acc + (r.transferSize || 0), 0);
                        return {
                            scrollY: Math.round(window.scrollY),
                            fcp_ms: window.__vitals.fcp,
                            lcp_ms: window.__vitals.lcp,
                            cls: Number(window.__vitals.cls.toFixed(5)),
                            entry_js_B: sum(rs.filter(r => r.name.includes('/assets/index-') && r.name.endsWith('.js'))),
                            entry_css_B: sum(rs.filter(r => r.name.includes('/assets/index-') && r.name.endsWith('.css'))),
                            hero_chunk_count: rs.filter(r => r.name.includes('/assets/HeroScene-')).length,
                            glb_count: rs.filter(r => r.name.endsWith('.glb')).length,
                            coding_pov_B: sum(rs.filter(r => r.name.includes('coding-pov'))),
                            total_transfer_B: sum(rs) + (nav ? nav.transferSize : 0),
                            resource_count: rs.length,
                        };
                    }"""
                )
                res[route_key].append(m)
                ctx.close()
            print(f"  [{label}] {route_key}[0]: {res[route_key][0]}", flush=True)

        # 2. Activity windows (1000ms)
        ctx = browser.new_context(viewport={"width": 1440, "height": 1000})
        pg = ctx.new_page()
        pg.set_default_timeout(15000)
        pg.add_init_script(INSTRUMENT_SCRIPT)
        pg.goto(f"{base_url}/", wait_until="load")
        pg.wait_for_selector("#Home canvas")
        pg.wait_for_timeout(700)
        res["activity_windows"]["at_home"] = measure_activity(pg, 1000)
        pg.evaluate("document.querySelector('#About').scrollIntoView({ behavior: 'instant', block: 'start' })")
        pg.wait_for_timeout(600)
        res["activity_windows"]["at_about"] = measure_activity(pg, 1000)
        pg.evaluate("document.querySelector('#Projects').scrollIntoView({ behavior: 'instant', block: 'start' })")
        pg.wait_for_timeout(600)
        res["activity_windows"]["at_projects"] = measure_activity(pg, 1000)
        pg.evaluate("document.querySelector('#Contact').scrollIntoView({ behavior: 'instant', block: 'start' })")
        pg.wait_for_timeout(600)
        res["activity_windows"]["at_contact"] = measure_activity(pg, 1000)
        pg.evaluate("document.querySelector('#About').scrollIntoView({ behavior: 'instant', block: 'start' })")
        pg.wait_for_timeout(600)
        res["activity_windows"]["return_to_about"] = measure_activity(pg, 1000)
        ctx.close()
        print(f"  [{label}] Activity: {res['activity_windows']}", flush=True)

        # 3. Corrected IN-VIEWPORT trusted About interactions (1x & 4x CPU)
        for cpu in (1, 4):
            ctx_i = browser.new_context(
                viewport={"width": 1440, "height": 1000},
                permissions=["clipboard-read", "clipboard-write"],
            )
            pg = ctx_i.new_page()
            pg.set_default_timeout(15000)
            pg.add_init_script(INSTRUMENT_SCRIPT)
            pg.add_init_script(VITALS_INIT_SCRIPT)
            cdp = ctx_i.new_cdp_session(pg)
            pg.goto(f"{base_url}/", wait_until="load")
            pg.wait_for_selector("#About canvas")
            pg.evaluate("document.querySelector('#About').scrollIntoView({ behavior: 'instant', block: 'start' })")
            pg.wait_for_timeout(500)
            if cpu > 1:
                cdp.send("Emulation.setCPUThrottlingRate", {"rate": cpu})

            pg.evaluate(
                """() => {
                    window.__ix = { events: [], longTasks: [] };
                    new PerformanceObserver((list) => {
                        for (const e of list.getEntries()) {
                            if (['pointerdown', 'pointerup', 'click', 'keydown'].includes(e.name)) {
                                window.__ix.events.push({
                                    name: e.name,
                                    duration: Number(e.duration.toFixed(1)),
                                });
                            }
                        }
                    }).observe({ type: 'event', durationThreshold: 0, buffered: false });
                    new PerformanceObserver((list) => {
                        for (const e of list.getEntries()) window.__ix.longTasks.push(Math.round(e.duration));
                    }).observe({ type: 'longtask', buffered: false });
                }"""
            )

            # A. Explicitly scroll Card into center of viewport and assert in-viewport + real drag movement
            card_sel = "#About [data-note-id='scope']" if is_after else "#About .grid-2 div.cursor-grab"
            pg.evaluate(f"document.querySelector({json.dumps(card_sel)}).scrollIntoView({{ behavior: 'instant', block: 'center' }})")
            pg.wait_for_timeout(200)
            card = pg.locator(card_sel).first
            cb = card.bounding_box()
            assert 0 <= cb["y"] and cb["y"] + cb["height"] <= 1000, f"[{label}] Card not in viewport: {cb}"
            pg.mouse.move(cb["x"] + cb["width"] / 2, cb["y"] + cb["height"] / 2)
            pg.mouse.down()
            pg.mouse.move(cb["x"] + cb["width"] / 2 + 50, cb["y"] + cb["height"] / 2 - 20, steps=6)
            pg.mouse.up()
            pg.wait_for_timeout(250)
            ca = card.bounding_box()
            card_dx = round(ca["x"] - cb["x"], 1)
            card_dy = round(ca["y"] - cb["y"], 1)
            assert abs(card_dx) > 5 or abs(card_dy) > 5, f"[{label}] Card did not move in-viewport: dx={card_dx}, dy={card_dy}"

            # B. Explicitly scroll Globe into center of viewport and assert in-viewport + real WebGL draws
            pg.evaluate("document.querySelector('#About canvas').scrollIntoView({ behavior: 'instant', block: 'center' })")
            pg.wait_for_timeout(250)
            gb = pg.locator("#About canvas").bounding_box()
            assert 0 <= gb["y"] and gb["y"] + gb["height"] <= 1000, f"[{label}] Globe not in viewport: {gb}"
            gd_before = pg.evaluate("window.__t05.globeDraws")
            pg.mouse.move(gb["x"] + gb["width"] * 0.4, gb["y"] + gb["height"] * 0.4)
            pg.mouse.down()
            pg.mouse.move(gb["x"] + gb["width"] * 0.65, gb["y"] + gb["height"] * 0.4, steps=6)
            pg.mouse.up()
            pg.wait_for_timeout(300)
            gd_delta = pg.evaluate("window.__t05.globeDraws") - gd_before
            assert gd_delta > 0, f"[{label}] Globe draws == 0 during in-viewport drag!"

            # C. Scroll Copy button into view and click (assert copied state)
            btn_sel = "#About .about-copy-btn" if is_after else "#About button"
            pg.evaluate(f"document.querySelector({json.dumps(btn_sel)}).scrollIntoView({{ behavior: 'instant', block: 'center' }})")
            pg.wait_for_timeout(150)
            pg.locator(btn_sel).first.click()
            pg.wait_for_timeout(150)
            copied_lbl = pg.locator(btn_sel).first.inner_text().strip()

            obs = pg.evaluate("({ ix: window.__ix, cls: Number(window.__vitals.cls.toFixed(5)) })")
            durs = [e["duration"] for e in obs["ix"]["events"]]
            res["about_interactions"][f"{cpu}x_cpu"] = {
                "card_drag_delta_px": {"dx": card_dx, "dy": card_dy},
                "globe_draws_during_drag": gd_delta,
                "copy_label_after_click": copied_lbl,
                "event_count": len(durs),
                "event_median_ms": round(statistics.median(durs), 1) if durs else None,
                "event_max_ms": max(durs) if durs else None,
                "long_tasks_ms": obs["ix"]["longTasks"],
                "cls": obs["cls"],
            }
            ctx_i.close()
        print(f"  [{label}] About interactions: {res['about_interactions']}", flush=True)

        # 4. Representative #Projects gallery switch (1x & 4x CPU) + 4x DevTools Trace
        for cpu in (1, 4):
            ctx_p = browser.new_context(viewport={"width": 1440, "height": 1000})
            pg = ctx_p.new_page()
            pg.set_default_timeout(15000)
            cdp = ctx_p.new_cdp_session(pg)
            pg.goto(f"{base_url}/#Projects", wait_until="load")
            pg.wait_for_selector("#Projects")
            pg.evaluate("document.querySelector('#Projects').scrollIntoView({ behavior: 'instant', block: 'start' })")
            pg.wait_for_timeout(350)
            if cpu > 1:
                cdp.send("Emulation.setCPUThrottlingRate", {"rate": cpu})

            trace_path = EXTERNAL_RECEIPTS_DIR / f"task05-{label}-4x-trace.json"
            if cpu == 4:
                browser.start_tracing(
                    page=pg,
                    path=str(trace_path),
                    categories=["devtools.timeline", "disabled-by-default-devtools.timeline", "v8.execute"],
                )

            pg.evaluate(
                """() => {
                    window.__sw = { et: [], longTasks: [] };
                    new PerformanceObserver((list) => {
                        for (const e of list.getEntries()) if (e.name === 'click') window.__sw.et.push(Number(e.duration.toFixed(1)));
                    }).observe({ type: 'event', durationThreshold: 0, buffered: false });
                    new PerformanceObserver((list) => {
                        for (const e of list.getEntries()) window.__sw.longTasks.push(Math.round(e.duration));
                    }).observe({ type: 'longtask', buffered: false });
                }"""
            )
            for pid in (2, 3, 4, 5, 1):
                pg.locator(f"#project-trigger-{pid}").click()
                pg.wait_for_function(
                    f"() => document.querySelector('#project-panel-{pid}').closest('.projects-gallery-item').getBoundingClientRect().width > 500",
                    timeout=5000,
                )
                pg.wait_for_timeout(120)

            if cpu == 4:
                browser.stop_tracing()
                res["trace_4x"] = summarize_trace(trace_path)
                assert res["trace_4x"]["events"] > 100, f"Empty trace: {res['trace_4x']}"

            sw = pg.evaluate("window.__sw")
            res["projects_switches"][f"{cpu}x_cpu"] = {
                "switches": len(sw["et"]),
                "et_median_ms": round(statistics.median(sw["et"]), 1) if sw["et"] else None,
                "et_max_ms": max(sw["et"]) if sw["et"] else None,
                "long_tasks_ms": sw["longTasks"],
            }
            ctx_p.close()
        print(f"  [{label}] Projects switches: {res['projects_switches']}", flush=True)
    finally:
        httpd.shutdown()
        httpd.server_close()
    return res


def run_consolidated_matrix_after(browser, dist_dir: Path):
    httpd, port = start_server(dist_dir)
    base_url = f"http://127.0.0.1:{port}"
    out = {"viewports": {}, "smoke": {}, "visibility_and_reduced": {}}
    try:
        # 1. 4-viewport matrix + CSS-clipped overflow check + screenshots
        for label, vw, vh in [("1440x1000", 1440, 1000), ("1024x768", 1024, 768), ("390x844", 390, 844), ("320x800", 320, 800)]:
            ctx = browser.new_context(viewport={"width": vw, "height": vh})
            pg = ctx.new_page()
            pg.set_default_timeout(15000)
            errs = []
            pg.on("pageerror", lambda e: errs.append(str(e)))
            pg.goto(f"{base_url}/#About", wait_until="load")
            pg.wait_for_selector("#About canvas")
            pg.wait_for_timeout(600)
            pg.screenshot(path=str(SHOTS_DIR / f"task05-about-{label}.png"))
            if label == "1440x1000":
                # Also export compact portable WebP preview for docs/assets/
                png_bytes = pg.screenshot()
                im = Image.open(io.BytesIO(png_bytes)).convert("RGB")
                im.save(str(REPO_DIR / "docs" / "assets" / "about-fieldbook-preview.webp"), format="WEBP", quality=84, method=6)

            m = pg.evaluate(
                """() => {
                    const about = document.querySelector('#About');
                    const nav = document.querySelector('div.fixed.top-0');
                    const h2 = about.querySelector('#about-heading');
                    const clipped = [];
                    for (const el of [about, ...about.querySelectorAll('.about-panel, .about-contact-strip, .about-workbench-playfield, .about-orbit-stage')]) {
                        if (el.scrollWidth > el.clientWidth + 1) {
                            clipped.push({ cls: el.className, sw: el.scrollWidth, cw: el.clientWidth });
                        }
                    }
                    const img = about.querySelector('picture img');
                    return {
                        scrollY: Math.round(window.scrollY),
                        h2ClearOfNavPx: Math.round(h2.getBoundingClientRect().top - nav.getBoundingClientRect().bottom),
                        h2Count: about.querySelectorAll('h2').length,
                        h3Count: about.querySelectorAll('h3').length,
                        mainCount: document.querySelectorAll('main').length,
                        docOverflow: document.documentElement.scrollWidth > document.documentElement.clientWidth,
                        clippedContainers: clipped,
                        canvasCount: about.querySelectorAll('canvas').length,
                        noteCount: about.querySelectorAll('[data-note-id]').length,
                        orbitIconCount: about.querySelectorAll('.animate-orbit').length,
                        codingPovLoaded: Boolean(img && img.complete && img.naturalWidth > 0),
                    };
                }"""
            )
            assert not errs, f"Page errors at {label}: {errs}"
            assert m["h2ClearOfNavPx"] > 0 and m["h2Count"] == 1 and not m["docOverflow"], f"Layout fail {label}: {m}"
            assert len(m["clippedContainers"]) == 0, f"CSS-clipped container overflow at {label}: {m['clippedContainers']}"
            assert m["canvasCount"] == 1 and m["noteCount"] == 4 and m["orbitIconCount"] == 20 and m["codingPovLoaded"]
            out["viewports"][label] = m
            ctx.close()

        # 2. Whole-page smoke: #Home, #Projects, #Contact typing (NO submit!), Footer 4 links, mobile nav close
        ctx = browser.new_context(viewport={"width": 1440, "height": 1000})
        pg = ctx.new_page()
        pg.set_default_timeout(15000)
        posts = []
        pg.on("request", lambda req: posts.append(req.url) if req.method == "POST" else None)
        pg.goto(f"{base_url}/", wait_until="load")
        pg.wait_for_selector("#Home canvas")
        pg.locator("#project-trigger-2").click()
        pg.wait_for_timeout(200)
        proj_expanded = pg.locator("#project-trigger-2").get_attribute("aria-expanded")
        pg.locator("#Contact input[name='name']").fill("Test Visitor")
        pg.locator("#Contact input[name='email']").fill("visitor@example.com")
        pg.locator("#Contact textarea[name='message']").fill("Typing smoke check only - not submitted.")
        contact_vals = pg.evaluate(
            "({ n: document.querySelector('#Contact input[name=name]').value, e: document.querySelector('#Contact input[name=email]').value })"
        )
        footer_links = pg.evaluate(
            """() => {
                const secs = document.querySelectorAll('section');
                return Array.from(secs[secs.length - 1].querySelectorAll('a')).map(a => ({ name: a.getAttribute('aria-label'), href: a.getAttribute('href') }));
            }"""
        )
        assert proj_expanded == "true" and contact_vals["n"] == "Test Visitor" and len(posts) == 0
        assert len(footer_links) == 4
        out["smoke"] = {
            "home_canvas": True,
            "projects_switch_expanded": True,
            "contact_typing_without_submit": True,
            "post_requests": len(posts),
            "footer_links": footer_links,
        }
        ctx.close()

        # 3. Synthetic visibilitychange pause/resume + delayed-texture reduced motion
        ctx_v = browser.new_context(viewport={"width": 1440, "height": 1000})
        pg = ctx_v.new_page()
        pg.set_default_timeout(15000)
        pg.add_init_script(INSTRUMENT_SCRIPT)
        pg.goto(f"{base_url}/#About", wait_until="load")
        pg.wait_for_selector("#About canvas")
        pg.wait_for_timeout(500)
        active = measure_activity(pg, 700)
        pg.evaluate(
            """() => {
                Object.defineProperty(document, 'hidden', { configurable: true, get: () => true });
                Object.defineProperty(document, 'visibilityState', { configurable: true, get: () => 'hidden' });
                document.dispatchEvent(new Event('visibilitychange'));
            }"""
        )
        pg.wait_for_timeout(150)
        hidden = measure_activity(pg, 700)
        pg.evaluate(
            """() => {
                Object.defineProperty(document, 'hidden', { configurable: true, get: () => false });
                Object.defineProperty(document, 'visibilityState', { configurable: true, get: () => 'visible' });
                document.dispatchEvent(new Event('visibilitychange'));
            }"""
        )
        pg.wait_for_timeout(200)
        resumed = measure_activity(pg, 700)
        assert active["globe_draws"] > 15 and hidden["globe_draws"] == 0 and hidden["orbit_paused"] == 20
        assert resumed["globe_draws"] > 15 and resumed["orbit_running"] == 20
        ctx_v.close()

        ctx_rm = browser.new_context(viewport={"width": 1440, "height": 1000}, reduced_motion="reduce")
        prm = ctx_rm.new_page()
        prm.set_default_timeout(15000)
        prm.add_init_script(INSTRUMENT_SCRIPT)
        prm.add_init_script(DELAYED_COBE_IMAGE_SCRIPT)
        prm.goto(f"{base_url}/#About", wait_until="load")
        prm.wait_for_selector("#About canvas")
        prm.wait_for_timeout(900)
        rm_idle = measure_activity(prm, 800)
        rm_px = bright_pixel_count(prm.locator("#About canvas").screenshot())
        assert rm_px > 5000 and rm_idle["globe_draws"] == 0 and rm_idle["orbit_paused"] == 20
        ctx_rm.close()

        out["visibility_and_reduced"] = {
            "visibility_active_globe": active["globe_draws"],
            "visibility_hidden_globe": hidden["globe_draws"],
            "visibility_resumed_globe": resumed["globe_draws"],
            "delayed_reduced_globe_bright_px": rm_px,
            "delayed_reduced_idle_draws": rm_idle["globe_draws"],
        }
    finally:
        httpd.shutdown()
        httpd.server_close()
    return out


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--before-dist", required=True)
    parser.add_argument("--after-dist", default=str(REPO_DIR / "dist"))
    args = parser.parse_args()

    t0 = time.time()
    launch_args = ["--use-gl=angle", "--use-angle=d3d11"]
    report = {"conditions": {"launch_args": launch_args}}
    browser = None
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True, args=launch_args)
            report["conditions"]["browser"] = f"Chromium {browser.version}"
            report["conditions"]["server"] = "127.0.0.1 ThreadingHTTPServer (uncompressed loopback HTTP)"

            print("[task05] Running real React CopyEmailButton mount/unmount/StrictMode harness...", flush=True)
            report["react_copy_unmount"] = run_real_react_copy_unmount_harness(browser)
            print(f"[task05] Real React unmount: {report['react_copy_unmount']}", flush=True)

            print("[task05] Running consolidated 4-viewport matrix + smoke + visibility/reduced checks...", flush=True)
            report["matrix_and_smoke"] = run_consolidated_matrix_after(browser, Path(args.after_dist))

            report["matched_before_b87cf00"] = run_matched_perf(browser, "before", Path(args.before_dist), is_after=False)
            report["matched_after_current"] = run_matched_perf(browser, "after", Path(args.after_dist), is_after=True)

            browser.close()
            browser = None
    finally:
        if browser is not None:
            try:
                browser.close()
            except Exception:
                pass

    report["elapsed_s"] = round(time.time() - t0, 1)
    out_path = EXTERNAL_RECEIPTS_DIR / "task05-verification-summary.json"
    out_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"\n>>> TASK05_VERIFICATION_OK in {report['elapsed_s']}s! Summary: {out_path} <<<", flush=True)


if __name__ == "__main__":
    main()
