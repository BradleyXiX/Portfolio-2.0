"""Production regression: uninterrupted hero art, independent shell, Contact sky."""
import argparse
import functools
import http.server
import json
from pathlib import Path
import threading

from playwright.sync_api import sync_playwright


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--out-dir', required=True)
    parser.add_argument('--edge', action='store_true')
    parser.add_argument('--long-load', action='store_true')
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    out = Path(args.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    server = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(
        http.server.SimpleHTTPRequestHandler, directory=str(root / 'dist')))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    url = f'http://127.0.0.1:{server.server_port}'
    results = []
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True, channel='msedge' if args.edge else None, args=['--use-gl=angle', '--use-angle=d3d11'])
            for width, height in ([(1440, 1000)] if args.edge or args.long_load else [(1440, 1000), (390, 844), (320, 800)]):
                context = browser.new_context(viewport={'width': width, 'height': height})
                page = context.new_page()
                errors = []
                page.on('pageerror', lambda e: errors.append(str(e)))
                held = []
                page.route('**/*.glb', lambda route: held.append(route))
                page.goto(url, wait_until='domcontentloaded')
                page.wait_for_function("document.querySelector('[data-hero-fallback] img')?.naturalWidth > 0")
                page.wait_for_timeout(500)
                page.screenshot(path=str(out / f'{width}-pending.png'))
                assert page.locator('[data-hero-fallback]').evaluate('(e)=>+getComputedStyle(e).opacity') == 1
                page.wait_for_function("!!document.querySelector('#Home canvas')")
                assert held, 'GLB was not held'
                if args.long_load:
                    # A healthy model taking longer than the old 20s deadline
                    # must still be allowed to complete without user input.
                    page.wait_for_timeout(22000)
                    assert page.locator('#Home').get_attribute('data-hero-scene-state') == 'loading'
                    assert page.locator('[data-hero-fallback]').evaluate('(e)=>+getComputedStyle(e).opacity') == 1
                assert page.locator('#Home h1').is_visible()
                focus_target = page.locator('a[href="#Projects"]:visible, button:visible').first
                focus_target.focus()
                assert focus_target.evaluate('e=>e===document.activeElement')
                page.evaluate("""() => {
                    window.__handoff = [];
                    window.__sampleHandoff = true;
                    const tick = () => {
                        const poster = document.querySelector('[data-hero-fallback]');
                        const scene = document.querySelector('[data-hero-scene-stage]');
                        if (poster && scene) window.__handoff.push({p:+getComputedStyle(poster).opacity,s:+getComputedStyle(scene).opacity});
                        if (window.__sampleHandoff) requestAnimationFrame(tick);
                    }; tick();
                }""")
                for route in held:
                    route.continue_()
                page.wait_for_function("document.querySelector('#Home').dataset.heroSceneState === 'ready'", timeout=15000)
                for i in range(5):
                    page.screenshot(path=str(out / f'{width}-handoff-{i}.png'))
                    page.wait_for_timeout(80)
                samples = page.evaluate('window.__sampleHandoff=false; window.__handoff')
                assert samples and all(s['p'] + s['s'] >= .95 for s in samples), samples
                assert page.locator('[data-hero-fallback]').evaluate('e=>+getComputedStyle(e).opacity') == 0
                assert page.locator('[data-hero-scene-stage]').evaluate('e=>+getComputedStyle(e).opacity') == 1
                assert page.locator('#Home canvas').count() == 1
                assert page.locator('#Home h1').count() == 1
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
                # A real context failure must restore the poster, not strand a blank canvas.
                page.locator('#Home canvas').evaluate("e=>e.dispatchEvent(new Event('webglcontextlost',{cancelable:true}))")
                page.wait_for_function("document.querySelector('#Home').dataset.heroSceneState === 'error'")
                page.wait_for_timeout(300)
                assert page.locator('[data-hero-fallback]').evaluate('(e)=>+getComputedStyle(e).opacity') == 1
                page.locator('#Contact').scroll_into_view_if_needed()
                sky = page.locator('#Contact img[src="/assets/sky.jpg"]')
                sky.wait_for()
                page.wait_for_function("document.querySelector('#Contact img[src=\"/assets/sky.jpg\"]').naturalWidth > 0")
                page.screenshot(path=str(out / f'{width}-contact.png'))
                page.locator('#name').fill('Preview only')
                assert not errors, errors
                results.append({'width': width, 'handoffFrames': len(samples), 'minimumCombinedOpacity': min(s['p']+s['s'] for s in samples), 'contactSky': True})
                context.close()
            context = browser.new_context(java_script_enabled=False, viewport={'width':1440,'height':1000})
            page = context.new_page()
            page.goto(url)
            assert page.locator('.ssr-hero').bounding_box()['y'] == 0
            assert page.locator('.ssr-astronaut img').evaluate('e=>e.complete && e.naturalWidth>0')
            assert page.locator('a[href="mailto:BradJohn70@gmail.com"]').count() == 1
            page.screenshot(path=str(out / 'no-js.png'))
            context.close()
            browser.close()
        (out / 'results.json').write_text(json.dumps(results, indent=2))
        print('STABLE_SCREEN_CHECKS_PASSED', json.dumps(results))
    finally:
        server.shutdown()
        server.server_close()


if __name__ == '__main__':
    main()
