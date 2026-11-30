# About Content, Credentials, and Evidence

This document records the grounded personal details, capability-to-project evidence mapping, normalized professional contact links, and asset/licensing boundaries for the About section in `Portfolio-2.0`.

## 1. Confirmed Personal Details & Credentials

| Item | Approved Public Copy | Basis & Limitations |
| --- | --- | --- |
| Public Name | `Bradley Chiwo` | Supplied full name: Bradley John Chiwo. |
| Education | `B.Sc. Software Engineering · USIU-Africa · expected 2027` | Confirmed by the owner. Does not support a "senior software engineer" title. |
| Cloud Certification | `AWS Certified Cloud Practitioner` (`View certificate`) | Owner-supplied PDF inspected via Drive during redesign planning: names `Bradley Chiwo`, issued `17 Oct 2025`, expires `17 Oct 2028`. Linked to `https://drive.google.com/file/d/1lX7ombsBq_W4ANiqEtVVGHfA9RCsvh45/view`. |
| Pursued Certifications | *Omitted from rendered UI* | In-progress exams (e.g., Developer Associate, Solutions Architect) are not earned credentials and are excluded. |
| Employment / Testimonials | *Omitted from rendered UI* | Unused template placeholder exports (`experiences`, `reviews`) were removed from `src/constants/index.js` after confirming zero consumers; no synthetic work history or client testimonials were substituted. |

**Credential & Verification Boundaries**:
- No independent AWS registry audit or third-party identity verification is claimed.
- The certificate PDF is linked externally rather than downloaded into or republished by this repository, and the credential ID is intentionally omitted from code, UI, and documentation.
- No fabricated AWS badge/seal or expiration countdown is used.

---

## 2. Capability-to-Project Evidence Mapping

Plain-language About capabilities map to the five documented public repositories recorded in [`docs/projects/content-and-media.md`](../projects/content-and-media.md):

| About Capability / Stack Group | Grounded Project Evidence | Explicit Scope Boundaries |
| --- | --- | --- |
| **Interfaces** (`React`, `Next.js`, `TypeScript`) | **ClearGig** (`4d85113`, 5-step guided estimate wizard & `/showcase`), **DataTurf** (`873b4ba`, Next.js App Router standings & matchup comparison), **Showtime** (`fa079aa`, React seat selection & booking portal). | Demonstrates built UI workflows and public demo/showcase routes; does not imply unmeasured speed SLAs or third-party accessibility certification. |
| **Services** (`Node.js / Express`, `FastAPI`, `PostgreSQL`) | **SupportGenius AI** (`970fa1c`, Node.js + Express 5 API with signed HTTP-only cookie sessions and `POST /session` reset), **InsightScraper** (`9871a7f`, Next.js + FastAPI structure), **Showtime** (`fa079aa`, Express controllers + Mongoose `withTransaction` seat checks), **DataTurf** (`873b4ba`, PostgreSQL standings storage). | Multi-tenant Clerk isolation, Postgres RLS, and Stripe billing webhooks in InsightScraper are scaffolded rather than live production billing. No blanket live AWS serverless or all-project security certification is claimed. |
| **AI & data** (`Document retrieval`, `Playwright`, `Python`) | **SupportGenius AI** (`970fa1c`, in-memory vector embeddings + cosine similarity over indexed documents with server-configured OpenAI, Gemini, or local Ollama providers), **InsightScraper** (`9871a7f`, Playwright lead scraping, measured site signals, deterministic outreach templates), **DataTurf** (`873b4ba`, Python stats ingestion with EPL demo fallback). | Document retrieval does not guarantee zero hallucinations or autonomous customer/database mutations. Local Ollama support is a configurable provider option, not a system-wide privacy guarantee. |
| **Workbench (`01 Scope → 04 Handover`)** | Describes Bradley's intended working process across scoping, focused implementation, review, and handover notes. | Represents an engineering working approach rather than a paid-engagement SLA, delivery-speed guarantee, or client-count claim. |

---

## 3. Normalized Professional Contact Contract

Single source of truth defined in `src/constants/index.js` (`CONTACT_EMAIL`, `mySocials`) and reused by `src/constants/aboutData.js` and `src/sections/Footer.jsx`:

| Channel | Normalized Destination / Payload | Usage | Status |
| --- | --- | --- | --- |
| Email (`mailto:` & clipboard) | `BradJohn70@gmail.com` | About primary CTA (`mailto:BradJohn70@gmail.com`) and `CopyEmailButton` exact payload | Owner-supplied; normalized from `BradJohn70@Gmail.com` |
| GitHub | `https://github.com/BradleyXiX` | About contact strip + Footer (`mySocials`, using `/assets/logos/github.svg`) | Owner-supplied |
| LinkedIn | `https://www.linkedin.com/in/bradley-john-chiwo/` | About contact strip + Footer (`mySocials`) | Owner-supplied |
| WhatsApp | `https://wa.me/254703966756` | About contact strip + Footer (`mySocials`) | Owner-supplied; normalized from local `0703966756` to country-coded `254703966756` |
| X | `https://x.com/Bradley_John11` | Footer (`mySocials`) | Owner-supplied; corrected label from `Instagram` to `X` |

*(No automated contact form submissions, emails, or WhatsApp messages are sent during verification.)*

---

## 4. Asset Verification & Licensing Boundaries

- **`public/assets/logos/postgresql-logo`**: Verified as an extensionless `28,390 B` JPEG (`JFIF` magic bytes), referenced by `myProjects` in `src/constants/index.js`. Left untouched (no speculative `.svg` rename).
- **`public/assets/logos/github.svg`**: Existing `3,133 B` monochrome black SVG reused for GitHub in `mySocials` (rendered with CSS `invert` on the dark footer canvas so it remains legible without introducing a new asset).
- **`public/assets/optimized/coding-pov.webp`**: Existing `1,423,300 B` (`1328×813`) lossless WebP illustration retained as a decorative detail reference; it is an illustration, not a photograph of Bradley's workspace.
- **Licensing (`LICENSING.md`)**: Personal biography, contact details, third-party brand logos (`public/assets/logos/`, `public/assets/socials/`), and tutorial/stock background illustrations (`coding-pov.*`) remain explicitly excluded from the repository's MIT code grant.
