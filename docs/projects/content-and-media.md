# Project Content and Media Documentation

This document records the verified stories, live deployment evidence, and preview imagery metadata for Bradley Chiwo's five featured projects in Portfolio-2.0.

## Verified Destination & Architecture Matrix

| # | Project Name | Category | Source Repository (Commit) | Configured Live URL | Verification Date | Checked Status | Evidence Source & Mode |
|---|---|---|---|---|---|---|---|
| 1 | **InsightScraper (SaaS Foundry)** | B2B Lead Discovery & Signal Extraction | `https://github.com/BradleyXiX/Insight-Scraper` (`9871a7fdf7d0e259b766270d7dc2788156c1f316`) | `https://insight-scraper.vercel.app/` | 2026-11-27 | 200 OK | Public read-only demo view (`Insight-Scraper/docs/assets/demo-desktop.png`) |
| 2 | **SupportGenius AI** | Document Q&A & Support Console | `https://github.com/BradleyXiX/supportgeniusai` (`970fa1c530b15ecde16268f3626a8f0034d66c18`) | `https://supportgenius-ai.onrender.com/` | 2026-11-27 | Preserved (Render cold-start timeout) | Operator console test run (`SupportGeniusAI/docs/design-v3/screenshots/console-answered-1440.png`) |
| 3 | **Showtime** | Entertainment Ticketing & Reservations | `https://github.com/BradleyXiX/showtime` (`fa079aa12c2d67d8133d5a422679fbd0a661e0f2`) | `https://showtime-client-navy.vercel.app/` | 2026-11-27 | 200 OK | Live production capture at 1440×1000 cropped to 1440×900 |
| 4 | **DataTurf** | Sports Analytics & Data Aggregation | `https://github.com/BradleyXiX/dataturf` (`873b4bafd404ad9084a678899d7cfdbee1b79165`) | `https://data-turf.vercel.app/?demo=true` | 2026-11-27 | 200 OK | Direct live navigation to `/?demo=true` loaded EPL sample snapshot (1440×1000 cropped to 1440×900) |
| 5 | **ClearGig** | Contract Estimation & FinOps Modeling | `https://github.com/BradleyXiX/Cleargig` (`4d85113fe09b8f0cb6ac9b5de0de3cf6723e211d`) | `https://clear-gig.vercel.app/showcase` | 2026-11-27 | 200 OK | Native public showcase capture (`ClearGig/docs/design-v2/evidence/showcase-desktop-1440.png`) |

---

## Technical Corrections & Implementation Grounding

### 1. InsightScraper
- **Distinction of Built vs Scaffolded**:
  - Built: Local and operator lead extraction across queries/locations using Playwright (`backend/scrapers/`), measured website signals (mobile load time in Chromium, HTTPS, chat widget presence, and website availability), deterministic template-driven outreach email synthesis, and `/demo` sample inspection.
  - Scaffolded: Multi-tenant Clerk isolation, Postgres RLS, and Stripe billing/webhook structures are scaffolded in the repository. Removed claims of active AWS Lambda production serverless deployment and live giga-scale production billing.
- **Preview Image**: Shows the read-only sample dashboard at `/demo` with masked contact details and visible signal weakness badges.

### 2. SupportGenius AI
- **Session Architecture & RAG Grounding**:
  - Runtime: Node.js + Express 5 serving vanilla JavaScript Signal Desk client.
  - State & Sessions: Session-managed via signed HTTP-only cookies and an in-memory session store (`server/session/store.js`). Not a stateless console; provides explicit session creation and reset via `POST /session` (`server/routes/session.js`).
  - Vector Retrieval: Document knowledge is retrieved via local in-memory embeddings and cosine similarity scoring. Removed the "Vector Databases" badge in favor of accurate local in-memory vector search.
  - Multi-Provider: Configurable server-side provider options for OpenAI, Google Gemini, and local Ollama (`server/services/llm.js`). Model versions are configured by server environment variables rather than hardcoded `gemini-1.5-flash` or an operator UI selector.
  - Operator Boundaries: Removed unsupported claims of UI temperature sliders, latency tracking, and autonomous tool/database mutations.

### 3. Showtime
- **Booking Concurrency & Controller Verification**:
  - Source Path: `server/controllers/bookingController.js` (`createBooking`).
  - Implementation: Uses Mongoose session transactions (`await session.withTransaction(...)`) with an explicit pre-check (`showData.occupiedSeats[seat]`) before marking seats occupied and creating the Booking record. If any seat is taken, it rolls back by throwing an error.
  - Removed claims of "MongoDB transactional aggregation pipelines" and unmeasured high-concurrency performance claims.

### 4. DataTurf
- **Owner Update & Authentic Demo Preview**:
  - Primary Destination: Updated to `https://data-turf.vercel.app/?demo=true` per owner direction.
  - Preview State: Direct navigation to `/?demo=true` settles cleanly into the EPL sample data view, rendering the Premier League Standings table, completed match evidence cards, and top banner indicating demo mode.
  - Scope: Removed unmeasured "sub-second navigation" speed promises. Accurately described Python scraping, Next.js tables/cards, head-to-head comparison modal, and defensive handling when upstream live providers are unavailable.

### 5. ClearGig
- **Scoping & FinOps Grounding**:
  - Scoping: 5-step estimate wizard with client draft reuse and partial-save recovery locks (`localStorage` + draft states). Not an authenticated client-session recovery system.
  - FinOps View: Models hypothetical contractor fee projections against assumed cloud-spend savings (`/projects/[id]` audit tab and `/projects/[id]/document?variant=audit`). Removed claims of live cloud telemetry ingestion or hourly labor-rate modeling.
  - Showcase: Price-free route at `/showcase` displaying workstream breakdown and sample estimate calculations without currency figures.

---

## Preview Imagery Asset Inventory

All project preview assets are encoded as WebP files at a standardized 16:10 aspect ratio (1440×900) cropped from desktop viewports (1440×1000):

| File | Format | Width × Height | Aspect Ratio | Encoded Media File Size | Mode & Capture Provenance | Matching Alt Text Content |
|---|---|---|---|---|---|---|
| `public/assets/projects/insight-scraper.webp` | WebP | 1440 × 900 | 16:10 | 57,886 B (56.5 KiB) | Sample fixture capture from `Insight-Scraper/docs/assets/demo-desktop.png` | InsightScraper demo view showing ranked local business leads with measured speed and signal weakness chips |
| `public/assets/projects/supportgenius-ai.webp` | WebP | 1440 × 900 | 16:10 | 41,964 B (41.0 KiB) | Test console capture from `SupportGeniusAI/docs/design-v3/screenshots/console-answered-1440.png` | SupportGenius AI Signal Desk console showing operator interface with active customer inquiry and grounded answer dialogue |
| `public/assets/projects/showtime.webp` | WebP | 1440 × 900 | 16:10 | 113,894 B (111.2 KiB) | Live browser capture from `https://showtime-client-navy.vercel.app/` | Showtime movie reservation interface displaying featured-film hero banner, active screening dates, and movie cards |
| `public/assets/projects/dataturf.webp` | WebP | 1440 × 900 | 16:10 | 54,588 B (53.3 KiB) | Live browser capture from `https://data-turf.vercel.app/?demo=true` (captured 2026-11-27 via Playwright) | DataTurf sports studio demo view displaying top sample notification banner, stadium graphic, and head-to-head matchup selectors |
| `public/assets/projects/cleargig.webp` | WebP | 1440 × 900 | 16:10 | 45,700 B (44.6 KiB) | Native showcase capture from `ClearGig/docs/design-v2/evidence/showcase-desktop-1440.png` | ClearGig showcase screen displaying public headline, scope calculation methodology, and interactive sample scenario cards |

**Total Encoded Media File Size**: 314,032 bytes (306.7 KiB), well within the 650 KiB project image budget (all $\le 120\text{ KiB}$ individually).
**Preserved Original Files**: `public/assets/projects/Showtime.png` is preserved intact at 2,617,120 bytes.
