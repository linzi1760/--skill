# Project Development Rules

This repository uses `universal-product-development-guard`.

## Required behavior

- Before editing, inspect current project instructions, working-tree changes, source baseline, and relevant implementation.
- For new products, assess commercial/organizational value before product and technical design. For small fixes, apply only relevant depth.
- For existing products, state allowed changes, must-preserve behavior/design/data, out-of-scope areas, and any dependency changes requiring approval.
- Load only relevant V1.4 modules. Do not force a single reference product's UI, framework, or architecture onto this project.
- Make the smallest complete change. Do not add unrequested features, UI explanations, dependencies, settings, or refactors.
- Treat user-visible UI copy separately from source-code comments. New/modified UI copy must be registered and justified. Explanatory copy needs necessity, display condition, risk if omitted, evidence, and approval reference. Preserve necessary safety, legal, error, and accessibility text.
- Run the applicable UI-copy, change-scope, and release-evidence gates. Heuristic scans require manual source and rendered-page review.
- Test real user behavior and relevant regression paths. Distinguish simulated, unit, integration, browser, device, release, and business-value evidence.
- Never report a task complete beyond the evidence actually obtained.

## Project-specific baseline

- Product type: fill in.
- Approved UI/visual baseline: fill in path and version; do not infer approval from a draft or sample.
- Main build/test commands: fill in.
- Protected business rules and behaviors: fill in.
- UI copy manifest: `.product-assets/ui-copy-manifest.json`.
- Change scope: `.product-assets/change-scope.json` for non-trivial changes.


## Image-first UI design

- New pages and substantial UI redesigns must produce a reviewable design image before implementation.
- For existing pages, capture the current page and identify changed versus preserved regions.
- Translate the approved image into layout, component, interaction, state, copy, responsive, and accessibility specifications.
- Do not implement a substantial visual change from an unapproved draft unless the user explicitly pre-authorized it.
- Use real components; never use a flat screenshot as a substitute for functional UI.
- Small visual bug fixes and non-visual tasks may use a documented exemption.
- Run the UI design gate when configured; compare the implemented page with the approved image at the same route, state, locale, data, and viewport.

## Additional engine rules

- Use the Business Validation Engine for new product or major product-direction decisions; do not force market analysis onto small bug fixes.
- Use the Change Impact Engine for shared component, API, state, schema, or cross-module changes; maintain the dependency map and execute required regression tests.
- Use the Architecture Decision Engine for consequential backend, identity/SSO, data, messaging, workflow, and deployment choices.
- Before release, verify local evidence files and the actual artifact hash. Do not treat an evidence manifest as proof by itself.
