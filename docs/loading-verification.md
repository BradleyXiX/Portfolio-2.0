# First-Visit Loading & Resilience Verification

This document records the verification architecture, repeatable commands, measured lab baselines, fault coverage, and remaining deployment checks for the portfolio first-visit reliability work on `fix/portfolio-first-visit-reliability`.

## Architecture Verified

- **Independent Pre-React Shell (`index.html` + `vite.config.js`):** Generated at dev/build time directly from canonical `src/constants/index.js` and `src/constants/aboutData.js` inside `#root` (`data-static-shell="true"`), with inline dark critical styles and `prefers-reduced-motion: reduce` support. Remains readable and usable when JS is disabled or entry JS fails, and is atomically replaced by React on commit (zero duplicate IDs). Root runtime errors are caught by `RootErrorBoundary` in `src/main.jsx`.
- **Instant First-Paint Copy & Self-Hosted Font (`HeroText.jsx`, `FlipWords.jsx`, `src/assets/fonts/`):** Essential hero copy renders immediately at `opacity: 1` with a single semantic `<h1>` and `AnimatePresence initial={false}`. Official OFL 1.1 `Funnel Display` variable Latin WOFF2 (`17.74 kB`, license bundled at `src/assets/fonts/OFL.txt`) is self-hosted and preloaded via Vite without a remote Google Fonts `@import`.
- **Artwork-Only Posters & Explicit 3D Handoff (`Hero.jsx`, `HeroScene.jsx`, `Astronaut.jsx`, `ParallaxBackground.jsx`, `globe.jsx`):**
  - Transparent RGBA artwork-only stills (`hero-astronaut-still.webp` `103.1 kB`, `hero-astronaut-still-mobile.webp` `51.2 kB`) captured directly from the 3D `Astronaut` model without UI/text/background.
  - Responsive composited backdrop (`hero-backdrop-desktop.webp` `84.0 kB`, `hero-backdrop-mobile.webp` `37.6 kB`) replaces 5 competing raw layers (`2.91 MB`) while preserving all originals in `public/assets/`.
  - `HeroScene` starts automatically after first paint. Only explicit `Save-Data` defers enhancement behind a `Load 3D scene` button; an estimated `2g` connection does not require a click. Model mount and scene creation explicitly invalidate rendering. The settled astronaut's actual mesh draw starts the poster-to-canvas fade. Reduced motion remains settled, and offscreen rendering remains paused.
  - Slow model downloads retain the poster and can complete without a fixed 20-second abandonment deadline. A visible pending scene uses demand rendering until the model is drawn; the continuous loop starts only after readiness. Actual request and WebGL errors still restore the fallback.
  - Direct `#About`, `#Projects`, and `#Contact` hash visits scroll synchronously (`useLayoutEffect` + `behavior: "instant"`) and defer all offscreen Hero backdrop, poster, chunk, and GLB requests.
- **Scoped Hosting Headers (`public/_headers`):** Keeps `/` and `/index.html` on `public, max-age=0, must-revalidate` and scopes `public, max-age=31536000, immutable` exclusively to content-hashed `/assets/*.js`, `/assets/*.css`, and `/assets/*.woff2`.

## Repeatable Commands

Run against a fresh production build (`npm run build`):

```bash
# 1. Fresh production build
npm run build

# 2. Hero artwork-only poster & staged 3D handoff regression checks
python tests/run-hero-handoff-checks.py

# 3. Canonical static fallback URLs, budget, _headers, Save-Data & first-paint checks
python tests/run-first-paint-checks.py

# 4. Consolidated Chromium + Microsoft Edge matrix, filmstrip, 11-fault & smoke verification
python tests/run-loading-verification.py
```

## Lab Verification Summary (Uncompressed Local HTTP `dist/`)

- **Browsers:** Chromium `145.0.7632.6` and Microsoft Edge `158.0.4370.45` (headless, ANGLE/D3D11, fresh contexts with empty HTTP cache for cold runs; 3 matched cold runs per timing condition).
- **Complete Initial Presentation Budget (Encoded/Gzip Estimate, incl. Backdrop & Poster):** `341.7 KiB` desktop / `245.7 KiB` mobile (within `<= 400 KiB` target).
- **Lab Medians (3 cold runs each, `CLS = 0.0` across all runs):**
  - Chromium desktop normal (`1440×1000`): shell `24.6 ms`, app commit `192.7 ms`, visual art `290.0 ms`, LCP `184 ms`.
  - Chromium desktop constrained (`1.6 Mbps / 750 kbps / 150 ms RTT`): shell `222.6 ms`, app commit `2,774.7 ms` (raw uncompressed local HTTP), visual art `5,288.9 ms`, LCP `1,008 ms`.
  - Chromium mobile constrained (`390×844`, `4× CPU`): shell `325.4 ms`, app commit `3,839.3 ms`, visual art `4,846.1 ms`, LCP `1,284 ms`.
  - Edge desktop normal (`1440×1000`): shell `95.9 ms`, app commit `459.8 ms`, visual art `637.6 ms`, LCP `436 ms`.
  - Edge desktop constrained (`1.6 Mbps / 750 kbps / 150 ms RTT`): shell `205.0 ms`, app commit `2,816.0 ms`, visual art `4,448.9 ms`, LCP `1,028 ms`.
- **Fault Matrix (11/11 PASS):** JS disabled, entry JS aborted, font aborted, `HeroScene` aborted (1 attempt), delayed GLB eventual success, rejected GLB (no retry loop), WebGL unavailable, `webglcontextlost`, hero image failure, 3× repeated refresh, leave/re-enter hero during GLB load.
- **Preserved Interactions (PASS):** Direct `#About`/`#Projects`/`#Contact` with `0` leaked hero assets, offscreen WebGL pause (`0` draws), rapid 5-panel gallery switching, About workbench disclosure nudge/reset, clipboard rejection handling, mobile drawer, and Contact typing (no submission).

## Known Limits & Pending Deployment Checks

- **Inherited Repo Lint:** `npm run lint` exits `1` due to 7 pre-existing `no-unused-vars` errors in untouched files (`Alert.jsx`, `Card.jsx`, `FlipWords.jsx`, `Project.jsx`, `ProjectDetails.jsx`, `Navbar.jsx`; down from 8 on `origin/main`). Touched files pass `npx eslint` cleanly.
- **Pending Owner Preview / Production Checks:** Local `http.server` cannot certify deployed Netlify Brotli transfer, live `_headers` enforcement, real WAN TTFB, or physical mobile/GPU hardware. Run a deployed cold-cache check on the owner's preview before merge, and verify live HTML/assets + one smoke/fault check after merge.
