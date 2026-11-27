# Project Content and Media Documentation

This document records the verified stories, live deployment evidence, and preview imagery metadata for Bradley Chiwo's five featured projects in Portfolio-2.0.

## Verified Destination & Architecture Matrix

| # | Project Name | Category | Source Repository | Configured Live URL | Verification Date | Checked Status | Evidence Source |
|---|---|---|---|---|---|---|---|
| 1 | **InsightScraper (SaaS Foundry)** | Full-Stack B2B SaaS & Data Mining | `https://github.com/BradleyXiX/Insight-Scraper` | `https://insight-scraper.vercel.app/` | 2026-11-27 | 200 OK | `Insight-Scraper/docs/assets/demo-desktop.png` |
| 2 | **SupportGenius AI** | AI Operator Desk & Document Intelligence | `https://github.com/BradleyXiX/supportgeniusai` | `https://supportgenius-ai.onrender.com/` | 2026-11-27 | Preserved (Render spin-up cold start timeout) | `SupportGeniusAI/docs/design-v3/screenshots/console-answered-1440.png` |
| 3 | **Showtime** | Full-Stack Entertainment Ticketing | `https://github.com/BradleyXiX/showtime` | `https://showtime-client-navy.vercel.app/` | 2026-11-27 | 200 OK | Live capture at 1440×1000; preserved `Showtime.png` original |
| 4 | **DataTurf** | Sports Analytics & Data Aggregation | `https://github.com/BradleyXiX/dataturf` | `https://data-turf.vercel.app/` | 2026-11-27 | 200 OK | Live capture at 1440×1000 |
| 5 | **ClearGig** | Contract Estimation & FinOps Modeling | `https://github.com/BradleyXiX/Cleargig` | `https://clear-gig.vercel.app/showcase` | 2026-11-27 | 200 OK | `ClearGig/docs/design-v2/evidence/showcase-desktop-1440.png` |

---

## Technical Corrections & Scope Grounding

### SupportGenius AI
- **Previous Unverified Claims**: Autonomous tool execution, database mutation approval, Python backend architecture, zero-hallucination guarantees.
- **Actual Verified Architecture**:
  - Runtime: Node.js + Express 5 with vanilla JavaScript Signal Desk client.
  - LLM Orchestration: Multi-provider support for OpenAI (`gpt-4o-mini`), Google Gemini (`gemini-1.5-flash`), and local Ollama (`llama3.2`).
  - Retrieval: Document-grounded RAG utilizing local in-memory cosine similarity embeddings over indexed business knowledge documents.
  - Safe Operating Boundary: Operator Q&A desk with context clearing, temperature adjustments, and latency tracking. No automated tool mutations or autonomous database writes.

### ClearGig
- **Previous Unverified Claims**: AWS EC2 cloud microservice deployments, historical telemetry ingestion, automated AWS billing management.
- **Actual Verified Architecture**:
  - Runtime: Next.js 16 (App Router) frontend, Express 5 backend, Prisma ORM, PostgreSQL database.
  - Scoping Features: 5-step estimate wizard with client draft reuse, contingency margins, and risk adjustments.
  - FinOps Capabilities: Scenario cost projection modeling for contract labor and infrastructure overhead (illustrative financial modeling rather than historical AWS telemetry).
  - Public Route: Price-free showcase at `/showcase` explaining estimation architecture.

---

## Preview Imagery Asset Inventory

All project preview assets are encoded in modern WebP format with a standardized 16:10 aspect ratio (1440×900) cropped from 1440×1000 viewports, maintaining a strict individual budget ($\le 120\text{ KiB}$) and collective budget ($\le 650\text{ KiB}$).

| File | Format | Width × Height | Aspect Ratio | File Size | Quality | Source Provenance |
|---|---|---|---|---|---|---|
| `public/assets/projects/insight-scraper.webp` | WebP | 1440 × 900 | 16:10 | 57,886 B (56.5 KiB) | 82 | Native desktop capture from `Insight-Scraper/docs/assets/demo-desktop.png` |
| `public/assets/projects/supportgenius-ai.webp` | WebP | 1440 × 900 | 16:10 | 41,964 B (41.0 KiB) | 82 | Operator console capture from `SupportGeniusAI/docs/design-v3/screenshots/console-answered-1440.png` |
| `public/assets/projects/showtime.webp` | WebP | 1440 × 900 | 16:10 | 113,894 B (111.2 KiB) | 82 | Direct live browser viewport capture from `https://showtime-client-navy.vercel.app/` |
| `public/assets/projects/dataturf.webp` | WebP | 1440 × 900 | 16:10 | 19,808 B (19.3 KiB) | 82 | Direct live browser viewport capture from `https://data-turf.vercel.app/` |
| `public/assets/projects/cleargig.webp` | WebP | 1440 × 900 | 16:10 | 45,700 B (44.6 KiB) | 82 | Native showcase capture from `ClearGig/docs/design-v2/evidence/showcase-desktop-1440.png` |

**Total Media Transferred/Stored**: 279,252 bytes (272.7 KiB), well within the 650 KiB project image budget.  
**Preserved Prior Assets**: `public/assets/projects/Showtime.png` (2,778,168 B) remains preserved intact in the repository.
