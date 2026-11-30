# Projects Gallery Maintenance Guide

This guide documents the architecture, data contract, media standards, and motion invariants of the **Selected Work** editorial gallery (`#Projects`).

For verified project source commits, destination checks, and preview image provenance, see [content-and-media.md](content-and-media.md).

## Owned Files

| File | Responsibility |
| --- | --- |
| [`src/constants/index.js`](../../src/constants/index.js) | `myProjects` data array (stories, links, stack tags, image paths/alt text) |
| [`src/sections/Projects.jsx`](../../src/sections/Projects.jsx) | Section wrapper and single-active selection state (`activeProjectId`) |
| [`src/components/EditorialProjectPanel.jsx`](../../src/components/EditorialProjectPanel.jsx) | Persistent panel trigger button, region shell (`hidden` + `inert`), media frame, capped stack pills, action links, and `<details>` disclosure |
| [`src/sections/projects-gallery.css`](../../src/sections/projects-gallery.css) | Scoped responsive layout (`1100px` breakpoint), CSS-owned `flex-grow` transition, `150ms` content fade, and `prefers-reduced-motion` overrides |
| `public/assets/projects/*.webp` | Standardized `1440×900` (`16:10`) project preview imagery |

## Project Entry Contract

Each item in `myProjects` (`src/constants/index.js`) follows this shape:

- `id`: Stable numeric identifier (`1`–`5`), used for `project-trigger-{id}` and `project-panel-{id}`.
- `title` & `category`: Concise project name and domain label.
- `description`: Short one-sentence summary shown in the expanded panel.
- `subDescription`: Array of factual engineering bullets rendered inside the native `<details>` disclosure.
- `href` & `source`: Verified external live destination and source repository URL.
- `image`, `imageDimensions`, `imageAlt`: Path under `/assets/projects/`, intrinsic dimensions (`{ width: 1440, height: 900 }`), and alt text matching the visible cropped screenshot.
- `visibleStack`: Ordered technology list (at most 3 tags render visibly; remaining items appear as `+N more` and inside the disclosure).

## Media Standards

- **Dimensions & Format**: `1440×900` (`16:10`) WebP files stored in `public/assets/projects/`.
- **Aspect & Framing**: `.projects-media-frame` reserves `aspect-ratio: 16 / 10` with `object-fit: cover` so previews do not stretch during panel expansion.
- **Loading & Fallback**: Panel 1 loads eagerly (`loading="eager"`), collapsed panels load lazily (`loading="lazy"`), and failed images render an inline fallback without disabling action links.

## Interaction & Motion Invariants

1. **One active panel**: Clicking an already selected trigger keeps that panel open (`Selected` label); hover does not change selection.
2. **Persistent DOM controls**: All five `.projects-panel-trigger` buttons and `#project-panel-{id}` regions stay mounted across desktop and mobile breakpoints so focus is preserved on activation and viewport resize.
3. **CSS-owned track choreography**: On desktop (`>= 1100px`), `.projects-gallery-item` shares `flex-basis: 64px; flex-shrink: 0; min-width: 64px;` and transitions only unitless `flex-grow` (`0` ↔ `1`, `320ms cubic-bezier(0.16, 1, 0.3, 1)`). Do not add JS layout tweening, Motion layout props, or persistent `will-change` to panel widths.
4. **Reduced motion & mobile**: `@media (prefers-reduced-motion: reduce)` sets `transition: none !important` and `animation: none !important` so selection settles immediately. Mobile (`< 1100px`) uses immediate natural height changes without height tweening.

## Licensing & Provenance

Project screenshots and linked applications are governed by their respective repositories and excluded from this repository's MIT code grant. See [LICENSING.md](../../LICENSING.md) and [THIRD_PARTY_NOTICES.md](../../THIRD_PARTY_NOTICES.md).
