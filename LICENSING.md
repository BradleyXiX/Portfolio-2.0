# Licensing & Scope Notice

## 1. Scope of the MIT Grant

The [MIT License](LICENSE) in this repository applies strictly and exclusively to original source code contributions and technical documentation authored by Bradley Chiwo (2025–2026) that he holds the legal right to license.

- **Eligible Original Contributions**: Custom application logic, specific component integrations, custom state management, configuration adjustments (`vite.config.js`, `eslint.config.js`), and repository verification documentation.
- **Tutorial & Template Scaffolding Clarification**: Early commits in this repository derived layout patterns and structural scaffolding from developer portfolio tutorial sources. Categorical ownership or authorship is not claimed over standard tutorial templates or common layout patterns; the MIT grant applies only to Bradley's original, eligible code contributions.

## 2. Explicit Exclusions from the MIT License

The MIT License does NOT apply to any of the following materials:

1. **Personal Identity, Likeness, and Career Content**:
   - The name, biography, professional CV/employment history, personal narrative, and contact details of Bradley Chiwo. All rights reserved.

2. **Third-Party 3D Models and Fan Art**:
   - `public/models/tenhun_falling_spaceman_fanart.glb`: Created by `wallmasterr` under CC BY 4.0, representing fan art based on visual motifs by artist Ten Hundred (Peter Robinson). Governed exclusively by [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/); underlying character rights are uncertified. See [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md).

3. **Brand Names, Trademarks, and Third-Party Logos**:
   - Brand icons and company logos in `public/assets/logos/` and `public/assets/socials/` (including AWS, React, Python, Docker, PostgreSQL, Clerk, Stripe, GitHub, and others) are the property of their respective copyright and trademark owners. No trademark license or copyright grant is conveyed by this repository. Exclusion from the MIT license does not itself establish cleared nominative fair use or permission to display; these assets are entirely excluded from the repository's code grant.

4. **Product Showcase Media**:
   - `public/assets/projects/Showtime.png` and related project assets depict user interfaces of separate software applications and are excluded from the open-source license.

5. **Background Art & Stock Visuals**:
   - Illustration layers (`mountain-1.png`, `mountain-2.png`, `mountain-3.png`, `sky.jpg`, `planets.png`, `coding-pov.png`) derived from tutorial and stock artwork sources. Provenance remains unverified; they are excluded from the code grant.

6. **Adapted Third-Party Code Components**:
   - Components adapted from external libraries (`src/components/Astronaut.jsx`, `src/components/FlipWords.jsx`, `src/components/OrbitingCircles.jsx`, `src/components/Particles.jsx`, `src/components/globe.jsx`) remain governed by their applicable upstream terms as documented in [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md).

## 3. Package Dependencies

`package.json` and `package-lock.json` record dependency version metadata and SPDX license identifiers as declared by package maintainers. They do not embed full upstream license agreements. Full terms, notices, and disclaimers reside in individual installed package directories (`node_modules/`) and their upstream source repositories. A comprehensive legal audit of every transitive dependency has not been conducted.

## 4. Unresolved Provenance & Open Questions

- **Fan-Art Underlying Rights**: `tenhun_falling_spaceman_fanart.glb` was published by `wallmasterr` on Sketchfab under CC BY 4.0, but underlying intellectual property rights in the original Ten Hundred character concept have not been formally certified or cleared.
- **Aceternity-Derived UI Components**: `FlipWords.jsx` and the `globe.jsx` React wrapper were adapted from Aceternity UI component patterns. While the underlying `cobe` engine dependency is MIT-licensed, the Aceternity component wrappers lack standalone license headers or verified upstream terms references, and their licensing status remains an unresolved provenance question.
- **Tutorial Visual Media**: The exact original creators and stock licensing terms for parallax landscape images (`sky.jpg`, mountain layers) remain unverified.
