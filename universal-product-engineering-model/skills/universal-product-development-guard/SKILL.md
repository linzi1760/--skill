---
name: universal-product-development-guard
description: Apply UPEM V1.4 and the Universal Product Development Guard V1.1 when assessing, designing, implementing, modifying, reviewing, testing, or delivering software. Use for business validation, new products, UI design, feature work, bug fixes, architecture decisions, backend/API/database work, change-impact analysis, and release reviews. For substantial UI work, create and approve a design image before implementation. Select relevant engines, preserve baselines, and verify real behavior and evidence.
---

# Universal Product Development Guard

Use this skill as an execution discipline, not as a document-generation task. The objective is to improve the actual product outcome and reduce repeated defects.

## 1. Select the work mode first

Classify the request as one of:

- **Business/product opportunity:** begin with commercial or organizational value, customer/problem evidence, alternatives, cost, risk, and a decision to proceed, test, defer, or stop.
- **New product:** assess value first, then define users, jobs, objects, workflows, product boundaries, and MVP before choosing implementation.
- **New feature:** identify the user outcome, affected objects, existing behavior, acceptance criteria, and required architecture changes.
- **Bug fix:** reproduce the observed failure, separate facts from root-cause hypotheses, define the smallest correction, and preserve unrelated behavior.
- **Refactor:** state the measurable reason, compatibility boundary, and behavior that must remain unchanged.
- **Review/release:** inspect actual source, runtime, tests, version identity, evidence, and limitations. Do not infer completion from documentation or commit count.

Do not run a full market assessment for a small authorized bug fix. Apply only the relevant depth.

## 2. Establish the real project baseline before editing

1. Inspect the repository and current working tree. Read applicable `AGENTS.md`, project README, architecture notes, build/test commands, and relevant module specifications.
2. Identify the current source branch/commit and, when applicable, the deployed or user-tested version. Do not assume they are identical.
3. Identify existing user changes. Never overwrite or discard them without authorization.
4. For an existing product, record:
   - **Allowed changes**
   - **Must-preserve behavior/design/data**
   - **Explicitly out-of-scope areas**
   - **Necessary dependencies that may be affected**
5. If a required dependency lies outside the authorized scope, explain the reason and ask before changing it unless the user has already authorized that class of change.

Use `templates/change-scope.example.json` where the task is non-trivial. A concise written scope is acceptable for a tiny change, but the boundary must still be explicit.

## 3. Load V1.4 modules selectively

V1.4 begins with commercial value, then product/business design, followed by frontend, backend, data, integration, security, engineering/operations, and quality. Do not load every chapter for every task.

Use `references/v1.4-module-map.md` to select relevant chapters. A module is applicable when the task touches its design object or risk. If it is not applicable, do not force it into the task.

Treat V1.4 as a design and quality model, not as permission to impose one UI style, framework, database, or architecture on every product.

## 4. Make design decisions explicit before implementation

For non-trivial work, produce a short implementation-ready design containing:

- User/business outcome and success condition.
- Confirmed facts, assumptions, unknowns, and evidence.
- Existing behavior and baseline to preserve.
- Objects, states, inputs, outputs, and business rules affected.
- Selected approach and why it fits this product.
- Rejected alternatives when the decision is consequential.
- Files/modules likely to change and expected dependencies.
- Test cases, including failure and boundary cases.

Do not invent missing business facts. Ask one focused question when an unknown blocks a safe or correct decision; otherwise label the assumption and choose a reversible approach.

## 5. Implement the smallest complete change

- Modify only the authorized scope and necessary dependencies.
- Prefer existing project patterns and mature, already adopted libraries over introducing new frameworks.
- Do not add a dependency, service, menu, setting, abstraction, explanatory copy, or configuration merely because it might be useful.
- Do not replace an existing component or architecture when a smaller correction solves the observed problem.
- Keep one source of truth for business rules and state transitions.
- Ensure displayed status reflects actual execution/data, not timers, mock values, or optimistic assumptions.
- Preserve existing behavior unless a change is explicitly required and accepted.

## 6. Mandatory UI copy governance

This section governs **user-visible explanatory text** such as helper paragraphs, hints, captions, onboarding notes, banners, empty-state explanations, tooltips, and descriptive notes. It does not ban useful source-code comments, internal logs, developer documentation, accessibility names, or necessary safety/legal notices.

### Default rule

Do not add explanatory UI copy by default. A title, field label, action label, or visible state should carry its meaning without a second paragraph repeating it.

Before adding any visible text, answer:

1. Which user task does this text support?
2. What exact misunderstanding, decision, risk, or recovery problem does it prevent?
3. Why can the information not be conveyed by the control label, field name, state, layout, or an on-demand interaction?
4. When and to whom should it appear?
5. What would go wrong if it were removed?
6. What requirement, user feedback, policy, or observed usability evidence supports it?

If these questions do not have concrete answers, do not add the text.

### Keep when necessary

Keep concise text when it is needed for:

- Input constraints, units, formats, or irreversible consequences.
- Security, privacy, consent, legal, health/safety, or financial risk disclosure.
- An error that explains the cause and a useful recovery action.
- An empty state that tells the user how to proceed when the next action is not otherwise discoverable.
- Accessibility names and instructions needed by assistive technology.
- A complex or unfamiliar workflow where testing/evidence shows that contextual guidance materially improves task completion.

Do not remove required warnings or accessibility text merely to make a screen look cleaner.

### Prefer the least intrusive expression

Use, in order, the least intrusive form that still solves the problem: clearer label/action/state → inline constraint → on-demand help/tooltip → short contextual explanation → onboarding or dedicated guidance. This is a preference, not a rigid UI rule; choose based on the actual user task and device.

### Do not impose arbitrary universal copy-length limits

Do not apply one fixed character or word count to all products. Copy length depends on language, audience, risk, screen size, and task complexity. The fixed constraint is necessity and clarity, not a universal number of characters.

### Change control

For projects adopting this skill:

- New or modified user-visible copy must be recorded in the project's UI copy catalog or existing localization/content source of truth.
- Explanatory copy requires a specific necessity reason, display condition, risk if omitted, evidence, and approval reference.
- Existing mandatory copy must not be deleted or weakened without an approved removal record.
- Existing copy outside the requested scope must remain unchanged.
- Run `scripts/ui_copy_gate.py` on the change. The scanner is heuristic; manually inspect all changed UI files and the rendered screen as well.

Use `templates/ui-copy-manifest.example.json`. For a legacy project, first inventory and review the current copy; do not suddenly force every historical string into a new catalog in one unrelated change.

## 7. Test the user outcome, not only the implementation

Define test expectations independently from the implementation. Cover applicable cases:

- Normal path and complete end-to-end user task.
- Empty, long, malformed, duplicate, boundary, and partial data.
- Loading, success, failure, cancellation, retry, timeout, and permission denial.
- Refresh, re-entry, persistence, concurrency, and recovery where relevant.
- Multiple input methods that represent the same business action.
- Relevant viewports/devices and accessibility paths for UI changes.
- Existing features and screens affected indirectly by shared components, styles, routes, state, APIs, or data models.

A unit test, mocked response, offscreen render, or static check proves only its stated scope. Never describe it as browser/device/production verification unless that exact environment was tested.

## 8. Run the guard tools when applicable

- UI copy change: `python scripts/ui_copy_gate.py check --base <base-ref> --manifest <project-copy-manifest.json>`
- Existing project inventory: `python scripts/ui_copy_gate.py scan --files <paths...> --output ui-copy-candidates.json`
- Scope control: `python scripts/change_scope_gate.py --base <base-ref> --scope <change-scope.json>`
- Release evidence: `python scripts/release_evidence_gate.py --manifest <release-evidence.json>`

These tools are deterministic guardrails for defined inputs, not proof that all UI text or all runtime behavior has been detected. Review their reports and limitations.

## 9. Independent final review and truthful delivery

Before delivery, verify:

- The diff contains only authorized changes and justified dependencies.
- New UI copy is necessary, registered, and approved; required copy was not removed.
- Existing approved behavior and design baselines remain intact.
- Relevant tests ran against the intended source revision.
- Actual runtime evidence exists for claims about real execution.
- Build/deployment/artifact identity matches the tested revision where applicable.
- Known limitations and untested environments are stated plainly.

Report separately: **implemented**, **tested**, **integrated**, **browser/device verified**, **released**, and **business value validated**. Do not collapse them into one “completed” status.

## 10. Learning loop

When a defect or repeated user correction is confirmed:

1. Record the exact symptom and traceable source.
2. Separate observed facts from root-cause hypotheses.
3. Identify the violated invariant or missing design mechanism.
4. Add/update a reusable rule, implementation pattern, and regression test.
5. Apply it to the next relevant task and measure whether the same defect recurs.

Do not add a new permanent rule for every one-off symptom. Generalize only when the mechanism is reusable and the rule does not over-constrain unrelated product types.


## 11. Image-first UI design is the default for substantial visual work

For a new page, homepage, major redesign, navigation/layout change, game scene, or other substantial UI work, do not start by writing page code. First create a reviewable design image, then translate it into an implementation specification, obtain user approval, and only then implement.

Required sequence:

1. Identify the user task, target device, affected route, and regions that must remain unchanged.
2. For an existing page, capture the actual current page at a known route, state, locale, data set, viewport, and source revision.
3. Use an available image-generation or design tool to create the proposed screen image. If image generation is unavailable, create an editable SVG/HTML wireframe or use a design tool; never claim an image was generated when it was not.
4. Show the design image to the user. For substantial changes, wait for approval unless the user explicitly pre-authorized implementation from the proposed design.
5. Convert the image into explicit layout zones, typography/color/spacing tokens, components, exact copy source, interactions, states, responsive rules, and accessibility requirements. Generated image text may be inaccurate; exact UI copy must come from the text specification, not guessed from pixels.
6. Implement with real components and behavior. Do not use a flat screenshot as a substitute for a functional UI.
7. Capture the implemented page under the same route/state/data/locale/viewport and compare it with the approved design. Test interactions separately.
8. Save the design image, SHA-256, approval reference, implementation specification, and acceptance screenshots under `docs/design/<design-id>/`; register them with `templates/ui-design-manifest.example.json`.

Do not force a full design-image workflow onto pure backend/API/database tasks or tiny visual bug fixes that do not change layout or hierarchy. Record a reasoned exemption for those cases. If the user explicitly asks to skip the design image, record that one-time instruction; do not silently turn it into a permanent project rule.

Use `references/image-first-ui-design.md` and run:

```bash
python scripts/check_ui_design.py --manifest .product-assets/ui-design-manifest.json --phase implement
```

For CI, configure `.product-assets/ui-design-policy.json` and pass `--policy` plus the PR base ref. UI source changes without an approved design manifest must be blocked; backend-only changes should not be forced through this gate.

## 12. Use the five engines according to task type

- **UI Quality Engine:** UI copy governance, approved design image, real-page screenshots, state/viewport comparisons.
- **Change Impact Engine:** map changed files to direct and transitive dependent modules, then require the mapped regression tests.
- **Business Validation Engine:** validate evidence, alternatives, value hypotheses, unit economics, pilot success metrics, and stop conditions.
- **Architecture Decision Engine:** record options, quality attributes, tradeoffs, identity/SSO, data, operations, migration, and rollback before accepting consequential architecture choices.
- **Evidence & Release Engine:** verify local evidence files and actual artifact hashes; external URLs are references, not automatically verified evidence.

Commands:

```bash
python scripts/change_impact_gate.py --base origin/main --map .product-assets/impact-map.json --strict-unmapped --report artifacts/change-impact.json
python scripts/business_validation_gate.py --manifest .product-assets/business-case.json --phase decision
python scripts/architecture_decision_gate.py --adr .product-assets/architecture-decision.json --phase accepted
python scripts/verify_release_evidence.py --manifest .product-assets/release-evidence.json --root .
node scripts/capture_ui_review.mjs http://localhost:3000/route artifacts/ui-review 1440 900
```

Read the matching file in `references/` before enabling an engine. These tools validate declared structures and evidence boundaries; they do not independently prove commercial truth, architecture optimality, complete dependency discovery, visual quality, or business acceptance.
