# UI Discipline

## Philosophy

The UI is the product as users experience it. It must be **consistent, accessible, fast, and faithful to the approved design** — and those properties are measured, not eyeballed.

Companion to [[design-discipline|Design Discipline]] (mocks and approval), [[objective-quality|Objective Quality]], and [[testing-philosophy|Testing Philosophy]].

Inspired by **GOV.UK Design System, Material Design, Shopify Polaris, Storybook, WCAG, and Google's Core Web Vitals**.

### Core principles

- **No UI without an approved mock.**
- Build from the design system; new components are a design decision, not an implementation detail.
- Accessibility is a requirement, not an enhancement.
- Every state is designed and implemented — not just the happy path.
- Performance budgets are enforced in CI.
- UI copy speaks the product's vocabulary.

## 1. Design system

| Rule | Pass condition |
|---|---|
| **Single source** | One design system package provides tokens and components. |
| **Design tokens only** | No hard-coded colors, spacing, font sizes, radii, shadows, or z-indexes; lint-enforced. |
| **Components before custom** | Use existing components; new components require design approval and are added to the design system, not to a feature. |
| **Storybook (or equivalent)** | Every component has stories for all variants and states. |
| **Documented** | Every component documents props, usage guidance, do/don't examples, and accessibility behavior. |
| **Versioned** | Design system follows SemVer ([[release-discipline\|Release Discipline]] §5). |
| **Design ↔ code parity** | Design-tool components and code components share names and tokens. |

## 2. States and content

Every screen and component implements the states defined in the mock ([[design-discipline|Design Discipline]] §4):

| State | Required |
|---|---|
| **Loading** | Skeletons or progress indicators; no layout shift when content arrives. |
| **Empty** | Explains why it's empty and what to do next. |
| **Error** | Human-readable message, recovery action, no raw error text or stack traces. |
| **Partial** | Partial data or partial failure handled gracefully. |
| **Success** | Confirmation for user-initiated actions. |
| **Permission denied** | Clear explanation; no broken or hidden-but-reachable controls. |
| **Offline / slow network** | Defined behavior on network loss and high latency. |

Content edge cases are tested: long strings, missing optional fields, very large numbers, zero/one/many pluralization, and RTL layouts.

## 3. Accessibility

Target: **WCAG 2.2 AA** minimum.

| Rule | Pass condition |
|---|---|
| **Automated audit** | Zero axe-core (or equivalent) violations in CI on every page and component story. |
| **Keyboard** | Every interactive element is reachable and operable by keyboard; visible focus indicator; no keyboard traps. |
| **Semantics** | Native semantic elements preferred; ARIA only where semantics are insufficient. |
| **Labels** | Every input, button, and icon-only control has an accessible name. |
| **Contrast** | Text and UI components meet AA contrast ratios in all themes. |
| **Motion** | Animations respect `prefers-reduced-motion`. |
| **Zoom & reflow** | Usable at 200% zoom and 320px width without horizontal scrolling. |
| **Screen reader tested** | Critical flows manually verified with at least one screen reader per release. |

Automated checks catch roughly a third of issues; manual verification of critical flows is required.

## 4. Internationalization and copy

| Rule | Pass condition |
|---|---|
| **No hard-coded strings** | All user-facing text comes from message catalogs; lint-enforced. |
| **ICU message format** | Plurals, gender, and interpolation via ICU, never string concatenation. |
| **Locale-aware formatting** | Dates, times, numbers, and currency formatted via locale APIs. |
| **Expansion tolerant** | Layouts tolerate ~40% text expansion (pseudo-localization tested in CI). |
| **RTL** | Logical CSS properties (`margin-inline-start`) used; RTL snapshots tested where supported. |
| **Glossary vocabulary** | UI copy uses `GLOSSARY.yaml` terms; banned synonyms fail the build. |
| **Copy reviewed** | User-facing copy changes are reviewed by product/content owner. |

## 5. Performance budgets

| Metric | Budget (p75, real users) |
|---|---|
| **Largest Contentful Paint (LCP)** | ≤ 2.5 s |
| **Interaction to Next Paint (INP)** | ≤ 200 ms |
| **Cumulative Layout Shift (CLS)** | ≤ 0.1 |
| **Initial JS bundle (compressed)** | ≤ project budget (e.g. 170 KB) |
| **Per-route JS (compressed)** | ≤ project budget |
| **Image weight** | Responsive, modern formats, lazy-loaded below the fold |

| Rule | Pass condition |
|---|---|
| **Bundle budgets in CI** | Builds fail when bundle budgets are exceeded (size-limit, bundlesize). |
| **Lab checks in CI** | Lighthouse CI on key pages with thresholds. |
| **Field data monitored** | Real-user Core Web Vitals reported to observability ([[operational-readiness\|Operational Readiness]] §2). |
| **Code splitting** | Routes and heavy components loaded lazily. |

## 6. UI testing

Extends [[testing-philosophy|Testing Philosophy]] for UI:

| Test type | Purpose | Tooling examples |
|---|---|---|
| **Component tests** | Behavior of components in isolation, tested by role/label, not CSS selectors. | Testing Library |
| **Visual regression** | Detect unintended visual changes per story and state. | Chromatic, Playwright screenshots |
| **Accessibility tests** | Automated a11y checks per story and page. | axe-core |
| **End-to-end** | Critical user journeys across real browsers. | Playwright, Cypress |
| **Cross-browser / device** | Supported browser and viewport matrix. | Playwright projects, BrowserStack |
| **Mock fidelity review** | Implementation compared to the approved mock before merge. | Screenshot attached in PR |

| Rule | Pass condition |
|---|---|
| **Query by role** | Tests select elements by accessible role/label/text, not by class or DOM structure. |
| **Deterministic visuals** | Visual tests freeze time, fonts, animations, and data. |
| **Supported matrix declared** | Supported browsers and versions declared (e.g. `browserslist`) and tested. |

## 7. Frontend observability

| Rule | Pass condition |
|---|---|
| **Error tracking** | Uncaught errors and failed requests reported with release version and source maps. |
| **Trace propagation** | Frontend requests carry trace context to backends ([[operational-readiness\|Operational Readiness]] §4). |
| **Real-user metrics** | Core Web Vitals and key interaction timings collected per route. |
| **Product analytics** | Key user actions emitted as named events using glossary vocabulary; no PII. |

## 8. Security and privacy in the UI

| Rule | Pass condition |
|---|---|
| **No unsafe HTML** | No `innerHTML` / `dangerouslySetInnerHTML` without sanitization; lint-enforced. |
| **Content Security Policy** | Strict CSP deployed; no inline scripts without nonces. |
| **No secrets in bundles** | CI scans bundles for keys and tokens. |
| **Consent respected** | Analytics and tracking respect user consent settings. |

## 9. Enforcement

| Mechanism | Enforces |
|---|---|
| **Lint** | Design tokens only, no hard-coded strings, no unsafe HTML, a11y lint (jsx-a11y or equivalent). |
| **CI** | axe checks, visual regression, bundle budgets, Lighthouse CI, pseudo-localization, cross-browser E2E. |
| **PR template** | Link to approved mock, screenshots of all states, a11y notes. |
| **CODEOWNERS** | Design-system package requires design-system owner approval. |
| **Release gate** | No a11y violations, budgets met, critical flows verified with a screen reader. |

---

**Guiding principle:**

> Build what was designed, from the design system. Implement every state. Make it usable by everyone, in every language, on every device. Measure speed in CI and in the field.
