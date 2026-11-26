# Third-Party Notices & Attribution

This repository incorporates third-party open-source code, 3D assets, icons, and libraries. Attribution, license terms, and provenance are detailed below.

---

## 1. 3D Model: "Tenhun Falling spaceman (FanArt)"

- **Model File**: `public/models/tenhun_falling_spaceman_fanart.glb`
- **React Component**: `src/components/Astronaut.jsx`
- **Author**: `wallmasterr` (https://sketchfab.com/wallmasterr)
- **Source**: [Sketchfab Model Page](https://sketchfab.com/3d-models/tenhun-falling-spaceman-fanart-9fd80b6a259f41fd99e6f56eee686dc5)
- **License**: [Creative Commons Attribution 4.0 International (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/)
- **Code Scaffolding**: Generated via [`gltfjsx`](https://github.com/pmndrs/gltfjsx) (MIT License, Copyright (c) 2020 Poimandres).
- **Modifications**: Bradley Chiwo modified the generated component to integrate React Three Fiber / Drei animation hooks, camera positions, and spring motion values (`motion/react`).
- **Notice on Underlying Rights**: This asset is community fan art based on visual motifs by artist Ten Hundred (Peter Robinson). Attribution is provided under CC BY 4.0 as released by wallmasterr; underlying commercial character rights are not certified as cleared.

---

## 2. Adapted Open-Source UI Components

### FlipWords
- **File**: `src/components/FlipWords.jsx`
- **Source**: [Aceternity UI](https://ui.aceternity.com/components/flip-words)
- **License**: MIT License
- **Attribution**: Aceternity UI, with animation fix attributed to [Julian-AT](https://github.com/Julian-AT).

### OrbitingCircles
- **File**: `src/components/OrbitingCircles.jsx`
- **Source**: [Magic UI](https://magicui.design/docs/components/orbiting-circles)
- **License**: MIT License (Copyright (c) 2024 dillionverma)

### Particles
- **File**: `src/components/Particles.jsx`
- **Source**: [Magic UI](https://magicui.design/docs/components/particles)
- **License**: MIT License (Copyright (c) 2024 dillionverma)

### Globe (Cobe Interactive Canvas)
- **File**: `src/components/globe.jsx`
- **Source**: Aceternity UI ("GitHub Globe" pattern)
- **Underlying Engine**: `cobe` (https://github.com/shuding/cobe)
- **License**: MIT License (Copyright (c) 2021 Shu Ding)

---

## 3. Typography

### Funnel Display
- **Source**: [Google Fonts — Funnel Display](https://fonts.google.com/specimen/Funnel+Display)
- **License**: [SIL Open Font License, Version 1.1](http://scripts.sil.org/OFL)

---

## 4. Software Dependencies

Runtime and build dependencies listed in [`package.json`](package.json) (such as React, Vite, Tailwind CSS, Three.js, `@react-three/fiber`, `@react-three/drei`, `motion`, `tailwind-merge`, and ESLint) are each distributed under their respective permissive open-source licenses (predominantly MIT, Apache-2.0, or BSD). Full resolution trees and licenses are documented in [`package-lock.json`](package-lock.json).
