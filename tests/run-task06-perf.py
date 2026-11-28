import functools
import http.server
import json
import os
import statistics
import sys
import threading
from playwright.sync_api import sync_playwright

EXTERNAL_KIT_DIR = os.environ.get(
    "EXTERNAL_KIT_DIR",
    r"C:\Users\Admin\Documents\Codex\2026-11-20\i-was-to-give-you-the\outputs\portfolio-projects-redesign",
)
RECEIPTS_DIR = os.path.join(EXTERNAL_KIT_DIR, "receipts")
os.makedirs(RECEIPTS_DIR, exist_ok=True)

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


handler = functools.partial(QuietHandler, directory=DIST_DIR)
httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
PORT = httpd.server_address[1]
threading.Thread(target=httpd.serve_forever, daemon=True).start()
print(f"[PERF] Threaded loopback server serving {DIST_DIR} on http://127.0.0.1:{PORT}", flush=True)

report = {"conditions": {}, "cold_loads": [], "switches": {}, "trace": {}}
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
        }

        # -----------------------------------------------------------------
        # 1. THREE COLD LAB LOADS (LCP, CLS, Actual Transfer Breakdown)
        # -----------------------------------------------------------------
        print("\n=== 1. Three Cold Lab Loads (1440x1000) ===", flush=True)
        for run_idx in range(1, 4):
            ctx = browser.new_context(viewport={"width": 1440, "height": 1000})
            page = ctx.new_page()
            page.set_default_timeout(15000)
            page.add_init_script("""(() => {
                window.__metrics = { lcp: null, cls: 0, fcp: null };
                new PerformanceObserver((list) => {
                    const entries = list.getEntries();
                    if (entries.length) {
                        const last = entries[entries.length - 1];
                        window.__metrics.lcp = Number(last.startTime.toFixed(1));
                    }
                }).observe({ type: 'largest-contentful-paint', buffered: true });
                new PerformanceObserver((list) => {
                    for (const e of list.getEntries()) {
                        if (!e.hadRecentInput) window.__metrics.cls += e.value;
                    }
                }).observe({ type: 'layout-shift', buffered: true });
                new PerformanceObserver((list) => {
                    for (const e of list.getEntries()) {
                        if (e.name === 'first-contentful-paint') window.__metrics.fcp = Number(e.startTime.toFixed(1));
                    }
                }).observe({ type: 'paint', buffered: true });
            })();""")
            page.goto(f"http://127.0.0.1:{PORT}/", wait_until="load")
            page.wait_for_timeout(2200)

            data = page.evaluate("""() => {
                const resources = performance.getEntriesByType('resource').map(r => ({
                    name: r.name.replace(/^https?:\\/\\/[^/]+/, ''),
                    transferSize: r.transferSize,
                    encodedBodySize: r.encodedBodySize,
                    decodedBodySize: r.decodedBodySize,
                }));
                const nav = performance.getEntriesByType('navigation')[0];
                const sum = (arr, k) => arr.reduce((a, b) => a + (b[k] || 0), 0);
                const js = resources.filter(r => r.name.endsWith('.js'));
                const css = resources.filter(r => r.name.endsWith('.css'));
                const projImgs = resources.filter(r => r.name.includes('/assets/projects/'));
                const glb = resources.filter(r => r.name.endsWith('.glb'));
                return {
                    lcp_ms: window.__metrics.lcp,
                    cls: Number(window.__metrics.cls.toFixed(5)),
                    fcp_ms: window.__metrics.fcp,
                    ttfb_ms: nav ? Number(nav.responseStart.toFixed(1)) : null,
                    transfer: {
                        total_transfer_B: sum(resources, 'transferSize') + (nav ? nav.transferSize : 0),
                        total_decoded_B: sum(resources, 'decodedBodySize') + (nav ? nav.decodedBodySize : 0),
                        js_transfer_B: sum(js, 'transferSize'),
                        js_decoded_B: sum(js, 'decodedBodySize'),
                        css_transfer_B: sum(css, 'transferSize'),
                        css_decoded_B: sum(css, 'decodedBodySize'),
                        project_images_transfer_B: sum(projImgs, 'transferSize'),
                        project_images_encoded_B: sum(projImgs, 'encodedBodySize'),
                        project_images_count: projImgs.length,
                        glb_transfer_B: sum(glb, 'transferSize'),
                    },
                };
            }""")
            report["cold_loads"].append(data)
            print(f" Run {run_idx}: LCP={data['lcp_ms']}ms, CLS={data['cls']}, FCP={data['fcp_ms']}ms, JS_transfer={data['transfer']['js_transfer_B']}B, projImgs={data['transfer']['project_images_count']} ({data['transfer']['project_images_transfer_B']}B)", flush=True)
            ctx.close()

        lcps = [r["lcp_ms"] for r in report["cold_loads"] if r["lcp_ms"] is not None]
        clss = [r["cls"] for r in report["cold_loads"]]
        report["median_lcp_ms"] = statistics.median(lcps) if lcps else None
        report["median_cls"] = statistics.median(clss)
        print(f" Median LCP={report['median_lcp_ms']}ms, Median CLS={report['median_cls']}", flush=True)

        # -----------------------------------------------------------------
        # 2. PANEL SWITCH TIMING: Normal (1x) vs 4x CPU Throttling + DevTools Trace
        # -----------------------------------------------------------------
        for cpu_rate in (1, 4):
            label = f"{cpu_rate}x_cpu"
            print(f"\n=== 2. Panel Switch Sequence ({label}) ===", flush=True)
            ctx = browser.new_context(viewport={"width": 1440, "height": 1000})
            page = ctx.new_page()
            page.set_default_timeout(15000)
            cdp = ctx.new_cdp_session(page)
            page.goto(f"http://127.0.0.1:{PORT}/#Projects", wait_until="load")
            page.wait_for_selector("#Projects")
            page.wait_for_timeout(400)

            cdp.send("Emulation.setCPUThrottlingRate", {"rate": cpu_rate})

            # Start DevTools trace on 4x CPU run using Playwright's native Chromium tracing API
            trace_path = os.path.join(RECEIPTS_DIR, "task06-trace.json")
            if cpu_rate == 4:
                browser.start_tracing(
                    page=page,
                    path=trace_path,
                    screenshots=False,
                    categories=["devtools.timeline", "blink.user_timing", "disabled-by-default-devtools.timeline"],
                )

            page.evaluate("""() => {
                window.__longTasks = [];
                window.__clsDuringSwitch = 0;
                new PerformanceObserver((list) => {
                    for (const e of list.getEntries()) {
                        window.__longTasks.push({ start: Math.round(e.startTime), duration: Math.round(e.duration) });
                    }
                }).observe({ type: 'longtask', buffered: false });
                new PerformanceObserver((list) => {
                    for (const e of list.getEntries()) {
                        if (!e.hadRecentInput) window.__clsDuringSwitch += e.value;
                    }
                }).observe({ type: 'layout-shift', buffered: false });
            }""")

            timings = []
            for target_id in (2, 3, 4, 5, 1):
                t_ms = page.evaluate(f"""() => new Promise(resolve => {{
                    const t0 = performance.now();
                    document.querySelector('#project-trigger-{target_id}').click();
                    requestAnimationFrame(() => {{
                        resolve(Number((performance.now() - t0).toFixed(1)));
                    }});
                }})""")
                timings.append({"target": target_id, "click_to_raf_ms": t_ms})
                page.wait_for_timeout(420)

            obs = page.evaluate("""() => ({
                longTasks: window.__longTasks,
                clsDuringSwitch: Number(window.__clsDuringSwitch.toFixed(5)),
            })""")

            if cpu_rate == 4:
                browser.stop_tracing()
                with open(trace_path, "r", encoding="utf-8") as tf:
                    trace_data = json.load(tf)
                trace_events = trace_data.get("traceEvents", [])
                layout_events = sum(1 for e in trace_events if e.get("name") == "Layout")
                recalc_events = sum(1 for e in trace_events if e.get("name") == "UpdateLayoutTree")
                report["trace"] = {
                    "path": trace_path,
                    "event_count": len(trace_events),
                    "file_bytes": os.path.getsize(trace_path),
                    "layout_events": layout_events,
                    "recalc_style_events": recalc_events,
                    "cpu_throttling_rate": 4,
                }
                assert len(trace_events) > 0, "DevTools trace was unexpectedly empty!"
                print(f" Saved nonempty DevTools trace: {trace_path} ({len(trace_events)} events, {os.path.getsize(trace_path)} bytes, Layout={layout_events}, UpdateLayoutTree={recalc_events})", flush=True)

            cdp.send("Emulation.setCPUThrottlingRate", {"rate": 1})
            report["switches"][label] = {
                "timings": timings,
                "median_click_to_raf_ms": statistics.median([x["click_to_raf_ms"] for x in timings]),
                "max_click_to_raf_ms": max(x["click_to_raf_ms"] for x in timings),
                "long_tasks": obs["longTasks"],
                "cls_during_switch": obs["clsDuringSwitch"],
            }
            print(f" [{label}] timings={timings}, longTasks={obs['longTasks']}, cls={obs['clsDuringSwitch']}", flush=True)
            ctx.close()

        summary_path = os.path.join(RECEIPTS_DIR, "task06-perf-summary.json")
        with open(summary_path, "w", encoding="utf-8") as sf:
            json.dump(report, sf, indent=2)
        print(f"\n[PERF] Summary written to {summary_path}", flush=True)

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

print("\n>>> TASK 06 PERFORMANCE & TRACE VERIFICATION COMPLETE! <<<", flush=True)
