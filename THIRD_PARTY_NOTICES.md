# Third-Party Notices & Attribution

This document details all third-party code, 3D assets, fonts, and dependencies incorporated into or adapted for this repository, including applicable licenses, copyright notices, and known provenance limitations.

---

## 1. 3D Model: "Tenhun Falling spaceman (FanArt)"

- **File Location**: `public/models/tenhun_falling_spaceman_fanart.glb`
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

### Cobe (Globe Canvas Engine)

#### Globe Wrapper (`src/components/globe.jsx`)
- **Component Pattern**: Aceternity UI ("GitHub Globe" pattern)
- **Underlying Canvas Engine**: `cobe` (https://github.com/shuding/cobe)
- **Engine Author**: Shu Ding
- **Upstream Notice**:
  ```text
  MIT License

  Copyright (c) 2021 Shu Ding
  ```

### Applicable MIT License Text (Magic UI & Cobe)

The following permission notice and disclaimer applies to the adapted Magic UI components and Cobe engine noted above:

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
FITNESS FOR A PARTICULAR PURPOSE AND NONENFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

---

## 3. Aceternity UI Components (Unverified Standalone License)

### FlipWords (`src/components/FlipWords.jsx`)
- **Source**: [Aceternity UI](https://ui.aceternity.com/components/flip-words)
- **Author**: Manu Arora (Aceternity UI)
- **Credit in Source**: `// thanks for the fix Julian - https://github.com/Julian-AT`
- **License & Provenance Status**: **Unverified Standalone License**. Aceternity UI provides copy-paste UI code snippets via its web platform for free use in personal and commercial web projects. However, the specific component snippet did not bundle a formal standalone MIT license file or copyright statement. While web terms allow usage, formal upstream MIT terms for this specific component revision cannot be certified and are explicitly noted as an unverified provenance limitation.

---

## 4. Typography

### Funnel Display
- **Delivery**: Google Fonts CDN (`https://fonts.googleapis.com/css2?family=Funnel+Display:wght@300..800&display=swap`)
- **License**: [SIL Open Font License, Version 1.1 (OFL)](http://scripts.sil.org/OFL)
- **Copyright**: Copyright (c) 2024 The Funnel Display Project Authors. Distributed under the OFL; may be freely used, bundled, and redistributed according to OFL terms.

---

## 5. Third-Party Software Dependencies

Runtime and build dependencies declared in [`package.json`](package.json) are installed via npm:
- `package.json` and `package-lock.json` record package versions and maintainer-declared SPDX license identifiers (predominantly MIT, Apache-2.0, or BSD variants).
- **Notice on Scope**: Lockfiles contain dependency metadata, not complete license agreements. Full license texts, warranty disclaimers, and copyright notices reside within individual package installations under `node_modules/` and their respective upstream repositories. A comprehensive audit of every transitive sub-dependency has not been performed.
