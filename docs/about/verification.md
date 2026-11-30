# About Section Verification & Maintenance Summary

Consolidated verification record for the **Engineering Fieldbook** `#About` section on branch `design/portfolio-about-fieldbook-v1` (dated `2026-11-30`), comparing an isolated detached worktree build of merged `main` (`b87cf00b54e7fd58d6fb53a2f04760c34f2840a5`) against the implementation build at `f03d9485d912bb3a24835593bb634fdbb914bec5`.

## Verification Verdict by Area

| Area | Verdict | Basis |
| --- | --- | --- |
| Responsive Matrix & CSS-Clipped Overflow (`1440×1000`, `1024×768`, `390×844`, `320×800`) | **PASS** | `tests/run-task05-verification.py` in Chromium `145.0.7632.6` (`--use-gl=angle --use-angle=d3d11`): `0px` doc overflow, `0` CSS-clipped panel overflows, unobscured `#About` heading (`+62px` desktop / `+50px` mobile), all preserved components active (`1` Globe, `4` Cards, `20` orbit icons, `1` CopyEmailButton, `coding-pov.webp` loaded). |
| Workbench Drag, Keyboard/Touch Arrangement & Reset | **PASS** | `tests/run-task03-interactions.py`: verified centered resting breathing room (`>= 6px` all sides including tape), pointer drag (`+80px`), keyboard/touch `"Arrange notes"` nudge (`+24px`), `Reset notes` focus and DOM identity preservation, and `1440 → 320px` `ResizeObserver` bounds clamping. |
| `CopyEmailButton` Async, Latest-Request-Wins & Real React Unmount | **PASS** | `tests/run-task03-interactions.py` + real React 19 `createRoot` + `<StrictMode>` harness in `tests/run-task05-verification.py`: verified exact `"BradJohn70@gmail.com"` payload, rejected/unavailable fallbacks, latest-request-wins stale rejection guard, `clearTimeout(resetTimerId)` on conditional React unmount, and post-unmount settlement blocking on `root.unmount()` (`0` console/page errors). |
| Offscreen / Hidden / Reduced-Motion Lifecycle | **PASS** | `0` offscreen Globe/Hero/Particle/Orbit work at `#Home`/`#About`/`#Projects`/`#Contact`; synthetic `visibilitychange` pauses/resumes Globe (`43 → 0 → 43`) and Orbits (`20 → 0 → 20`); `450 ms` delayed Cobe texture under `prefers-reduced-motion: reduce` renders continent map (`10,397` bright px) with `0` idle draws. |
| Bundle & Matched Lab Performance (`b87cf00` vs. `f03d948`) | **PASS** | `0` new runtime deps/assets; incremental About gzip `+5.65 kB` (`<= 8 KiB` target); direct `/#About` transfer `-43.0%` (`8.97 → 5.12 MB`, `0` Hero chunk / `0` GLB); `4×` CPU in-viewport About long tasks reduced `7 → 1` (`-85.7%`); `4×` CPU gallery switch `GPUTask` reduced `-29.3%` (`984.9 → 696.3 ms`). |
| Repo-Wide Lint, Field INP, Physical Mobile & WCAG Certification | **QUALIFIED / UNVERIFIED** | Touched files `About.jsx`, `AboutWorkbench.jsx`, `CopyEmailButton.jsx`, `globe.jsx`, `Frameworks.jsx`, `Hero.jsx`, `Footer.jsx`, `aboutData.js`, `index.js` have `0` lint errors; full `npm run lint` still exits `1` with `8` inherited errors (down from `9` at `b87cf00`: `6` `motion.*` JSX false positives including `Card.jsx` & `Navbar.jsx`, plus `2` legacy `Project*.jsx` unused vars). Local lab Chromium measurements are not field INP, physical mobile device testing, or third-party WCAG/security certification. |

## Matched Build & Transfer Comparison (`b87cf00` vs. `f03d948`)

*Compression distinction: Vite reports zlib default gzip (`10.19 kB` CSS / `132.20 kB` JS); Python `gzip` level 9 reports `10,103 B` CSS / `131,556 B` JS; loopback `127.0.0.1` `ThreadingHTTPServer` serves uncompressed HTTP bytes.*

| Metric (`1440×1000`, Chromium `145.0.7632.6`, `--use-gl=angle --use-angle=d3d11`) | Baseline (`b87cf00`) | Current (`f03d948`) | Delta |
| --- | --- | --- | --- |
| Entry CSS + JS (Vite gzip) | `8.29 + 128.43 = 136.72 kB` | `10.19 + 132.20 = 142.39 kB` | **`+5.67 kB`** (`+5.65 kB` vs. Task 00) |
| Direct `/#About` Cold Total HTTP Transfer | `8,973,927 B` (`1` Hero chunk, `1` GLB) | **`5,116,888 B`** (`0` Hero chunk, `0` GLB) | **`-3,857,039 B` (`-43.0%`)** |
| Direct `/#About` Cold LCP / CLS (Run 1) | `2604 ms` / `0.00009` (`scrollY=0`) | **`1076 ms`** / `0.08661` (`scrollY=1048`) | `-58.7%` LCP (CLS `< 0.1`, font swap at `#About`) |
| Root (`/`) Cold Total HTTP Transfer | `8,973,927 B` | `9,222,455 B` (`coding-pov.webp` lazy-fetched) | `+248.5 kB` (entry + updated SVG logos) |
| In-Viewport About Interactions (`1×` CPU) | ET med `40 ms` / max `88 ms` / `0` LTs | **ET med `40 ms` / max `48 ms` / `0` LTs** | `-45.5%` max event duration |
| In-Viewport About Interactions (`4×` CPU) | ET med `72 ms` / max `88 ms` / `7` LTs (`557 ms` max) | **ET med `48 ms` / max `80 ms` / `1` LT (`70 ms`)** | `-33.3%` median, `-85.7%` long tasks |
| `#Projects` Gallery Switch (`4×` CPU, `2→3→4→5→1`) | ET med `128 ms` / max `320 ms` / `20` LTs | **ET med `96 ms` / max `272 ms` / `12` LTs** | Improved (`Frameworks` paused offscreen) |
| `4×` CPU Trace (`GPUTask` total / max) | `140` calls (`984.9 ms`, max `70.1 ms`) | **`128` calls (`696.3 ms`, max `26.3 ms`)** | `-29.3%` total / `-62.5%` max GPU stall |

## Maintenance & Component Contracts

- **Single data source**: All About copy, credentials, stack groups, and links live in [`src/constants/aboutData.js`](../../src/constants/aboutData.js), reusing `CONTACT_EMAIL`, `mySocials`, and `myProjects` from [`src/constants/index.js`](../../src/constants/index.js).
- **Optional props compatibility**: `Card` (`x`, `y`, `rotate`, `dragConstraints`, `className`, `children`, `ref`), `Globe` (`canvasClassName`), `Frameworks` (`skills`, `compact`, `decorative`, `className`), and `CopyEmailButton` (`email`, `idleLabel`, `copiedLabel`, `errorMessage`, `className`) all preserve backwards-compatible defaults.
- **Shared `mySocials` & Footer**: Updating `mySocials` updates both the About contact strip (GitHub, LinkedIn, WhatsApp) and [`src/sections/Footer.jsx`](../../src/sections/Footer.jsx) (all four including X). `github.svg` in `public/assets/logos/` is monochrome black and uses `invertIcon: true` in Footer.
- **Hero activity policy**: [`src/sections/Hero.jsx`](../../src/sections/Hero.jsx) uses `rootMargin: "0px"` so `#Home` stays deferred and idle when completely above the viewport at natural `#About` spacing (`5rem` mobile / `7.5rem` desktop) without artificial spacing or timers.
