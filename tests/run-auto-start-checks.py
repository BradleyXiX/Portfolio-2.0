"""Verify startup without Playwright's implicit Runtime.evaluate user gesture."""
import argparse
import functools
import http.server
import json
from pathlib import Path
import threading
import time

from playwright.sync_api import sync_playwright


def run():
    parser = argparse.ArgumentParser()
    parser.add_argument('--out-dir', required=True)
    parser.add_argument('--edge', action='store_true')
    args = parser.parse_args()
    out = Path(args.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    root = Path(__file__).resolve().parents[1]
    server = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(
        http.server.SimpleHTTPRequestHandler, directory=str(root / 'dist')))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    results = []
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(channel='msedge' if args.edge else None, headless=True,
                                        args=['--use-gl=angle', '--use-angle=d3d11'])
            for effective_type, save_data, reduced in [('2g', False, False), ('4g', False, False), ('4g', True, False), ('4g', False, True)]:
                context = browser.new_context(viewport={'width':1440, 'height':1000}, reduced_motion='reduce' if reduced else 'no-preference')
                page = context.new_page()
                errors = []
                page.on('pageerror', lambda e: errors.append(str(e)))
                page.add_init_script("""(() => {
                    window.__autoDraws = 0;
                    window.__autoFrame = 0;
                    window.__renderedFrames = new Set();
                    const tick = () => { window.__autoFrame++; requestAnimationFrame(tick); };
                    requestAnimationFrame(tick);
                    for (const proto of [WebGLRenderingContext.prototype, WebGL2RenderingContext.prototype]) {
                        for (const name of ['drawElements', 'drawArrays']) {
                            const original = proto[name];
                            proto[name] = function(...args) {
                                if (this.canvas.closest('#Home')) {
                                    window.__autoDraws++;
                                    window.__renderedFrames.add(window.__autoFrame);
                                }
                                return original.apply(this, args);
                            };
                        }
                    }
                })();""")
                page.add_init_script("Object.defineProperty(navigator,'connection',{configurable:true,value:" + json.dumps({'effectiveType':effective_type,'saveData':save_data}) + "});")
                cdp = context.new_cdp_session(page)

                def read():
                    return cdp.send('Runtime.evaluate', {
                        'expression': "JSON.stringify({state:document.querySelector('#Home')?.dataset.heroSceneState,draws:window.__autoDraws,frames:window.__renderedFrames.size,activation:navigator.userActivation.hasBeenActive})",
                        'returnByValue': True, 'userGesture': False,
                    })['result'].get('value', '{}')

                page.goto(f'http://127.0.0.1:{server.server_port}/', wait_until='domcontentloaded')
                expected = 'deferred' if save_data else 'ready'
                deadline = time.monotonic() + 15
                sample = {}
                while time.monotonic() < deadline:
                    sample = json.loads(read())
                    assert not sample.get('activation'), 'Test introduced user activation'
                    if sample.get('state') == expected:
                        break
                    page.wait_for_timeout(100)
                assert sample.get('state') == expected, (effective_type, save_data, reduced, sample)
                page.wait_for_timeout(400)
                before = json.loads(read())
                page.wait_for_timeout(900)
                after = json.loads(read())
                delta = after['draws'] - before['draws']
                frame_delta = after['frames'] - before['frames']
                assert not after['activation']
                assert after['state'] == expected, after
                if save_data or reduced:
                    assert delta == 0, after
                    if reduced and not save_data:
                        assert after['draws'] > 0, after
                else:
                    assert delta > 20 and frame_delta > 5, after
                assert not errors, errors
                results.append({'connection':effective_type,'saveData':save_data,'reduced':reduced,'state':after['state'],'drawsWithoutInput':delta,'renderedFramesWithoutInput':frame_delta,'activation':after['activation']})
                context.close()
            browser.close()
        (out / 'auto-start-results.json').write_text(json.dumps(results, indent=2))
        print('AUTO_START_CHECKS_PASSED', json.dumps(results))
    finally:
        server.shutdown()
        server.server_close()


if __name__ == '__main__':
    run()
