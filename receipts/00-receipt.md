# 00 receipt: Verify base and isolate the portfolio work

- Branch / parent SHA: `design/portfolio-selected-work-v1` @ `20b0a2efa8e24d10eb4a6b5541ec7c032fdd57ce` (`20b0a2e`), directly descended from and verified against default branch `main` at `20b0a2e` (`origin/main`).
- Goal and result: Verified repository ancestry, remotes, runtime versions, lockfile, and package scripts. Recorded baseline lint errors (14 errors, 5 warnings) and production build outputs (Vite 7.1.1). Previewed production build locally without mutating deployments or submitting contact forms. Captured desktop (1440×1000) and mobile (390×844) projects views and boundaries, measured 320px overflow (+127px delta), audited semantic landmark gaps, inventoried projects and assets, and recorded repeatable transfer sizes and lab Web Vitals. Zero product code modified.
- Changed owned paths:
  - `receipts/00-receipt.md`
  - `receipts/baseline-measurements.json`
  - `receipts/measure_baseline.py`
  - `receipts/screenshots/desktop-1440x1000-full.png`
  - `receipts/screenshots/desktop-1440x1000-hero.png`
  - `receipts/screenshots/desktop-1440x1000-projects-boundary.png`
  - `receipts/screenshots/desktop-1440x1000-projects-contact-boundary.png`
  - `receipts/screenshots/mobile-390x844-landing.png`
  - `receipts/screenshots/mobile-390x844-projects-boundary.png`
  - `receipts/screenshots/baseline-320px-overflow.png`
  - `receipts/screenshots/baseline-320px-projects.png`
- Preserved API/console contracts:
  - Zero contact form submissions executed (`@emailjs/browser` remained untouched).
  - Zero deployment or GitHub Pages modifications.
  - Zero modifications to application source files (`src/`, `public/`, `package.json`).
  - No synthetic test runner introduced; absence of `npm test` script faithfully recorded.

## Actual Checks (commands, exits/counts)

| Check | Exact command / invocation | Exit / outcome |
| :--- | :--- | :--- |
| Git fetch & ancestry | `git fetch origin` | Exit 0; `origin/main` verified at `20b0a2e` |
| Working tree cleanliness | `git status` | Exit 0; clean, zero pre-existing unstaged or untracked changes |
| Target branch isolation | `git branch -a` / `git rev-parse HEAD` | Exit 0; currently on `design/portfolio-selected-work-v1` @ `20b0a2e` |
| Runtime & engines | `node -v` & `npm -v` | Node `v26.12.0`, npm `11.20.0` |
| Full repository lint | `npm run lint` (`eslint .`) | Exit 1; 19 problems (14 errors, 5 warnings across `src/components` and `src/sections`) |
| Production build | `npm run build` (`vite build`) | Exit 0; built in 24.90s. JS bundle: 1,337.99 kB raw (387.03 kB gzip), CSS: 36.32 kB raw (6.69 kB gzip) |
| Test suite verification | Inspection of `package.json` scripts | No `npm test` script exists; no runner added |
| Production preview & audit | `python receipts/measure_baseline.py` | Exit 0; Vite preview on port 4173, headless Chromium audit |

## Baseline Production Transfer & Lab Performance Accounting

| Metric / Resource Category | Measured Value | Analysis / Breakdown |
| :--- | :--- | :--- |
| Total Transferred Data (Initial Load) | 9,471,772 B (~9.03 MiB) | High baseline network transfer |
| Total Decoded Size (Uncompressed) | 11,026,390 B (~10.52 MiB) | Total payload expansion in browser |
| Main JS Bundle (`assets/index-*.js`) | 387,033 B transfer (387.03 kB gzip) | 1,337,988 B decoded (includes Three.js, R3F, Drei, Motion) |
| Main CSS Bundle (`assets/index-*.css`) | 6,688 B transfer (6.69 kB gzip) | 36,321 B decoded |
| HTML Document (`index.html`) | 762 B transfer | 462 B decoded |
| Hero 3D GLB Model (`tenhun_falling_spaceman_fanart.glb`) | 2,986,092 B transfer (~2.85 MiB) | Loaded via fetch for `@react-three/fiber` canvas |
| Hero Parallax Layers (`mountain-1/2/3`, `sky`, `planets`) | 3,972,788 B transfer (~3.79 MiB) | 5 large raster image assets in Hero |
| About Image (`coding-pov.png`) | 1,902,278 B transfer (~1.81 MiB) | High-resolution raster asset |
| SVG & Tech Stack Logos (40+ items) | ~340 KiB transfer | Micro-assets for tag lists |
| Lab LCP (Largest Contentful Paint) | 7,740 ms | Hero headline paragraph text paint delayed by 3D canvas init |
| Lab CLS (Cumulative Layout Shift) | 0.00209 | Stable layout (negligible shift) |
| Lab FCP (First Contentful Paint) | 1,828 ms | First visible UI content rendered |
| TTFB (Time to First Byte) | 4.2 ms | Local loopback server |

## Baseline Projects & Semantic Audit

- Project inventory (`src/constants/index.js`):
  1. **InsightScraper (SaaS Foundry)**: Live `https://insight-scraper.vercel.app/` | Source `https://github.com/BradleyXiX/Insight-Scraper` | 7 tech tags | Image: none
  2. **SupportGenius AI**: Live `https://supportgenius-ai.onrender.com/` | Source `https://github.com/BradleyXiX/SupportGeniusAI` | 3 tech tags | Image: none
  3. **Showtime**: Live `https://showtime-client-navy.vercel.app/` | Source `https://github.com/BradleyXiX/Showtime` | 4 tech tags | Image: `/assets/projects/Showtime.png` (2.50 MiB)
  4. **DataTurf**: Live `http://54.90.88.75/` | Source `https://github.com/BradleyXiX/DataTurf` | 10 tech tags | Image: none
  5. **ClearGig**: Live `http://3.84.58.16/` | Source `https://github.com/BradleyXiX/ClearGig` | 11 tech tags | Image: none
- Main & Section Semantics:
  - `<main>`: **Absent** (App is wrapped in a generic `div.container.mx-auto.max-w-7xl`).
  - `<nav>`: Present.
  - `<header>`: **Absent**.
  - `<footer>`: **Absent** (Rendered as generic section/div).
  - Headings: `<h1>` ("Hi, I'm Bradley"), `<h2>` ("About Me", "My Selected Projects", "Let's Talk").
- Keyboard Navigation:
  - 24 focusable elements across header links, about copy button, project links, contact form inputs, and footer socials.
  - Focus indicators rely on default browser outlines; no custom high-contrast focus rings present.
- 320px Viewport Overflow:
  - `clientWidth`: 320px, `scrollWidth`: 447px (`+127px` horizontal overflow).
  - 38 overflowing elements detected (caused by `FlipWords` with `whitespace-nowrap`, Cobe globe canvas figure fixed at 480px width, and parallax image scale transforms).

## Browser Route, Viewports & Screenshots

- Local environment: `http://localhost:4173`, production preview mode (`vite preview`), unthrottled loopback.
- Captured screenshots:
  - `receipts/screenshots/desktop-1440x1000-full.png` (1440×1000 full-page view)
  - `receipts/screenshots/desktop-1440x1000-hero.png` (1440×1000 hero section)
  - `receipts/screenshots/desktop-1440x1000-projects-boundary.png` (1440×1000 projects section with top boundary from About)
  - `receipts/screenshots/desktop-1440x1000-projects-contact-boundary.png` (1440×1000 projects section with bottom boundary to Contact)
  - `receipts/screenshots/mobile-390x844-landing.png` (390×844 landing view)
  - `receipts/screenshots/mobile-390x844-projects-boundary.png` (390×844 mobile projects section)
  - `receipts/screenshots/baseline-320px-overflow.png` (320px viewport demonstrating horizontal overflow)
  - `receipts/screenshots/baseline-320px-projects.png` (320px viewport projects section)
- Unverified real-device/field evidence: Local lab measurements using headless Chromium; physical mobile GPU throttling and live cellular network latency remain unmeasured field conditions.
- Next task: 01.
