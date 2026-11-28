# Projects Gallery Verification Summary

Consolidated verification record for the **Selected Work** (`#Projects`) editorial gallery on branch `design/portfolio-selected-work-v1` (tested against a fresh local `npm run build` of the Task 06 tree above commit `f66bc17`).

## Test Environment & Conditions

- **Browser**: Headless Chromium `145.0.7632.6` (Playwright)
- **GPU / WebGL Backend**: `--use-gl=angle --use-angle=d3d11` (`ANGLE (Intel, Intel(R) Iris(R) Xe Graphics (0x00009A49) Direct3D11 vs_5_0 ps_5_0, D3D11)`)
- **Preview Server**: Loopback-bound `http.server.ThreadingHTTPServer` (`127.0.0.1`, ephemeral port) serving `dist/` (uncompressed HTTP loopback)
- **Contact Form**: Not submitted during any test run

> **Baseline Comparison Caveat**: Task 00 baseline measurements were collected under default software-rendered WebGL without ANGLE/D3D11 flags, and the saved baseline JSON contained an empty `network` object. Current lab measurements below are reported under their exact hardware-backed ANGLE conditions rather than attributed to gallery optimizations. Inherited Hero Three.js `<Canvas>` work runs continuously on the page and is outside the gallery scope.

## Functional, Responsive & Accessibility Matrix (`tests/run-task06-matrix.py`)

| Check Area | Viewports / Scope | Result | Measured Evidence |
| --- | --- | --- | --- |
| Anchor offset (`#Projects` direct load & navbar click) | `1440×1000`, `1024×768`, `390×844`, `320×800` | **PASS** | `scroll-margin-top: 88px` (`5.5rem`); kicker lands at `y = 88px`, heading at `y = 114px` below `40px` desktop / `44px` mobile fixed navbar |
| All 5 projects (URLs, images, widths, hit-testing) | `1440×1000` | **PASS** | All 5 projects expand (`>500px`), load valid WebP images, match owner-supplied live/source URLs, and pass `elementFromPoint` hit-tests with zero overlay blocking |
| Keyboard & Tab order | `1440×1000` | **PASS** | Enter & Space retain focus on persistent `<button>` triggers; Tab visits `View project` → `Source code` → `<summary>` → next trigger; collapsed panels have `hidden` + `inert` and `0` focusable links |
| Touch activation, reselection & rapid switching | `390×844` (touch), `1440×1000` | **PASS** | Touch tap expands panel; reselecting active panel keeps `"Selected"` with `< 2px` scroll delta; rapid `1→4→2→5→3` settles cleanly on Project 3 |
| Reduced motion (initial + runtime `normal→reduce→normal`) | `1440×1000` | **PASS** | Initial `reduce` reports `0s` / `none`; mid-flight switch snaps active panel to `856px` (`0s`); restoring `no-preference` restores `0.32s` |
| Idle gallery animations & broken-image fallback | `1440×1000` | **PASS** | `0` running animations inside `#Projects` when settled; image `error` renders `.projects-media-fallback` while keeping actions interactive |
| Section & document overflow | `1440×1000`, `1024×768`, `390×844`, `320×800` | **PASS** | `#Projects` `scrollWidth === clientWidth` at all four viewports (`1280`, `1024`, `390`, `320`); document `scrollWidth === clientWidth` at all four viewports |
| Neighboring sections | `1440×1000` | **PASS** | `#Home` (`1000px`), `#About` (`1000px`), `#Projects` (`1038px`), `#Contact` (`1000px`) preserved |

*Accessibility scope note*: Automated DOM/keyboard checks verified landmark triggers, `aria-expanded`/`aria-controls`, `hidden`+`inert` isolation, unobscured focus, and reduced-motion behavior. No third-party WCAG/accessibility certification is claimed.

## Bundle Budget & Encoded Asset Accounting

| Budget Metric | Task 00 Baseline | Current Build (`npm run build`) | Delta / Status |
| --- | --- | --- | --- |
| New runtime npm dependencies | — | `0` | Within target (`0`) |
| Main JS bundle (Vite gzip estimate) | `387.03 kB` (`1,337.99 kB` raw) | `389.30 kB` (`1,344.02 kB` raw) | `+2.27 kB` gzip |
| Main CSS bundle (Vite gzip estimate) | `6.69 kB` (`36.32 kB` raw) | `8.26 kB` (`43.98 kB` raw) | `+1.57 kB` gzip |
| Total added gallery code (JS + CSS gzip) | — | `+3.84 kB` gzip | Well within `<= 10 KiB` target |
| Total encoded project images (5 WebP files) | `2,617,120 B` (`Showtime.png` only) | `314,032 B` (`306.7 KiB`) | Well within `<= 650 KiB` target; initial cold load fetches only 1 WebP (`58,186 B` transfer) |

## Lab Performance & Trace Measurements (`tests/run-task06-perf.py`)

- **3 Cold Lab Loads (`1440×1000`, unthrottled loopback)**:
  - Run 1: LCP `2988 ms`, CLS `0.00009`, FCP `1604 ms`
  - Run 2: LCP `3032 ms`, CLS `0.00009`, FCP `1504 ms`
  - Run 3: LCP `2960 ms`, CLS `0.00009`, FCP `1948 ms`
  - **Median LCP**: `2988 ms` · **Median CLS**: `0.00009`
- **Panel-Switch Sequence (`2 → 3 → 4 → 5 → 1`, lab `click`-to-`requestAnimationFrame` timing)**:
  - **1× CPU**: `[8.7, 636.0, 525.4, 238.5, 6.1] ms`, `0` long tasks (`> 50 ms`). Warm/cached switches complete in `6.1–8.7 ms`; larger frames align with lazy WebP decode and background Hero WebGL rendering.
  - **4× CPU Throttling**: `[49.0, 46.3, 45.0, 49.5, 42.3] ms` (median `46.3 ms`, max `49.5 ms`). Periodic `50–111 ms` long tasks occur continuously under 4× CPU throttling due to the inherited Hero Three.js `useFrame` loop rather than gallery CSS transitions.
- **DevTools Trace (4× CPU)**: Captured `8,825` timeline events (`1,980,164 B`) with `30` `Layout` and `34` `UpdateLayoutTree` events across all five panel switches.
