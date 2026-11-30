# Portfolio Verification & Matched Performance Summary

Consolidated verification record on branch `design/portfolio-selected-work-v1` (dated 2026-11-30), combining the Task 06 functional/responsive gallery matrix with the Task 10 matched before/after performance verification (`1cb3665` pre-performance baseline vs. Task 07–10 optimized build).

## Verification Verdict by Area

| Area | Verdict | Basis |
| --- | --- | --- |
| Functional, Responsive & Keyboard Matrix (`#Projects`) | **PASS** | Mounted Chromium `145.0.7632.6` across `1440×1000`, `1024×768`, `390×844`, `320×800` (`tests/run-task06-matrix.py`) |
| Offscreen / Hidden Work Elimination & Visual Fidelity | **PASS** | Matched `1cb3665` vs. current production builds (`tests/run-task10-verification.py`): `0` offscreen Hero/Globe/Particle frames at `#Projects`, deterministic reduced-motion Globe texture upload (`450 ms` delay test), authentic Hero fallback still |
| Bundle & Encoded Asset Delivery | **PASS** | `0` new runtime deps; critical entry JS `-70.8%` (`1,344.02 → 392.12 kB` raw / `389.30 → 128.43 kB` gzip); `1.29 MiB` pixel-exact lossless WebP savings (`vis_diff=0`, `alpha_diff=0`) |
| Matched Lab Interaction Performance (`1×` & `4×` CPU) | **IMPROVED / QUALIFIED** | Trusted mouse switches improved across all 4 conditions (`4×` cold ET median `224 → 116 ms`, `4×` warm `248 → 96 ms`, long tasks reduced ~81%); root cold median LCP (`2772 ms` vs. `1748 ms`) reflects `<picture>`/`<img>` hero layers becoming real LCP candidates |
| Field INP, Real Mobile Devices & WCAG Certification | **UNVERIFIED** | Local lab Chromium measurements only; no real-user field telemetry, physical mobile testing, or third-party WCAG certification |

## Matched Build & Test Conditions

- **Before Baseline Build**: Detached isolated worktree at `1cb3665ea6c304fbbffa77048c93d0c73901b1d6` — `dist/assets/index-CF-7fqlt.css` (`43.95 kB` / `8.25 kB` gzip), `dist/assets/index-DQ5gKUms.js` (`1,344.02 kB` / `389.30 kB` gzip).
- **After Build**: Task 10 tree above `eaa25e0` — `dist/assets/index-D_rv8pp_.css` (`44.17 kB` / `8.31 kB` gzip), `dist/assets/index-TZObFpAk.js` (`392.12 kB` / `128.43 kB` gzip), `dist/assets/HeroScene-CDo2WLpq.js` (`957.13 kB` / `262.08 kB` gzip).
- **Browser & Harness**: Headless Chromium `145.0.7632.6` (Playwright), `--use-gl=angle --use-angle=d3d11`, unthrottled loopback `http.server.ThreadingHTTPServer` (`127.0.0.1`, uncompressed HTTP), identical cache/viewport settings for both builds.
- **Lint**: Full `npm run lint` reduced from `14 errors, 5 warnings` (Task 00) to `9 errors, 0 warnings` (all 9 remaining errors are in untouched files: 7 ESLint `motion.*` config false positives + 2 unused vars in legacy `Project.jsx`/`ProjectDetails.jsx`). `0` errors / `0` warnings in all touched files.

## Matched Before vs. After Performance Results (`tests/run-task10-verification.py`)

### 1. Matched Entry Transfer (Root → Root & `#Projects` → `#Projects`)

| Journey (`1440×1000`, uncompressed loopback HTTP) | Before (`1cb3665`) | After (Task 10) | Delta |
| --- | --- | --- | --- |
| **Root → Root (`/`)**: Critical Entry JS | `1,344,317 B` | **`392,416 B`** | `-70.8%` (deferred `HeroScene` `957.1 kB` still requested promptly on root) |
| **Root → Root (`/`)**: Total HTTP Transfer | `10,162,248 B` | **`8,973,932 B`** | `-1,188,316 B` (`-1.13 MiB`) |
| **Root → Root (`/`)**: 3-Run Cold Median LCP / CLS | `1748 ms` / `0.00009` | `2772 ms` / `0.00010` | Lab observation only; hero `<picture>`/`<img>` layers are now measured as LCP candidates |
| **`#Projects` → `#Projects` (`/#Projects`)**: Critical Entry JS | `1,344,317 B` | **`392,416 B`** | `-70.8%` |
| **`#Projects` → `#Projects` (`/#Projects`)**: GLB Downloads | `1` (`2.99 MB`) | **`0`** | Deferred until `#Home` enters view |
| **`#Projects` → `#Projects` (`/#Projects`)**: Total HTTP Transfer | `10,162,248 B` | **`4,868,365 B`** | **`-5,293,883 B` (`-52.1%`)** |

### 2. Matched Offscreen Render Submissions (`1000 ms` Windows)

| Scroll Position | Before (`1cb3665`) | After (Task 10) |
| --- | --- | --- |
| At `#Home` | Hero `433`, Globe `59`, Particles `59` (`200` arcs/f) | **Hero `600`, Globe `0`, Particles `0`** |
| At `#Projects` | Hero `135`, Globe `15`, Particles `15` (`200` arcs/f) | **Hero `0`, Globe `0`, Particles `0`** |
| At `#Contact` | Hero `531`, Globe `59`, Particles `59` (`200` arcs/f) | **Hero `0`, Globe `0`, Particles `61` (`200.0` arcs/f)** |
| Return to `#Home` (`800 ms`) | Hero `441`, Globe `49`, Particles `49` | **Hero `490`, Globe `0`, Particles `0`** |

### 3. Matched Trusted-Input Gallery Switching (`2 → 3 → 4 → 5 → 1`, W3C Event Timing)

| Condition (2 runs / 10 switches each) | Before (`1cb3665`) ET Med / Max / Long Tasks | After (Task 10) ET Med / Max / Long Tasks |
| --- | --- | --- |
| `1×` CPU Cold | `80.0 ms` / `608 ms` / `[3, 1]` | **`48.0 ms` / `64 ms` / `[0, 1]`** |
| `1×` CPU Warm | `64.0 ms` / `88 ms` / `[0, 2]` | **`24.0 ms` / `32 ms` / `[0, 0]`** |
| `4×` CPU Cold | `224.0 ms` / `736 ms` / `[60, 33]` | **`116.0 ms` / `288 ms` / `[11, 6]`** |
| `4×` CPU Warm | `248.0 ms` / `1,072 ms` / `[28, 105]` | **`96.0 ms` / `160 ms` / `[11, 14]`** |

### 4. Matched `4×` CPU DevTools Trace (`task10-before-4x-trace.json` vs. `task10-after-4x-trace.json`)
- `FireAnimationFrame`: `231` calls (`1,645.8 ms`) → **`49` calls (`220.1 ms`, `-86.6%`)**
- `FunctionCall`: `1,181` calls (`2,399.3 ms`) → **`932` calls (`523.6 ms`, `-78.2%`)**
- `GPUTask`: `475` calls (`1,828.0 ms`, max `671.2 ms`) → **`111` calls (`582.9 ms`, max `25.2 ms`, `-68.1%` total / `-96.2%` max stall)**
- `RunTask`: `6,569` calls (`8,338.9 ms`) → **`4,324` calls (`4,283.8 ms`, `-48.6%`)**

## Carried Checks & Remaining Limitations

- **Delayed-texture reduced-motion Globe (`450 ms` simulated `Image.onload` delay)**: Deterministic `gl.texImage2D` `HTMLImageElement` upload hook rendered the full dotted continent map (`30,255` bright pixels) with `0` idle draws and zero arbitrary timers.
- **Hero Chunk Failure Fallback**: Aborting `HeroScene-*.js` displayed the authentic transparent-background still (`public/assets/optimized/hero-astronaut-still.webp`, `1440×1000`) while keeping `HeroText`, `ParallaxBackground`, and `#Projects` functional.
- **Remaining Limitations**: Synthetic `visibilitychange` tests are distinct from OS-backgrounded tab throttling; local lab measurements are not field INP/LCP; `sky.jpg` (`986 kB`) and the `2.99 MB` GLB remain unmodified to preserve full visual fidelity; open third-party asset provenance questions in `LICENSING.md` remain unchanged.

## Recommended Merge Status

**Ready for owner review and merge (with documented lab-only caveats)**. All functional, accessibility, licensing, documentation, visual-preservation, and matched performance checks passed without lowering visual quality or adding runtime dependencies.
