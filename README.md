# Bradley Chiwo — Software Developer Portfolio

Personal engineering portfolio built with React, Vite, and Tailwind CSS, showcasing full-stack web applications across workflow automation, document retrieval, ticketing, sports analytics, and project scoping.

- **Live Portfolio**: [bradleychiwo.netlify.app](https://bradleychiwo.netlify.app/) *(published site; branch redesign changes go live after merge/deploy)*
- **Contact**: [BradJohn70@gmail.com](mailto:BradJohn70@gmail.com) · [GitHub](https://github.com/BradleyXiX) · [LinkedIn](https://www.linkedin.com/in/bradley-john-chiwo/)

![Revised Selected Work editorial gallery showing the unobscured Featured Engineering Projects heading, InsightScraper expanded, and four collapsed project rails on desktop](docs/assets/projects-gallery-preview.webp)

*Verified desktop capture (`1440×1000`, local production build on `design/portfolio-selected-work-v1` tested above commit `f66bc17`); see [docs/projects/verification.md](docs/projects/verification.md).*

## Selected Work

Each featured application is maintained in its own repository under its own license and media rights. This portfolio repository contains only concise project summaries and curated preview imagery; see [docs/projects/content-and-media.md](docs/projects/content-and-media.md) for source commits and media provenance.

| # | Project | Focus & Verified Implementation | Links |
| --- | --- | --- | --- |
| 01 | **InsightScraper (SaaS Foundry)** | B2B lead discovery using Playwright scrapers, measured website signals (mobile load time, HTTPS, chat widget presence, availability), rule-template outreach drafts, and a read-only `/demo` sample view; Next.js + FastAPI structure with scaffolded multi-tenant/billing layers. | [Source](https://github.com/BradleyXiX/Insight-Scraper) · [Live](https://insight-scraper.vercel.app/) |
| 02 | **SupportGenius AI** | Node.js and Express 5 Signal Desk console performing local in-memory vector embedding search (cosine similarity) over indexed business documents, signed cookie-backed sessions (`POST /session` reset), and server-configured OpenAI, Gemini, or Ollama providers. | [Source](https://github.com/BradleyXiX/supportgeniusai) · [Live (Render)](https://supportgenius-ai.onrender.com/) |
| 03 | **Showtime** | Full-stack movie discovery and seat reservation app with hall seating grids, admin schedule controls, Stripe Checkout integration, and Mongoose `withTransaction` occupancy checks to guard against duplicate bookings. | [Source](https://github.com/BradleyXiX/showtime) · [Live](https://showtime-client-navy.vercel.app/) |
| 04 | **DataTurf** | Sports analytics dashboard built with Next.js (App Router), PostgreSQL, and Python ingestion pipelines featuring sortable standings, match traces, head-to-head comparison modal, and an explicit bundled EPL demo route. | [Source](https://github.com/BradleyXiX/dataturf) · [Live Demo](https://data-turf.vercel.app/?demo=true) |
| 05 | **ClearGig** | Contractor estimation and illustrative FinOps modeling tool featuring a 5-step scoping wizard with local draft recovery, milestone/margin calculators, audit projection views, and a price-free public `/showcase`. | [Source](https://github.com/BradleyXiX/Cleargig) · [Showcase](https://clear-gig.vercel.app/showcase) |

*Note: SupportGenius AI is hosted on Render and may experience cold-start delays when idle.*

## Engineering Decisions

- **Data-driven Case-Study Theater & System X-Ray**: Project metadata, links, `proofMetrics`, `deployment` telemetry, and 4-node `xray` subsystem schemas are defined in [`src/constants/index.js`](src/constants/index.js) and rendered through [`src/sections/Projects.jsx`](src/sections/Projects.jsx), [`src/components/ProjectCaseStudyTheater.jsx`](src/components/ProjectCaseStudyTheater.jsx), and [`src/components/ProjectSystemXRay.jsx`](src/components/ProjectSystemXRay.jsx).
- **12-column command rail + single-tree responsive layout**: Scoped styles in [`src/sections/projects-gallery.css`](src/sections/projects-gallery.css) pair a horizontal tab strip (`< 1024px`) or 4-column index rail (`>= 1024px`) with an 8-column stage featuring a `[Live UI | System X-Ray]` mode switch, visual SVG tech stack dock, and native `<details>` implementation notes.
- **Accessible tablist, pre-warming & reduced motion**: Rail triggers implement ARIA `tablist`/`tab` keyboard navigation (`Arrow*`/`Home`/`End`) and image preloading on hover/focus; Render-hosted `SupportGenius AI` passively pre-warms once `#Projects` approaches the viewport. Stage tilt uses fine-pointer `useMotionValue`/`useSpring` with zero React re-renders, and `prefers-reduced-motion` disables tilt, shared-layout springs, and schematic signal pulses.
- **Media loading & fallback**: Project previews are standardized `1440×900` (`16:10`) WebP captures under `public/assets/projects/` with explicit `width`/`height` attributes, eager loading on the initial panel, lazy/hover-preloaded switching, `object-fit: cover` framing, and an inline fallback state if an image fails to load.
- **About engineering fieldbook**: [`src/sections/About.jsx`](src/sections/About.jsx) and [`src/sections/about-fieldbook.css`](src/sections/about-fieldbook.css) present grounded profile copy, education/certification details, a contained Cobe `Globe`, a Motion-draggable `Card` workbench with native `"Arrange notes"` keyboard/touch controls (`AboutWorkbench`), grouped stack copy alongside `Frameworks` orbits, and a ruled contact strip with an async, unmount-safe `CopyEmailButton`. See [docs/about/content-and-evidence.md](docs/about/content-and-evidence.md) and [docs/about/verification.md](docs/about/verification.md).

## Local Development

### Prerequisites

- **Node.js**: `^20.19.0 || >=22.12.0` (matching installed Vite `7.1.1` engine requirements; tested locally on Node `v26.12.0`).
- **npm**: bundled with Node.js.

### Setup & Commands

```sh
git clone https://github.com/BradleyXiX/Portfolio-2.0.git
cd Portfolio-2.0
npm ci
```

| Command | Purpose |
| --- | --- |
| `npm run dev` | Start the Vite development server |
| `npm run lint` | Run ESLint across the repository |
| `npm run build` | Create a production bundle in `dist/` |
| `npm run preview` | Preview the built `dist/` bundle locally |

### Contact Form Configuration

The contact section ([`src/sections/Contact.jsx`](src/sections/Contact.jsx)) uses `@emailjs/browser` to submit messages directly from the browser. Client-side EmailJS identifiers are public routing values rather than private server keys, and are intentionally not duplicated here. Local forks require your own authorized EmailJS service, template, and public key configuration to deliver mail; avoid submitting live form requests during local testing.

## Documentation & Provenance

- [docs/about/content-and-evidence.md](docs/about/content-and-evidence.md) — Grounded About credentials, capability-to-project evidence, normalized contacts, and asset boundaries.
- [docs/about/verification.md](docs/about/verification.md) — Consolidated About verification matrix, real React unmount checks, and matched before/after lab performance.
- [docs/projects/README.md](docs/projects/README.md) — Projects gallery architecture, data schema, and maintenance guide.
- [docs/projects/content-and-media.md](docs/projects/content-and-media.md) — Verified project commits, live link audit, and preview image inventory.
- [docs/projects/verification.md](docs/projects/verification.md) — Consolidated Task 06 browser matrix, reduced-motion checks, and lab performance measurements.
- [LICENSING.md](LICENSING.md) — Scope of the MIT grant, explicit asset exclusions, and open provenance notes.
- [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) — Upstream MIT notices, 3D model attribution, font license, and adapted UI component records.

## License & Third-Party Credits

Original source code and technical documentation authored by Bradley Chiwo are released under the [MIT License](LICENSE). Personal identity, career narrative, brand logos, project showcase screenshots, background artwork, and third-party components or models are excluded from the MIT grant and remain subject to their respective rights (see [LICENSING.md](LICENSING.md)).

Key third-party attributions preserved in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md):

- **3D Astronaut Model**: *"Tenhun Falling spaceman (FanArt)"* by [`wallmasterr`](https://sketchfab.com/wallmasterr) on [Sketchfab](https://sketchfab.com/3d-models/tenhun-falling-spaceman-fanart-9fd80b6a259f41fd99e6f56eee686dc5), licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) (integrated and modified for React Three Fiber in [`src/components/Astronaut.jsx`](src/components/Astronaut.jsx); underlying fan-art rights remain uncertified).
- **Adapted UI Components & Libraries**: Includes adapted components from Magic UI (MIT), the `cobe` globe engine (MIT), and Aceternity UI patterns (standalone terms unverified), alongside React, Vite, Tailwind CSS, Three.js, and Motion for React.

## Contact

For software engineering opportunities or implementation work, reach out via [BradJohn70@gmail.com](mailto:BradJohn70@gmail.com), [LinkedIn](https://www.linkedin.com/in/bradley-john-chiwo/), or [GitHub](https://github.com/BradleyXiX).
