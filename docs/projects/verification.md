# Projects Gallery Verification Summary

Consolidated verification record for the **Selected Work** (`#Projects`) editorial gallery on branch `design/portfolio-selected-work-v1` (Task 06 base verification + Task 06A performance qualification supplement against the same local production build).

## Verification Verdict by Area

| Area | Verdict | Basis |
| --- | --- | --- |
| Functional, Responsive & Keyboard Matrix | **PASS** | Mounted Chromium `145.0.7632.6` across `1440×1000`, `1024×768`, `390×844`, `320×800` (`tests/run-task06-matrix.py`) |
| Bundle & Encoded Asset Budget | **PASS** | Fresh `npm run build` (`+3.84 kB` gzip combined JS+CSS, `0` new runtime deps, `306.7 KiB` encoded WebP images) |
| Lab Interaction Performance & Load Vitals | **OBSERVED / QUALIFIED** | Trusted-input 1×/4× CPU cold & warm runs + DevTools traces (`tests/run-task06a-perf.py`); 1× mouse switches fast (`32–80 ms` Event Timing, `0` long tasks), while 4× CPU shows inherited Hero R3F/WebGL contention (`56–792 ms` Event Timing, `22–40` long tasks) |
| Field INP, Real Mobile Devices & WCAG Certification | **UNVERIFIED** | Lab-only desktop/emulated measurements; no real-user telemetry or third-party accessibility certification |

## Test Environment & Conditions

- **Browser**: Headless Chromium `145.0.7632.6` (Playwright)
- **GPU / WebGL Backend**: `--use-gl=angle --use-angle=d3d11` (`ANGLE (Intel, Intel(R) Iris(R) Xe Graphics (0x00009A49) Direct3D11 vs_5_0 ps_5_0, D3D11)`)
- **Preview Server**: Loopback-bound `http.server.ThreadingHTTPServer` (`127.0.0.1`, ephemeral port) serving `dist/` (uncompressed HTTP loopback)
- **Contact Form**: Not submitted during any test run

> **Baseline Comparison Caveat**: Task 00 baseline measurements were collected under default software-rendered WebGL without ANGLE/D3D11 flags, and the saved baseline JSON contained an empty `network` object. Current lab measurements are reported under their exact hardware-backed ANGLE conditions rather than attributed to gallery optimizations.

## Functional, Responsive & Accessibility Matrix (`tests/run-task06-matrix.py`)

| Check Area | Viewports / Scope | Result | Measured Evidence |
| --- | --- | --- | --- |
| Anchor offset (`#Projects` direct load & navbar click) | `1440×1000`, `1024×768`, `390×844`, `320×800` | **PASS** | `scroll-margin-top: 88px` (`5.5rem`); kicker lands at `y = 88px`, heading at `y = 114px` below `40px` desktop / `44px` mobile fixed navbar |
| All 5 projects (URLs, images, widths, hit-testing) | `1440×1000` | **PASS** | All 5 projects expand (`>500px`), load valid WebP images, match owner-supplied live/source URLs, and pass `elementFromPoint` hit-tests with zero overlay blocking |
| Keyboard & Tab order | `1440×1000` | **PASS** | Enter & Space retain focus on persistent `<button>` triggers; Tab visits `View project` → `Source code` → `<summary>` → next trigger; collapsed panels have `hidden` + `inert` and `0` focusable links |
| Touch activation, reselection & rapid switching | `390×844` (touch), `1440×1000` | **PASS** | Touch tap expands panel; reselecting active panel keeps `"Selected"` with `< 2px` scroll delta; rapid `1→4→2→5→3` settles cleanly on Project 3 |
| Reduced motion (initial + runtime `normal→reduce→normal`) | `1440×1000` | **PASS** | Initial `reduce` reports `0s` / `none`; mid-flight switch snaps active panel to `856px` (`0s`); restoring `no-preference` restores `0.32s` |
| Idle gallery animations & broken-image fallback | `1440×1000` | **PASS** | `0` running animations inside `#Projects` when settled; image `error` renders `.projects-media-fallback` while keeping actions interactive |
| Section overflow (`#Projects`) | `1440×1000`, `1024×768`, `390×844`, `320×800` | **PASS** | Asserted `#Projects` `scrollWidth === clientWidth` at all four viewports (`1280`, `1024`, `390`, `320`). Document `scrollWidth === clientWidth` was also observed in JSON (`1440`, `1024`, `390`, `320`) but not asserted, and does not rule out CSS-clipped overflow (`overflow-x: hidden`) in unrelated sections |
| Neighboring sections (DOM check) | `1440×1000` | **DOM PRESENT** | `#Home` (`1000px`), `#About` (`1000px`), `#Projects` (`1038px`), `#Contact` (`1000px`) present in DOM with non-zero heights (DOM check only, not a full visual regression of untouched sections) |

## Bundle Budget & Encoded Asset Accounting

| Budget Metric | Task 00 Baseline | Current Build (`npm run build`) | Delta / Status |
| --- | --- | --- | --- |
| New runtime npm dependencies | — | `0` | Within target (`0`) |
| Main JS bundle (Vite gzip estimate) | `387.03 kB` (`1,337.99 kB` raw) | `389.30 kB` (`1,344.02 kB` raw) | `+2.27 kB` gzip |
| Main CSS bundle (Vite gzip estimate) | `6.69 kB` (`36.32 kB` raw) | `8.26 kB` (`43.98 kB` raw) | `+1.57 kB` gzip |
| Total added gallery code (JS + CSS gzip) | — | `+3.84 kB` gzip | Within `<= 10 KiB` target |
| Total encoded project images (5 WebP files) | `2,617,120 B` (`Showtime.png` only) | `314,032 B` (`306.7 KiB`) | Within `<= 650 KiB` target; initial cold load fetches only 1 WebP (`58,186 B` HTTP transfer) |

## Lab Load Observations (`tests/run-task06-perf.py`)

- **3 Cold Lab Loads (`1440×1000`, unthrottled loopback)**:
  - Run 1: LCP `2988 ms`, CLS `0.00009`, FCP `1604 ms`
  - Run 2: LCP `3032 ms`, CLS `0.00009`, FCP `1504 ms`
  - Run 3: LCP `2960 ms`, CLS `0.00009`, FCP `1948 ms`
  - **Median LCP**: `2988 ms` · **Median CLS**: `0.00009`
  - *Qualification*: `2988 ms` is a local lab observation on an unthrottled loopback server, not proof of a fast whole page or production field performance.

## Qualified Interaction Performance (`tests/run-task06a-perf.py`)

### Measurement Boundaries & Limitations
- Original Task 06 (`tests/run-task06-perf.py`) used synthetic `element.click()` to a single pre-paint `requestAnimationFrame` callback (`1×` CPU samples `[8.7, 636.0, 525.4, 238.5, 6.1] ms`; `4×` CPU samples `[49.0, 46.3, 45.0, 49.5, 42.3] ms`) and recorded synthetic `cls_during_switch` of `2.265` (`1×`) and `2.106` (`4×`) because programmatic `.click()` does not receive Chromium's trusted-input `hadRecentInput` layout-shift exclusion.
- Task 06A (`tests/run-task06a-perf.py`) uses real trusted Playwright mouse clicks (`locator.click()`) across 3 cold runs (fresh `BrowserContext` per run) and 3 warm runs (all 5 project WebPs primed beforehand) at `1×` and `4×` CPU, measuring distinct boundaries:
  - **Event Timing `duration`**: W3C `PerformanceEventTiming` from trusted `startTime` to next paint presentation (coarsened to `8 ms` multiples by spec; not field INP).
  - **DOM commit (`domExpandedMs`)**: trusted `click` to `aria-expanded="true"`.
  - **Image decode (`imgDecodeMs`)**: trusted `click` to `img.decode()` readiness (measured separately).
  - **Transition settlement (`transitionEndMs`)**: trusted `click` to `flex-grow` `transitionend`.

### Desktop Switch Matrix (`2 → 3 → 4 → 5 → 1`, 3 Runs / 15 Switches per Condition)

| Condition | Event Timing `duration` (min / med / max) | Max Input Delay / Max JS Processing | Max DOM Commit | `imgDecodeMs` Range | Long Tasks (`>50 ms`) per Run | `clsNoRecent` / `clsRecent` Range |
| --- | --- | --- | --- | --- | --- | --- |
| `1x_cpu_cold` (n=15) | `32 / 40 / 48 ms` | `10.1 / 8.1 ms` | `17.9 ms` | `4.0 – 48.7 ms` | `0, 0, 0` | `0.011–0.190` / `2.658–2.875` |
| `1x_cpu_warm` (n=15) | `32 / 40 / 80 ms` | `2.5 / 4.8 ms` | `6.7 ms` | `5.7 – 76.0 ms` | `0, 0, 0` | `0.005–0.014` / `2.923–8.743` |
| `4x_cpu_cold` (n=15) | `72 / 112 / 792 ms` | `133.8 / 105.1 ms` | `197.9 ms` | `31.1 – 368.6 ms` | `31, 22, 22` | `0.0001–0.295` / `2.475–2.820` |
| `4x_cpu_warm` (n=15) | `56 / 128 / 424 ms` | `155.7 / 108.9 ms` | `253.2 ms` | `43.4 – 503.3 ms` | `30, 40, 23` | `0.000` / `2.455–7.816` |

- **Keyboard `Enter` smoke sample (`1x_cpu_warm`)**: `isTrusted: true`, `inputDelay: 5.9 ms`, `processing: 4.0 ms`, `domExpanded: 9.8 ms`, `imgDecode: 9.9 ms`, `Event Timing duration: 208 ms` (fast 9.8 ms DOM commit followed by delayed frame presentation).
- **Layout-shift explanation**: With trusted clicks, the bulk of flex-track geometry shifting is classified under `hadRecentInput: true` (`clsRecent`), whereas `clsNoRecent` drops to `0.000` on `4x_cpu_warm` and `0.005–0.014` on `1x_cpu_warm`. Non-zero `clsNoRecent` on some cold runs (`0.011–0.295`) occurs when a transition or decode extends past Chromium's `500 ms` recent-input window.

### Trace-Backed Causation (`task06a-trace-1x-cold.json`, `task06a-trace-4x-cold.json`)
- **`1x_cpu_cold` trace (`20,063` events, `4.34 MB`)**: `FireAnimationFrame` = `199.5 ms` (`448` calls, max `6.49 ms`), `UpdateLayoutTree` = `74.6 ms` (`121` calls, max `1.47 ms`), `Layout` = `37.3 ms` (`84` calls, max `2.58 ms`), `ImageDecodeTask` = `43.6 ms` (`4` tasks, max `17.31 ms`), `GPUTask` = `941.3 ms` (`666` calls, max `24.88 ms`). Zero long tasks; `>500 ms` normal-CPU spikes from Task 06 did not reproduce across 30 trusted mouse clicks.
- **`4x_cpu_cold` trace (`19,481` events, `4.07 MB`)**:
  - **Inherited `@react-three/fiber` continuous loop**: `FireAnimationFrame` = `1,587.2 ms` (`344` calls); bundle symbol `rN` (verified in `dist/assets/index-C28C2D4k.js` as R3F's `frameloop === "always"` loop) consumed `535.8 ms` across `88` frames, alongside `GPUTask` = `1,287.9 ms` (single max `GPUTask` = **`669.26 ms`**, aligning with the `792 ms` Event Timing outlier).
  - **Image decoding**: `ImageDecodeTask` = `42.9 ms` total across `5` images (`max 13.15 ms`, off-main-thread) — not the primary cause of `4×` CPU delays, corroborated by `4x_cpu_warm` still producing `23–40` long tasks and `56–424 ms` Event Timing with all images primed.
  - **Gallery CSS style/layout**: `UpdateLayoutTree` = `740.3 ms` (`110` calls, `max 38.23 ms`) and `Layout` = `174.3 ms` (`41` calls, `max 38.11 ms`). Individual gallery recalc/layout slices stay under `40 ms` each, though they share the main thread with the continuous Hero R3F loop under `4×` CPU throttling.
- **Product Change Decision**: No gallery-specific defect (blocking decode, avoidable synchronous JS, or idle gallery loop) was demonstrated. Inherited Hero 3D rendering (`frameloop="always"`) remains outside this redesign's scope.
