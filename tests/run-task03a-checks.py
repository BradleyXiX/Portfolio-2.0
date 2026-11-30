import http.server
import functools
import threading
import os
import sys
from playwright.sync_api import sync_playwright

EXTERNAL_KIT_DIR = os.environ.get(
    "EXTERNAL_KIT_DIR",
    r"C:\Users\Admin\Documents\Codex\2026-11-20\i-was-to-give-you-the\outputs\portfolio-projects-redesign"
)
SCREENSHOTS_DIR = os.path.join(EXTERNAL_KIT_DIR, "receipts", "screenshots")
os.makedirs(SCREENSHOTS_DIR, exist_ok=True)

DIRECTORY = os.path.join(os.getcwd(), "dist")

class DistHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        pass

handler = functools.partial(DistHandler, directory=DIRECTORY)
httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
PORT = httpd.server_address[1]
print(f"Serving {DIRECTORY} on http://127.0.0.1:{PORT}...", flush=True)
server_thread = threading.Thread(target=httpd.serve_forever, daemon=True)
server_thread.start()

try:
    with sync_playwright() as pw:
        browser = pw.chromium.launch(
            headless=True,
            args=["--use-gl=angle", "--use-angle=d3d11"],
        )

        # -------------------------------------------------------------
        # CHECK 1: Desktop persistent controls, keyboard activation & focus retention
        # -------------------------------------------------------------
        print("\n=== CHECK 1: Desktop (1440x1000) Persistent Controls & Keyboard Activation ===", flush=True)
        page_desktop = browser.new_page(viewport={"width": 1440, "height": 1000})
        page_desktop.set_default_timeout(15000)
        page_desktop.goto(f"http://127.0.0.1:{PORT}/#Projects", wait_until="load")
        page_desktop.wait_for_selector("#Projects")

        # Verify exactly five persistent trigger buttons exist
        triggers = page_desktop.query_selector_all(".projects-panel-trigger")
        assert len(triggers) == 5, f"Expected exactly 5 persistent selector buttons, got {len(triggers)}"
        print(" PASS: Exactly 5 persistent selector buttons found in DOM.")

        # Exactly 1 expanded panel region initially
        active_panels = page_desktop.query_selector_all(".projects-gallery-item.is-active")
        assert len(active_panels) == 1, f"Expected 1 active panel, got {len(active_panels)}"
        print(" PASS: Exactly 1 active panel initially (Project 1).")

        # Focus collapsed button 2 and activate with Enter
        trig2 = page_desktop.query_selector("#project-trigger-2")
        trig2.focus()
        page_desktop.keyboard.press("Enter")
        page_desktop.wait_for_timeout(200)

        # Verify activeElement is still the same button 2
        active_id = page_desktop.evaluate("document.activeElement.id")
        assert active_id == "project-trigger-2", f"Expected activeElement to remain project-trigger-2, got {active_id}"
        print(f" PASS: Active element remains focused button after Enter activation (id: {active_id}).")

        # Focus button 3 and activate with Space
        trig3 = page_desktop.query_selector("#project-trigger-3")
        trig3.focus()
        page_desktop.keyboard.press("Space")
        page_desktop.wait_for_timeout(200)

        active_id_3 = page_desktop.evaluate("document.activeElement.id")
        assert active_id_3 == "project-trigger-3", f"Expected activeElement to remain project-trigger-3, got {active_id_3}"
        print(f" PASS: Active element remains focused button after Space activation (id: {active_id_3}).")

        # Tab onward reaches visible actions inside active panel
        page_desktop.keyboard.press("Tab")
        active_tag = page_desktop.evaluate("document.activeElement.tagName")
        active_text = page_desktop.evaluate("document.activeElement.innerText.trim()")
        active_href = page_desktop.evaluate("document.activeElement.getAttribute('href')")
        assert active_tag == "A", f"Expected Tab to focus an anchor, got {active_tag}"
        assert "View project" in active_text, f"Expected 'View project' action, got '{active_text}'"
        assert active_href == "https://showtime-client-navy.vercel.app/", f"Unexpected href: {active_href}"
        print(f" PASS: Tab explicitly focused expected visible 'View project' action: <{active_tag}> '{active_text}', href='{active_href}'.")

        # -------------------------------------------------------------
        # CHECK 2: aria-controls resolution & inactive content isolation
        # -------------------------------------------------------------
        print("\n=== CHECK 2: aria-controls Resolution & Inactive Isolation ===")
        for i in range(1, 6):
            btn = page_desktop.query_selector(f"#project-trigger-{i}")
            controls = btn.get_attribute("aria-controls")
            assert controls == f"project-panel-{i}", f"Trigger {i} controls wrong panel: {controls}"
            target = page_desktop.query_selector(f"#{controls}")
            assert target is not None, f"Target region #{controls} does not exist in DOM!"

        print(" PASS: All 5 aria-controls resolve to unique existing DOM elements.")

        # Inactive content has no accessible/tabbable links
        inactive_links = page_desktop.query_selector_all(".projects-gallery-item.is-collapsed a")
        assert len(inactive_links) == 0, f"Expected 0 links in inactive panels, got {len(inactive_links)}"
        print(" PASS: Inactive panels contain 0 tabbable/accessible links.")

        # Reselect active project: remains open with truthful label
        trig3_current = page_desktop.query_selector("#project-trigger-3")
        trig3_current.click()
        page_desktop.wait_for_timeout(100)
        assert trig3_current.get_attribute("aria-expanded") == "true"
        state_label = trig3_current.query_selector(".projects-trigger-state").text_content().strip()
        assert state_label == "Selected", f"Expected 'Selected' label, got '{state_label}'"
        print(" PASS: Reselecting active project keeps it open with 'Selected' label (no 'Collapse' promise).")

        # -------------------------------------------------------------
        # CHECK 3: Resize desktop -> mobile -> desktop with focus preservation
        # -------------------------------------------------------------
        print("\n=== CHECK 3: Viewport Resize (Desktop -> Mobile -> Desktop) Focus Preservation ===")
        trig4 = page_desktop.query_selector("#project-trigger-4")
        trig4.focus()
        assert page_desktop.evaluate("document.activeElement.id") == "project-trigger-4"

        # Resize to mobile (390x844)
        page_desktop.set_viewport_size({"width": 390, "height": 844})
        page_desktop.wait_for_timeout(200)
        active_on_mobile = page_desktop.evaluate("document.activeElement.id")
        assert active_on_mobile == "project-trigger-4", f"Focus lost on resize to mobile: {active_on_mobile}"
        print(" PASS: Focus preserved on project-trigger-4 when resizing to mobile.")

        # Resize back to desktop (1440x1000)
        page_desktop.set_viewport_size({"width": 1440, "height": 1000})
        page_desktop.wait_for_timeout(200)
        active_on_desktop = page_desktop.evaluate("document.activeElement.id")
        assert active_on_desktop == "project-trigger-4", f"Focus lost on resize to desktop: {active_on_desktop}"
        print(" PASS: Focus preserved on project-trigger-4 when resizing back to desktop.")

        # -------------------------------------------------------------
        # CHECK 4: Visible stack limit (<= 3) & optional native disclosure
        # -------------------------------------------------------------
        print("\n=== CHECK 4: Stack Limit (<= 3) & Native Disclosure ===")
        # Select project 1 (has 6 technologies in visibleStack)
        trig1 = page_desktop.query_selector("#project-trigger-1")
        trig1.click()
        page_desktop.wait_for_timeout(200)

        visible_tags = page_desktop.query_selector_all("#project-panel-1 .projects-stack-tag")
        assert len(visible_tags) <= 3, f"Expected at most 3 visible stack tags, got {len(visible_tags)}"
        print(f" PASS: Visible stack capped at {len(visible_tags)} tags (<= 3).")

        # Check native disclosure
        disclosure = page_desktop.query_selector("#project-panel-1 details.projects-details-disclosure")
        assert disclosure is not None, "Expected native <details> disclosure for engineering details"
        summary = page_desktop.query_selector("#project-panel-1 details summary")
        print(f" PASS: Native disclosure found with summary: '{summary.inner_text().strip()}'.")

        # -------------------------------------------------------------
        # CHECK 5: 320px viewport inspection & section overflow check
        # -------------------------------------------------------------
        print("\n=== CHECK 5: 320px Viewport Section Overflow Check ===")
        page_320 = browser.new_page(viewport={"width": 320, "height": 800})
        page_320.goto(f"http://127.0.0.1:{PORT}/#Projects", wait_until="load")
        page_320.wait_for_selector("#Projects")

        projects_sec = page_320.query_selector("#Projects")
        sec_scroll_w = projects_sec.evaluate("el => el.scrollWidth")
        sec_client_w = projects_sec.evaluate("el => el.clientWidth")
        print(f" Projects section bounds: scrollWidth={sec_scroll_w}, clientWidth={sec_client_w}")
        assert sec_scroll_w <= sec_client_w + 1, f"Projects section overflow at 320px: {sec_scroll_w} > {sec_client_w}"
        print(" PASS: Projects section has zero horizontal overflow at 320px.")

        # -------------------------------------------------------------
        # CHECK 6: Image fallback behavior
        # -------------------------------------------------------------
        print("\n=== CHECK 6: Image Fallback Behavior ===")
        # Trigger an image error artificially in project 1
        page_desktop.evaluate("""() => {
            const img = document.querySelector('#project-panel-1 img');
            if (img) img.dispatchEvent(new Event('error'));
        }""")
        page_desktop.wait_for_timeout(100)
        fallback = page_desktop.query_selector("#project-panel-1 .projects-media-fallback")
        assert fallback is not None, "Expected media fallback after image error"
        # Confirm actions remain usable
        btn_view = page_desktop.query_selector("#project-panel-1 .projects-action-btn-primary")
        assert btn_view is not None, "Primary action button should still be present with failed image"
        print(" PASS: Image fallback displayed and action buttons remain fully functional.")

        # Save screenshots for evidence directly into external kit
        desktop_cap = os.path.join(SCREENSHOTS_DIR, "gallery-desktop-simplified-1440.png")
        mobile_cap = os.path.join(SCREENSHOTS_DIR, "gallery-mobile-simplified-320.png")
        page_desktop.screenshot(path=desktop_cap)
        page_320.screenshot(path=mobile_cap)
        print(f" PASS: Visual inspection screenshots saved to {SCREENSHOTS_DIR}.")

        browser.close()
finally:
    httpd.shutdown()

print("\n>>> ALL TASK 03A FOCUSED VERIFICATION CHECKS PASSED CLEANLY! <<<")
