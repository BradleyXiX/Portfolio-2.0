# Third-Party Notices & Attribution

This document details all third-party code, 3D assets, fonts, and dependencies incorporated into or adapted for this repository, including applicable licenses, copyright notices, and known provenance limitations.

---

## 1. 3D Model: "Tenhun Falling spaceman (FanArt)"

- **File Location**: `public/models/tenhun_falling_spaceman_fanart.glb`
- **Derived Artwork-Only Still Renders**: `public/assets/optimized/hero-astronaut-still.webp` (desktop `1440×1000`, transparent RGBA) and `public/assets/optimized/hero-astronaut-still-mobile.webp` (mobile `390×844`, transparent RGBA), captured directly from the rendered 3D model without page UI or copy; subject to the same CC BY 4.0 license and underlying-rights caveat below.
- **Render Component**: `src/components/Astronaut.jsx`
- **Model Author**: `wallmasterr` (https://sketchfab.com/wallmasterr)
- **Source URL**: https://sketchfab.com/3d-models/tenhun-falling-spaceman-fanart-9fd80b6a259f41fd99e6f56eee686dc5
- **License**: [Creative Commons Attribution 4.0 International (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/)
- **Scaffolding Tooling**: The initial component skeleton was generated using the open-source CLI tool [`gltfjsx`](https://github.com/pmndrs/gltfjsx) (Copyright (c) 2020 Poimandres, MIT License).
  > **Note on Tooling vs. Asset Rights**: The MIT license of the `gltfjsx` generator applies only to the generator tool itself; it does not grant or alter intellectual property rights in the 3D model or generated component output.
- **Evidence-Based Modifications**: Bradley Chiwo modified the generated component to integrate `@react-three/fiber` and `@react-three/drei` lifecycle hooks, frame loops (`useFrame`), spring-physics motion values (`motion/react` `useMotionValue` and `useSpring`), and customized scene orientation (rotation `[-Math.PI / 2, -0.2, 2.2]`, scale `0.3`, position `[1.3, -1, 0]`).
- **Unresolved Underlying Rights**: This 3D asset was published to Sketchfab by wallmasterr as fan art inspired by motifs from artist Ten Hundred (Peter Robinson). While wallmasterr released their model file under CC BY 4.0, underlying commercial character and artistic rights from the original artist have not been certified or cleared.

---

## 2. Adapted Open-Source Code Components (MIT Terms)

The following components were adapted from open-source UI libraries distributed under the MIT License. Complete upstream copyright notices, permission conditions, and disclaimers are preserved below.

### Magic UI Components

#### OrbitingCircles (`src/components/OrbitingCircles.jsx`)
- **Upstream Source**: Magic UI (`https://magicui.design/docs/components/orbiting-circles`)
- **Upstream Repository**: https://github.com/magicuidesign/magicui
- **Upstream Notice**:
  ```text
  MIT License

  Copyright (c) Magic UI
  ```
- **Attribution Note**: Magic UI was created and maintained by Dillion Verma and contributors. The official upstream repository `LICENSE.md` names `Copyright (c) Magic UI`.

#### Particles (`src/components/Particles.jsx`)
- **Upstream Source**: Magic UI (`https://magicui.design/docs/components/particles`)
- **Upstream Repository**: https://github.com/magicuidesign/magicui
- **Upstream Notice**:
  ```text
  MIT License

  Copyright (c) Magic UI
  ```

### Cobe (Globe Canvas Engine Dependency)

#### Canvas Engine Core (`cobe` package)
- **Dependency**: `cobe` npm package (https://github.com/shuding/cobe)
- **Engine Author**: Shu Ding
- **Upstream Notice**:
  ```text
  MIT License

  Copyright (c) 2021 Shu Ding
  ```
- **Note**: The MIT terms below apply to the core `cobe` library engine. The React component wrapper (`src/components/globe.jsx`) is derived from Aceternity UI; see Section 3.

### Applicable MIT License Text (Magic UI & Cobe Core Engine)

The following permission notice and disclaimer applies to the adapted Magic UI components and Cobe core engine noted above:

```text
Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

---

## 3. Aceternity UI Components (Unverified Standalone Terms)

The following components were adapted from Aceternity UI component patterns. The copied snippets do not bundle formal standalone MIT license headers or copyright statements, and this repository does not assert third-party website terms without a verified upstream terms reference. Their standalone licensing status remains unverified:

### FlipWords (`src/components/FlipWords.jsx`)
- **Source**: [Aceternity UI](https://ui.aceternity.com/components/flip-words)
- **Author**: Manu Arora (Aceternity UI)
- **Credit in Source**: `// thanks for the fix Julian - https://github.com/Julian-AT`
- **Status**: Unverified standalone license; snippet lacks embedded license header.

### Globe Component Wrapper (`src/components/globe.jsx`)
- **Source**: [Aceternity UI](https://ui.aceternity.com/components/globe) ("GitHub Globe" pattern)
- **Author**: Manu Arora (Aceternity UI)
- **Status**: Unverified standalone license for the React wrapper pattern; the underlying `cobe` engine dependency is MIT-licensed as noted in Section 2.

---

## 4. Typography

### Funnel Display
- **Delivery**: Self-hosted Latin variable WOFF2 (`src/assets/fonts/funnel-display-latin.woff2`, weights `300..800`), sourced from the official Google Fonts v3 release (`https://fonts.gstatic.com/s/funneldisplay/v3/B50WF7FGv37QNVWgE0ga--4Pbb6dDYs.woff2`).
- **License**: [SIL Open Font License, Version 1.1 (OFL)](src/assets/fonts/OFL.txt) — full upstream license text bundled adjacent to the font at `src/assets/fonts/OFL.txt` (from `https://github.com/google/fonts/blob/main/ofl/funneldisplay/OFL.txt`).
- **Copyright**: Copyright 2024 The Funnel Project Authors (https://github.com/Dicotype/Funnel). Distributed under the SIL Open Font License, Version 1.1; may be freely used, bundled, and redistributed according to OFL terms.

---

## 5. Third-Party Software Dependencies

Runtime and build dependencies declared in [`package.json`](package.json) are installed via npm:
- `package.json` and `package-lock.json` record package versions and maintainer-declared SPDX license identifiers (predominantly MIT, Apache-2.0, or BSD variants).
- **Notice on Scope**: Lockfiles contain dependency metadata, not complete license agreements. Full license texts, warranty disclaimers, and copyright notices reside within individual package installations under `node_modules/` and their respective upstream repositories. A comprehensive audit of every transitive sub-dependency has not been performed.
