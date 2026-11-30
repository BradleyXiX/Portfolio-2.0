import collections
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


def install_switch_observers(page):
    """Install browser-side Event Timing, Layout Shift, Long Task, and per-switch hooks."""
    page.evaluate("""() => {
        window.__obs = {
            eventTimings: [],
            longTasks: [],
            clsNoRecentInput: 0,
            clsWithRecentInput: 0,
            lastSwitch: null,
        };
        try {
            new PerformanceObserver((list) => {
                for (const e of list.getEntries()) {
                    if (e.name === 'click' || e.name === 'keydown') {
                        window.__obs.eventTimings.push({
                            name: e.name,
                            startTime: Number(e.startTime.toFixed(2)),
                            inputDelayMs: Number((e.processingStart - e.startTime).toFixed(2)),
                            processingMs: Number((e.processingEnd - e.processingStart).toFixed(2)),
                            durationMs: Number(e.duration.toFixed(2)),
                            targetId: e.target ? (e.target.id || e.target.closest('button')?.id || '') : '',
                        });
                    }
                }
            }).observe({ type: 'event', durationThreshold: 0, buffered: false });
        } catch (err) {
            window.__obs.eventTimingError = String(err);
        }
        try {
            new PerformanceObserver((list) => {
                for (const e of list.getEntries()) {
                    window.__obs.longTasks.push({
                        start: Math.round(e.startTime),
                        duration: Math.round(e.duration),
                    });
                }
            }).observe({ type: 'longtask', buffered: false });
        } catch (err) {}
        try {
            new PerformanceObserver((list) => {
                for (const e of list.getEntries()) {
                    if (e.hadRecentInput) window.__obs.clsWithRecentInput += e.value;
                    else window.__obs.clsNoRecentInput += e.value;
                }
            }).observe({ type: 'layout-shift', buffered: false });
        } catch (err) {}
    }""")


def measure_trusted_switch(page, target_id, method="mouse"):
    """Trigger a real trusted Playwright click/Enter and measure separate timing boundaries."""
    # Arm listeners before trusted input
    page.evaluate(f"""() => {{
        const trigger = document.querySelector('#project-trigger-{target_id}');
        const panel = document.querySelector('#project-panel-{target_id}');
        const item = panel.closest('.projects-gallery-item');
        window.__curSwitch = {{
            targetId: {target_id},
            isTrusted: null,
            clickTs: null,
            domExpandedMs: null,
            raf1Ms: null,
            raf2Ms: null,
            imgDecodeMs: null,
            transitionEndMs: null,
        }};
        const onInput = (ev) => {{
            performance.mark('switch-start-{target_id}');
            const t0 = ev.timeStamp;
            window.__curSwitch.isTrusted = ev.isTrusted;
            window.__curSwitch.clickTs = Number(t0.toFixed(2));

            const checkDom = () => {{
                if (trigger.getAttribute('aria-expanded') === 'true' && window.__curSwitch.domExpandedMs === null) {{
                    window.__curSwitch.domExpandedMs = Number((performance.now() - t0).toFixed(2));
                    const img = panel.querySelector('img');
                    if (img) {{
                        if (img.complete && img.naturalWidth > 0) {{
                            window.__curSwitch.imgDecodeMs = Number((performance.now() - t0).toFixed(2));
                        }} else {{
                            img.decode().then(() => {{
                                window.__curSwitch.imgDecodeMs = Number((performance.now() - t0).toFixed(2));
                            }}).catch(() => {{
                                window.__curSwitch.imgDecodeMs = -1;
                            }});
                        }}
                    }}
                }}
            }};

            const mo = new MutationObserver(() => {{ checkDom(); }});
            mo.observe(trigger, {{ attributes: true, attributeFilter: ['aria-expanded'] }});

            const onTransEnd = (te) => {{
                if (te.propertyName === 'flex-grow' && window.__curSwitch.transitionEndMs === null) {{
                    window.__curSwitch.transitionEndMs = Number((performance.now() - t0).toFixed(2));
                    performance.mark('switch-end-{target_id}');
                    item.removeEventListener('transitionend', onTransEnd);
                }}
            }};
            item.addEventListener('transitionend', onTransEnd);

            requestAnimationFrame(() => {{
                checkDom();
                window.__curSwitch.raf1Ms = Number((performance.now() - t0).toFixed(2));
                requestAnimationFrame(() => {{
                    checkDom();
                    window.__curSwitch.raf2Ms = Number((performance.now() - t0).toFixed(2));
                    mo.disconnect();
                }});
            }});
        }};
        trigger.addEventListener('click', onInput, {{ once: true, capture: true }});
    }}""")

    et_before = page.evaluate("window.__obs.eventTimings.length")
    loc = page.locator(f"#project-trigger-{target_id}")
    if method == "keyboard":
        loc.focus()
        page.keyboard.press("Enter")
    else:
        loc.click()

    # Wait for transition settlement (bounded)
    page.wait_for_function(
        f"() => document.querySelector('#project-panel-{target_id}').closest('.projects-gallery-item').getBoundingClientRect().width > 500",
        timeout=5000,
    )
    page.wait_for_timeout(120)

    sample = page.evaluate(f"""() => {{
        const s = window.__curSwitch;
        const newET = window.__obs.eventTimings.slice({et_before});
        const clickET = newET.find(e => e.name === 'click') || newET[0] || null;
        return {{ ...s, eventTiming: clickET }};
    }}""")
    return sample


def analyze_trace(trace_path):
    """Extract main-thread category totals and top FunctionCall sources from a Chromium trace."""
    with open(trace_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    events = data.get("traceEvents", [])
    by_name = collections.defaultdict(lambda: {"count": 0, "total_ms": 0.0, "max_ms": 0.0})
    fn_sources = collections.defaultdict(lambda: {"count": 0, "total_ms": 0.0})
    marks = []

    for e in events:
        name = e.get("name", "")
        ph = e.get("ph", "")
        if ph in ("R", "I", "i") and name.startswith("switch-"):
            marks.append({"name": name, "ts_ms": round(e.get("ts", 0) / 1000.0, 2)})
        if ph != "X":
            continue
        dur_ms = e.get("dur", 0) / 1000.0
        rec = by_name[name]
        rec["count"] += 1
        rec["total_ms"] += dur_ms
        if dur_ms > rec["max_ms"]:
            rec["max_ms"] = dur_ms
        if name == "FunctionCall":
            d = e.get("args", {}).get("data", {})
            fn = d.get("functionName") or "(anonymous)"
            url = d.get("url") or "(no-url)"
            if "/" in url:
                url = url.rsplit("/", 1)[-1]
            key = f"{fn} @ {url}"
            fn_sources[key]["count"] += 1
            fn_sources[key]["total_ms"] += dur_ms

    key_events = {}
    for k in (
        "RunTask",
        "FireAnimationFrame",
        "FunctionCall",
        "EventDispatch",
        "UpdateLayoutTree",
        "Layout",
        "Paint",
        "ImageDecodeTask",
        "Decode LazyPixelRef",
        "GPUTask",
    ):
        if k in by_name:
            key_events[k] = {
                "count": by_name[k]["count"],
                "total_ms": round(by_name[k]["total_ms"], 2),
                "max_ms": round(by_name[k]["max_ms"], 2),
            }

    top_fns = sorted(
        [{"fn": k, "count": v["count"], "total_ms": round(v["total_ms"], 2)} for k, v in fn_sources.items()],
        key=lambda x: -x["total_ms"],
    )[:10]

    return {
        "path": trace_path,
        "event_count": len(events),
        "file_bytes": os.path.getsize(trace_path),
        "marks_found": len(marks),
        "key_events": key_events,
        "top_function_calls": top_fns,
    }


handler = functools.partial(QuietHandler, directory=DIST_DIR)
httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
PORT = httpd.server_address[1]
threading.Thread(target=httpd.serve_forever, daemon=True).start()
print(f"[06A-PERF] Threaded loopback server serving {DIST_DIR} on http://127.0.0.1:{PORT}", flush=True)

summary = {
    "conditions": {},
    "runs": {},
    "keyboard_sample": None,
    "traces": {},
}

browser = None
try:
    with sync_playwright() as p:
        launch_args = ["--use-gl=angle", "--use-angle=d3d11"]
        browser = p.chromium.launch(headless=True, args=launch_args)
        summary["conditions"] = {
            "browser": f"Chromium {browser.version}",
            "launch_args": launch_args,
            "viewport": "1440x1000",
            "network": "unthrottled loopback (127.0.0.1)",
            "input_method": "trusted Playwright locator.click() / keyboard.press('Enter')",
            "event_timing_note": "W3C Event Timing duration measures startTime to next paint presentation, coarsened to 8ms multiples; raf2Ms is post-first-paint double-rAF.",
        }

        for cpu_rate in (1, 4):
            # --- COLD CONDITION: 3 fresh contexts ---
            cold_key = f"{cpu_rate}x_cpu_cold"
            summary["runs"][cold_key] = []
            print(f"\n=== {cold_key} (3 fresh contexts) ===", flush=True)
            for run_idx in range(1, 4):
                ctx = browser.new_context(viewport={"width": 1440, "height": 1000})
                page = ctx.new_page()
                page.set_default_timeout(15000)
                cdp = ctx.new_cdp_session(page)
                page.goto(f"http://127.0.0.1:{PORT}/#Projects", wait_until="load")
                page.wait_for_selector("#Projects")
                page.wait_for_timeout(400)
                install_switch_observers(page)
                cdp.send("Emulation.setCPUThrottlingRate", {"rate": cpu_rate})

                trace_path = os.path.join(RECEIPTS_DIR, f"task06a-trace-{cpu_rate}x-cold.json")
                tracing_this = (run_idx == 1)
                if tracing_this:
                    browser.start_tracing(
                        page=page,
                        path=trace_path,
                        screenshots=False,
                        categories=["devtools.timeline", "blink.user_timing", "v8.execute", "disabled-by-default-devtools.timeline"],
                    )

                switches = []
                for target_id in (2, 3, 4, 5, 1):
                    switches.append(measure_trusted_switch(page, target_id, method="mouse"))

                if tracing_this:
                    browser.stop_tracing()
                    summary["traces"][cold_key] = analyze_trace(trace_path)
                    print(f" Trace saved & analyzed: {trace_path} ({summary['traces'][cold_key]['event_count']} events)", flush=True)

                obs = page.evaluate("""() => ({
                    longTasks: window.__obs.longTasks,
                    clsNoRecentInput: Number(window.__obs.clsNoRecentInput.toFixed(5)),
                    clsWithRecentInput: Number(window.__obs.clsWithRecentInput.toFixed(5)),
                })""")
                cdp.send("Emulation.setCPUThrottlingRate", {"rate": 1})
                run_rec = {"run": run_idx, "switches": switches, **obs}
                summary["runs"][cold_key].append(run_rec)

                et_durs = [s["eventTiming"]["durationMs"] if s["eventTiming"] else None for s in switches]
                raf2s = [s["raf2Ms"] for s in switches]
                decodes = [s["imgDecodeMs"] for s in switches]
                print(
                    f" Run {run_idx}: ET_dur={et_durs}, raf2={raf2s}, imgDecode={decodes}, "
                    f"longTasks={len(obs['longTasks'])}, clsNoRecent={obs['clsNoRecentInput']}, clsRecent={obs['clsWithRecentInput']}",
                    flush=True,
                )
                ctx.close()

            # --- WARM CONDITION: 1 primed context, 3 repeat runs ---
            warm_key = f"{cpu_rate}x_cpu_warm"
            summary["runs"][warm_key] = []
            print(f"\n=== {warm_key} (primed images, 3 repeat runs) ===", flush=True)
            ctx = browser.new_context(viewport={"width": 1440, "height": 1000})
            page = ctx.new_page()
            page.set_default_timeout(15000)
            cdp = ctx.new_cdp_session(page)
            page.goto(f"http://127.0.0.1:{PORT}/#Projects", wait_until="load")
            page.wait_for_selector("#Projects")
            page.wait_for_timeout(300)

            # Deliberately prime all 5 project images before measuring warm repeats
            for pid in (2, 3, 4, 5, 1):
                page.locator(f"#project-trigger-{pid}").click()
                page.wait_for_function(
                    f"() => {{ const img = document.querySelector('#project-panel-{pid} img'); return img && img.complete && img.naturalWidth > 0; }}",
                    timeout=5000,
                )
                page.wait_for_timeout(350)

            cdp.send("Emulation.setCPUThrottlingRate", {"rate": cpu_rate})
            for run_idx in range(1, 4):
                install_switch_observers(page)
                switches = []
                for target_id in (2, 3, 4, 5, 1):
                    switches.append(measure_trusted_switch(page, target_id, method="mouse"))
                obs = page.evaluate("""() => ({
                    longTasks: window.__obs.longTasks,
                    clsNoRecentInput: Number(window.__obs.clsNoRecentInput.toFixed(5)),
                    clsWithRecentInput: Number(window.__obs.clsWithRecentInput.toFixed(5)),
                })""")
                run_rec = {"run": run_idx, "switches": switches, **obs}
                summary["runs"][warm_key].append(run_rec)
                et_durs = [s["eventTiming"]["durationMs"] if s["eventTiming"] else None for s in switches]
                raf2s = [s["raf2Ms"] for s in switches]
                decodes = [s["imgDecodeMs"] for s in switches]
                print(
                    f" Run {run_idx}: ET_dur={et_durs}, raf2={raf2s}, imgDecode={decodes}, "
                    f"longTasks={len(obs['longTasks'])}, clsNoRecent={obs['clsNoRecentInput']}, clsRecent={obs['clsWithRecentInput']}",
                    flush=True,
                )

            if cpu_rate == 1:
                # Keyboard Enter trusted input smoke sample
                install_switch_observers(page)
                kb = measure_trusted_switch(page, 2, method="keyboard")
                summary["keyboard_sample"] = kb
                print(f" Keyboard Enter sample (1x warm): {kb}", flush=True)

            cdp.send("Emulation.setCPUThrottlingRate", {"rate": 1})
            ctx.close()

        out_path = os.path.join(RECEIPTS_DIR, "task06a-perf-summary.json")
        with open(out_path, "w", encoding="utf-8") as f:
            json.dump(summary, f, indent=2)
        print(f"\n[06A-PERF] Summary written to {out_path}", flush=True)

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

print("\n>>> TASK 06A PERFORMANCE QUALIFICATION SUITE COMPLETE! <<<", flush=True)
