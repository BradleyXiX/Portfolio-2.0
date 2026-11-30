import functools
import http.server
import json
import os
import threading
from pathlib import Path
from playwright.sync_api import sync_playwright

REPO_DIR = Path(__file__).resolve().parent.parent
DIST_DIR = REPO_DIR / "dist"
EXTERNAL_RECEIPTS_DIR = Path(
    os.environ.get(
        "ABOUT_RECEIPTS_DIR",
        r"C:\Users\Admin\Documents\Codex\2026-11-20\i-was-to-give-you-the\outputs\portfolio-about-redesign\receipts",
    )
)
SHOTS_DIR = EXTERNAL_RECEIPTS_DIR / "screenshots"
SHOTS_DIR.mkdir(parents=True, exist_ok=True)


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        pass

    def copyfile(self, source, outputfile):
        try:
            super().copyfile(source, outputfile)
        except (BrokenPipeError, ConnectionAbortedError, ConnectionResetError):
            pass


def get_workbench_geometry(page):
    return page.evaluate(
        """() => {
            const pf = document.querySelector('[data-workbench-playfield]');
            const pfRect = pf.getBoundingClientRect();
            const notes = Array.from(pf.querySelectorAll('[data-note-id]')).map((el) => {
                const r = el.getBoundingClientRect();
                const tape = el.querySelector('.about-note-tape');
                const tr = tape ? tape.getBoundingClientRect() : r;
                return {
                    id: el.dataset.noteId,
                    x: Math.round(r.x),
                    y: Math.round(r.y),
                    w: Math.round(r.width),
                    h: Math.round(r.height),
                    top: Math.round(Math.min(r.top, tr.top)),
                    bottom: Math.round(Math.max(r.bottom, tr.bottom)),
                    left: Math.round(Math.min(r.left, tr.left)),
                    right: Math.round(Math.max(r.right, tr.right)),
                };
            });
            return {
                playfield: {
                    top: Math.round(pfRect.top),
                    bottom: Math.round(pfRect.bottom),
                    left: Math.round(pfRect.left),
                    right: Math.round(pfRect.right),
                    w: Math.round(pfRect.width),
                    h: Math.round(pfRect.height),
                },
                notes,
            };
        }"""
    )


def assert_notes_inside(geom, label, min_margin=4):
    pf = geom["playfield"]
    for n in geom["notes"]:
        assert n["top"] >= pf["top"] + min_margin, f"{label}: {n['id']} top {n['top']} < pf.top {pf['top']}+{min_margin}"
        assert n["bottom"] <= pf["bottom"] - min_margin, f"{label}: {n['id']} bottom {n['bottom']} > pf.bottom {pf['bottom']}-{min_margin}"
        assert n["left"] >= pf["left"] + min_margin, f"{label}: {n['id']} left {n['left']} < pf.left {pf['left']}+{min_margin}"
        assert n["right"] <= pf["right"] - min_margin, f"{label}: {n['id']} right {n['right']} > pf.right {pf['right']}-{min_margin}"


def main():
    handler = functools.partial(QuietHandler, directory=str(DIST_DIR))
    httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    port = httpd.server_address[1]
    base_url = f"http://127.0.0.1:{port}"
    summary = {}

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True, args=["--use-gl=angle", "--use-angle=d3d11"])

            # 1. Desktop 1440x1000: resting bounds, drag, keyboard arrange, reset + focus + identity, resize clamp
            ctx = browser.new_context(viewport={"width": 1440, "height": 1000})
            page = ctx.new_page()
            page.set_default_timeout(15000)
            page_errors = []
            page.on("pageerror", lambda e: page_errors.append(str(e)))
            page.goto(f"{base_url}/#About", wait_until="load")
            page.wait_for_selector("[data-workbench-playfield]")
            page.evaluate(
                "document.querySelector('[data-workbench-playfield]').closest('article').scrollIntoView({ behavior: 'instant', block: 'center' })"
            )
            page.wait_for_timeout(400)

            page.locator("article:has([data-workbench-playfield])").screenshot(
                path=str(SHOTS_DIR / "task03-workbench-rest-1440.png")
            )
            rest_geom = get_workbench_geometry(page)
            assert_notes_inside(rest_geom, "desktop_rest", min_margin=6)

            # Stamp DOM identities on notes & globe canvas
            page.evaluate(
                """() => {
                    document.querySelectorAll('[data-note-id]').forEach((el, i) => { el.__t03Id = i + 1; });
                    const c = document.querySelector('#About canvas');
                    if (c) c.__t03Globe = 'globe-1';
                }"""
            )

            # Real pointer drag on Note 01 Scope
            n0 = rest_geom["notes"][0]
            cx = n0["left"] + n0["w"] / 2
            cy = n0["top"] + n0["h"] / 2
            page.mouse.move(cx, cy)
            page.mouse.down()
            page.mouse.move(cx + 80, cy - 35, steps=8)
            page.mouse.up()
            page.wait_for_timeout(350)
            dragged_geom = get_workbench_geometry(page)
            d0 = dragged_geom["notes"][0]
            assert abs(d0["x"] - n0["x"]) > 20, f"Note did not move on drag: before={n0}, after={d0}"
            assert_notes_inside(dragged_geom, "desktop_after_drag", min_margin=2)
            page.locator("article:has([data-workbench-playfield])").screenshot(
                path=str(SHOTS_DIR / "task03-workbench-dragged-1440.png")
            )

            # Keyboard operation via native "Arrange notes" disclosure
            summary_el = page.locator(".about-arrange-summary")
            summary_el.focus()
            page.keyboard.press("Enter")
            page.wait_for_timeout(150)
            assert page.locator(".about-arrange-disclosure").evaluate("el => el.open") is True

            # Select 02 Build and nudge right + up via keyboard
            build_chip = page.locator(".about-arrange-chip", has_text="02 Build")
            build_chip.focus()
            page.keyboard.press("Enter")
            assert build_chip.get_attribute("aria-pressed") == "true"

            before_nudge = get_workbench_geometry(page)["notes"][1]
            move_right = page.locator(".about-arrange-btn", has_text="Move right")
            move_right.focus()
            page.keyboard.press("Enter")
            page.wait_for_timeout(260)
            after_nudge = get_workbench_geometry(page)["notes"][1]
            assert after_nudge["x"] > before_nudge["x"] + 10, f"Keyboard nudge failed: {before_nudge} -> {after_nudge}"
            assert_notes_inside(get_workbench_geometry(page), "desktop_after_nudge", min_margin=2)

            # Reset notes via keyboard: assert focus stays on Reset button + positions restored + DOM identities intact
            reset_btn = page.locator(".about-arrange-reset")
            reset_btn.focus()
            page.keyboard.press("Enter")
            page.wait_for_timeout(320)
            focused_text = page.evaluate("document.activeElement?.innerText?.trim()")
            assert focused_text == "Reset notes", f"Focus lost after Reset: {focused_text}"
            reset_geom = get_workbench_geometry(page)
            assert_notes_inside(reset_geom, "desktop_after_reset", min_margin=6)
            for a, b in zip(rest_geom["notes"], reset_geom["notes"]):
                assert abs(a["x"] - b["x"]) <= 2 and abs(a["y"] - b["y"]) <= 2, f"Reset drift: {a} vs {b}"
            identities = page.evaluate(
                """() => ({
                    notes: Array.from(document.querySelectorAll('[data-note-id]')).map(el => el.__t03Id),
                    globe: document.querySelector('#About canvas')?.__t03Globe,
                })"""
            )
            assert identities == {"notes": [1, 2, 3, 4], "globe": "globe-1"}, f"Identity changed: {identities}"
            page.locator("article:has([data-workbench-playfield])").screenshot(
                path=str(SHOTS_DIR / "task03-workbench-reset-1440.png")
            )

            # Drag far right then resize desktop -> 320px and verify bounds clamp + 2x2 resting layout
            n0_r = reset_geom["notes"][0]
            page.mouse.move(n0_r["left"] + n0_r["w"] / 2, n0_r["top"] + n0_r["h"] / 2)
            page.mouse.down()
            page.mouse.move(n0_r["left"] + 420, n0_r["top"] + 10, steps=8)
            page.mouse.up()
            page.wait_for_timeout(250)
            page.set_viewport_size({"width": 320, "height": 800})
            page.wait_for_timeout(400)
            page.locator("[data-workbench-playfield]").scroll_into_view_if_needed()
            page.wait_for_timeout(200)
            clamped_320 = get_workbench_geometry(page)
            assert_notes_inside(clamped_320, "resize_to_320_clamped", min_margin=2)

            # Reset at 320px and verify 2x2 resting layout
            page.locator(".about-arrange-reset").click()
            page.wait_for_timeout(320)
            rest_320 = get_workbench_geometry(page)
            assert_notes_inside(rest_320, "320_rest_after_reset", min_margin=4)
            # 2x2 check: notes 0 & 1 on row 1, notes 2 & 3 on row 2
            assert abs(rest_320["notes"][0]["y"] - rest_320["notes"][1]["y"]) <= 6
            assert rest_320["notes"][2]["y"] > rest_320["notes"][0]["bottom"]

            # Contact links & focus unobscured check (back at 1440)
            page.set_viewport_size({"width": 1440, "height": 1000})
            page.wait_for_timeout(300)
            contact_check = page.evaluate(
                """() => {
                    const about = document.querySelector('#About');
                    const navBottom = document.querySelector('div.fixed.top-0').getBoundingClientRect().bottom;
                    const links = Array.from(about.querySelectorAll('a')).map(a => ({
                        text: a.innerText.trim(),
                        href: a.getAttribute('href'),
                    }));
                    const copyBtn = about.querySelector('.about-copy-btn');
                    const nestedP = copyBtn ? copyBtn.querySelectorAll('p').length : -1;
                    const focusChecks = [];
                    for (const el of about.querySelectorAll('a, button, summary')) {
                        el.scrollIntoView({ behavior: 'instant', block: 'center' });
                        el.focus();
                        const r = el.getBoundingClientRect();
                        focusChecks.push({
                            tag: el.tagName,
                            top: Math.round(r.top),
                            clearOfNav: r.top >= navBottom - 1,
                        });
                    }
                    return {
                        links,
                        copyBtnType: copyBtn?.getAttribute('type'),
                        nestedP,
                        allFocusClear: focusChecks.every(x => x.clearOfNav),
                        focusCount: focusChecks.length,
                    };
                }"""
            )
            assert contact_check["copyBtnType"] == "button"
            assert contact_check["nestedP"] == 0, "Invalid <p> inside <button>"
            assert contact_check["allFocusClear"], f"Obscured focus: {contact_check}"
            hrefs = [x["href"] for x in contact_check["links"]]
            for required in [
                "https://drive.google.com/file/d/1lX7ombsBq_W4ANiqEtVVGHfA9RCsvh45/view",
                "#Projects",
                "mailto:BradJohn70@gmail.com",
                "https://github.com/BradleyXiX",
                "https://www.linkedin.com/in/bradley-john-chiwo/",
                "https://wa.me/254703966756",
            ]:
                assert required in hrefs, f"Missing href {required} in {hrefs}"
            assert not page_errors, f"Page errors: {page_errors}"
            summary["workbench_desktop_and_resize"] = {
                "rest_playfield": rest_geom["playfield"],
                "drag_delta_x": d0["x"] - n0["x"],
                "nudge_delta_x": after_nudge["x"] - before_nudge["x"],
                "reset_focus": focused_text,
                "identities_preserved": True,
                "clamped_320_ok": True,
                "focus_clear_count": contact_check["focusCount"],
            }
            ctx.close()

            # 2. Reduced motion + touch tap check (390x844)
            ctx_rm = browser.new_context(
                viewport={"width": 390, "height": 844},
                reduced_motion="reduce",
                has_touch=True,
            )
            prm = ctx_rm.new_page()
            prm.set_default_timeout(15000)
            prm.goto(f"{base_url}/#About", wait_until="load")
            prm.wait_for_selector("[data-workbench-playfield]")
            prm.locator(".about-arrange-summary").tap()
            prm.wait_for_timeout(150)
            before_rm = get_workbench_geometry(prm)["notes"][0]
            prm.locator(".about-arrange-btn", has_text="Move right").tap()
            prm.wait_for_timeout(100)
            after_rm = get_workbench_geometry(prm)["notes"][0]
            assert after_rm["x"] > before_rm["x"] + 10, "Touch nudge failed under reduced motion"
            prm.locator(".about-arrange-reset").tap()
            prm.wait_for_timeout(100)
            reset_rm = get_workbench_geometry(prm)["notes"][0]
            assert abs(reset_rm["x"] - before_rm["x"]) <= 2, "Reduced-motion reset did not snap"
            summary["reduced_motion_touch"] = {
                "nudge_dx": after_rm["x"] - before_rm["x"],
                "snapped_reset": True,
            }
            ctx_rm.close()

            # 3. CopyEmailButton behavioral edge cases: resolved, rejected, unavailable, coalescing/stale, unmount
            def run_copy_case(init_js):
                c = browser.new_context(viewport={"width": 1440, "height": 1000})
                pg = c.new_page()
                pg.set_default_timeout(15000)
                errs = []
                pg.on("pageerror", lambda e: errs.append(str(e)))
                pg.add_init_script(init_js)
                pg.goto(f"{base_url}/#About", wait_until="load")
                pg.wait_for_selector(".about-copy-btn")
                return c, pg, errs

            # 3a. Resolved clipboard
            c, pg, errs = run_copy_case(
                """(() => {
                    window.__copied = [];
                    Object.defineProperty(navigator, 'clipboard', {
                        configurable: true,
                        value: { writeText: (t) => { window.__copied.push(t); return Promise.resolve(); } },
                    });
                })();"""
            )
            pg.locator(".about-copy-btn").click()
            pg.wait_for_timeout(150)
            st = pg.locator(".about-copy-btn").get_attribute("data-copy-status")
            lbl = pg.locator(".about-copy-btn").inner_text().strip()
            live = pg.locator(".about-copy-wrap [role='status']").inner_text().strip()
            payloads = pg.evaluate("window.__copied")
            assert st == "copied" and lbl == "Email copied" and live == "Email copied"
            assert payloads == ["BradJohn70@gmail.com"], f"Wrong payload: {payloads}"
            assert not errs
            c.close()

            # 3b. Rejected clipboard
            c, pg, errs = run_copy_case(
                """(() => {
                    Object.defineProperty(navigator, 'clipboard', {
                        configurable: true,
                        value: { writeText: () => Promise.reject(new Error('Permission denied')) },
                    });
                })();"""
            )
            pg.locator(".about-copy-btn").click()
            pg.wait_for_timeout(150)
            st = pg.locator(".about-copy-btn").get_attribute("data-copy-status")
            lbl = pg.locator(".about-copy-btn").inner_text().strip()
            live = pg.locator(".about-copy-wrap [role='status']").inner_text().strip()
            assert st == "error" and lbl == "Copy email"
            assert "Couldn’t copy" in live and pg.locator(".about-copy-wrap [role='status']").is_visible()
            assert not errs, f"Unhandled rejection: {errs}"
            c.close()

            # 3c. Unavailable clipboard
            c, pg, errs = run_copy_case(
                """(() => { Object.defineProperty(navigator, 'clipboard', { configurable: true, value: undefined }); })();"""
            )
            pg.locator(".about-copy-btn").click()
            pg.wait_for_timeout(150)
            st = pg.locator(".about-copy-btn").get_attribute("data-copy-status")
            live = pg.locator(".about-copy-wrap [role='status']").inner_text().strip()
            assert st == "error" and "Couldn’t copy" in live and not errs
            c.close()

            # 3d. Pending + repeated click staleness guard (click1 slow reject, click2 fast resolve)
            c, pg, errs = run_copy_case(
                """(() => {
                    window.__deferred = [];
                    Object.defineProperty(navigator, 'clipboard', {
                        configurable: true,
                        value: {
                            writeText: () => new Promise((resolve, reject) => {
                                window.__deferred.push({ resolve, reject });
                            }),
                        },
                    });
                })();"""
            )
            pg.locator(".about-copy-btn").click()
            pg.locator(".about-copy-btn").click()
            pg.wait_for_timeout(80)
            # Resolve second click first, then reject stale first click
            pg.evaluate("window.__deferred[1].resolve();")
            pg.wait_for_timeout(80)
            pg.evaluate("window.__deferred[0].reject(new Error('stale fail'));")
            pg.wait_for_timeout(80)
            st_after_stale = pg.locator(".about-copy-btn").get_attribute("data-copy-status")
            assert st_after_stale == "copied", f"Stale rejection overwrote newer state: {st_after_stale}"
            assert not errs
            c.close()

            # 3e. Unmount while pending promise settles
            c, pg, errs = run_copy_case(
                """(() => {
                    window.__pendingResolve = null;
                    Object.defineProperty(navigator, 'clipboard', {
                        configurable: true,
                        value: {
                            writeText: () => new Promise((resolve) => { window.__pendingResolve = resolve; }),
                        },
                    });
                })();"""
            )
            pg.locator(".about-copy-btn").click()
            pg.wait_for_timeout(60)
            pg.evaluate("document.getElementById('root').innerHTML = ''; window.__pendingResolve && window.__pendingResolve();")
            pg.wait_for_timeout(100)
            assert not errs, f"Unmount error: {errs}"
            c.close()

            summary["copy_email_cases"] = {
                "resolved_payload": "BradJohn70@gmail.com",
                "rejected_fallback_ok": True,
                "unavailable_fallback_ok": True,
                "stale_click_coalesced": True,
                "unmount_safe": True,
            }

            print(json.dumps(summary, indent=2), flush=True)
            print("TASK03_INTERACTIONS_OK", flush=True)
            browser.close()
    finally:
        httpd.shutdown()
        httpd.server_close()


if __name__ == "__main__":
    main()
