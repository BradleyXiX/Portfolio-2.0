# Projects Case-Study Theater Maintenance Guide

This guide documents the architecture, data contract, media standards, and motion invariants of the **Selected Work** Case-Study Theater (`#Projects`).

For verified project source commits, destination checks, and preview image provenance, see [content-and-media.md](content-and-media.md).

## Owned Files

| File | Responsibility |
| --- | --- |
| [`src/constants/index.js`](../../src/constants/index.js) | `myProjects` data array (stories, links, `proofMetrics`, `deployment` telemetry, `xray` subsystem nodes, `tags`, and image metadata) |
| [`src/sections/Projects.jsx`](../../src/sections/Projects.jsx) | Section wrapper, single-active selection state (`activeProjectId`), `#Projects` hash scroll handling, and passive Render pre-warming |
| [`src/components/ProjectCaseStudyTheater.jsx`](../../src/components/ProjectCaseStudyTheater.jsx) | ARIA roving tablist index rail, 3D perspective stage shell, `[Live UI | System X-Ray]` toggle, ruled proof metrics, visual SVG stack dock, and `Implementation notes` disclosure |
| [`src/components/ProjectSystemXRay.jsx`](../../src/components/ProjectSystemXRay.jsx) | Interactive 4-node (`N01`–`N04`) architecture schematic with SVG signal bus and live subsystem spec inspector |
| [`src/sections/projects-gallery.css`](../../src/sections/projects-gallery.css) | Scoped responsive 12-column Case-Study Theater and System X-Ray styles, concentric radii, and `prefers-reduced-motion` overrides |
| `public/assets/projects/*.webp` | Standardized `1440×900` (`16:10`) project preview imagery |

## Project Entry Contract

Each item in `myProjects` (`src/constants/index.js`) follows this shape:

- `id`: Stable numeric identifier (`1`–`5`), used for `project-trigger-{id}` and ARIA `tabpanel` linkage.
- `title`, `shortTitle`, `category`, `railTag`, `hostDisplay`: Project names, domain label, compact rail proof tag, and stage chrome address.
- `deployment`: Hosting metadata (`Vercel Edge` instant mode or `Render` `cold-wake` mode with `warmUrl` for passive pre-warming).
- `proofMetrics`: Array of 3 `{ label, value }` engineering proof facts rendered in the stage's ruled metric strip.
- `xray`: `{ flowLabel, nodes }` containing 4 subsystem stages (`id`, `code`, `layer`, `title`, `summary`, `spec`) rendered in `System X-Ray` mode.
- `description` & `subDescription`: Concise summary and verified engineering bullets inside the native `<details>` disclosure.
- `href` & `source`: Verified external live destination and source repository URL.
- `image`, `imageDimensions`, `imageAlt`: Path under `/assets/projects/`, intrinsic dimensions (`{ width: 1440, height: 900 }`), and alt text.
- `tags`: Ordered technology icon + label metadata rendered in the stage stack dock.

## Media Standards

- **Dimensions & Format**: `1440×900` (`16:10`) WebP files stored in `public/assets/projects/`.
- **Aspect & Framing**: `.projects-viewport-inner.is-live` reserves `aspect-ratio: 16 / 10` with `object-fit: cover` and a neutral `1px` inset outline; hovering or focusing a rail tab preloads its WebP image.
- **Loading & Fallback**: Project 1 loads eagerly (`loading="eager"`), switched projects load lazily, and failed images render an inline fallback without disabling action links.

## Interaction & Motion Invariants

1. **ARIA roving tablist & keyboard support**: The 5 rail triggers implement `role="tablist"` / `role="tab"` with `ArrowUp`/`ArrowDown`/`ArrowLeft`/`ArrowRight`/`Home`/`End` navigation linked to `#project-stage-panel` (`role="tabpanel"`).
2. **Persistent inspection mode**: Switching projects preserves the visitor's selected `[Live UI | System X-Ray]` mode while resetting the X-Ray inspector cleanly to `N01`.
3. **Compositor-only motion & fine-pointer tilt**: Rail/mode pills use `motion/react` `layoutId`, fine-pointer stage tilt (`±2.4deg` max) runs via `useMotionValue` + `useSpring` with zero React re-renders, and CSS transitions target only compositor/paint-safe properties (`transform`, `opacity`, `background-color`, `border-color`, `color`).
4. **Reduced motion & offscreen pause**: `@media (prefers-reduced-motion: reduce)` and `useReducedMotion()` disable tilt, transitions, and schematic pulse loops; SVG signal animation also pauses when `#Projects` is offscreen via `useSectionActivity`.

## Licensing & Provenance

Project screenshots and linked applications are governed by their respective repositories and excluded from this repository's MIT code grant. See [LICENSING.md](../../LICENSING.md) and [THIRD_PARTY_NOTICES.md](../../THIRD_PARTY_NOTICES.md).
