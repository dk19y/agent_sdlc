# Ownership and Docs

## Philosophy

Every line of code, every service, every dependency, and every piece of debt has **an owner and a written explanation**. Unowned code rots; undocumented code is rewritten.

Companion to [[design-discipline|Design Discipline]], [[objective-quality|Objective Quality]], and [[release-discipline|Release Discipline]].

Inspired by **Google's code ownership and g3doc, Kubernetes OWNERS files, Backstage service catalogs, the C4 model, Diátaxis, and the OpenSSF Scorecard**.

### Core principles

- **Everything has an owner.** Teams own things; individuals are contacts.
- Documentation lives next to the code and is reviewed like code.
- A new engineer can build, test, and run the project with one command.
- Every dependency is a liability that must justify itself.
- Tech debt is tracked, prioritized, and paid down deliberately.
- Docs that are not maintained are deleted, not left to mislead.

## 1. Code ownership

| Rule | Pass condition |
|---|---|
| **CODEOWNERS complete** | Every path in the repo matches a CODEOWNERS rule; CI fails on unowned paths. |
| **Teams, not individuals** | Owners are teams/groups; individuals only as secondary contacts. |
| **At least two reviewers** | Every owning group has ≥ 2 active members (no bus factor of one). |
| **Owner approval required** | Branch protection requires CODEOWNERS approval. |
| **Stale owners detected** | Owners who have left or have no activity in 90 days are flagged. |
| **Sensitive paths** | IDL, `docs/adr/`, security code, CI config, and release pipeline have dedicated owners. |

## 2. Service catalog

Every deployable service has a `catalog-info.yaml` (or equivalent) at its root:

| Field | Contents |
|---|---|
| **Name & description** | Glossary-aligned name; one-line purpose. |
| **Owner team** | Team responsible; on-call rotation. |
| **Lifecycle** | Experimental / Production / Deprecated. |
| **Tier** | Criticality tier driving SLO and review requirements. |
| **Dependencies** | Upstream and downstream services, datastores, external APIs. |
| **APIs** | Links to IDL files provided and consumed. |
| **Links** | Repo, dashboards, runbooks, SLOs, design docs, ADRs. |

CI validates the schema; the catalog is the single place to answer "who owns this and how do I reach them?"

## 3. Docs as code

All engineering documentation lives in the repository, is written in Markdown, and goes through PR review.

### Repository layout

```
README.md                 # what, why, quickstart
CONTRIBUTING.md           # how to contribute, dev loop, standards
CODEOWNERS
GLOSSARY.yaml             # domain vocabulary (objective-quality §1)
CHANGELOG.md              # release-discipline §9
AGENTS.md / CLAUDE.md     # AI agent instructions (ai-assisted-development.md)
docs/
  architecture/           # C4 diagrams, system overview
  design/                 # design docs (design-discipline §5)
  adr/                    # ADRs (design-discipline §6)
  runbooks/               # operational-readiness §8
  postmortems/
  guides/                 # how-to guides
  reference/              # generated API and config reference
```

### Documentation types (Diátaxis)

| Type | Purpose | Example |
|---|---|---|
| **Tutorial** | Learning by doing. | "Build your first Order integration." |
| **How-to guide** | Solve a specific task. | "How to add a new payment provider." |
| **Reference** | Exact facts; generated where possible. | API reference from IDL, config reference. |
| **Explanation** | Background and reasoning. | Architecture overview, design docs, ADRs. |

### Rules

| Rule | Pass condition |
|---|---|
| **README contract** | Every repo and top-level module README has: purpose, owner, quickstart, how to test, links to architecture and runbooks. |
| **Generated reference** | API and config reference generated from IDL/code; never hand-maintained. |
| **Docs change with code** | PRs that change public behavior, config, or APIs include doc updates (CI flags missing updates). |
| **Links checked** | CI checks for broken internal and external links. |
| **Docs linted** | Markdown lint, spell check, and glossary banned-synonym check run on docs. |
| **Freshness** | Docs carry an owner; docs untouched > 12 months are reviewed or deleted. |

## 4. Architecture diagrams

Use the **C4 model**, as code (Structurizr, Mermaid, PlantUML, D2), versioned in `docs/architecture/`.

| Level | Required | Shows |
|---|---|---|
| **Context** | Every system | The system, its users, and external systems. |
| **Container** | Every system | Deployable units, datastores, and how they communicate. |
| **Component** | Complex containers | Major components inside a container. |
| **Code** | Rarely | Generated from code if needed. |

Diagrams use glossary vocabulary and are updated in the same PR as the architectural change.

## 5. Developer onboarding and environment

| Rule | Pass condition |
|---|---|
| **One-command setup** | `make setup` (or equivalent) installs toolchain, dependencies, hooks, and codegen. |
| **One-command dev loop** | `make dev`, `make test`, `make lint` work identically for everyone. |
| **Reproducible environment** | Toolchain versions pinned (devcontainer, Nix, `mise`, `asdf`, or `.tool-versions`). |
| **Time to first PR** | A new engineer can make, test, and open a PR on day one. Measured and tracked. |
| **Local = CI** | The same commands run locally and in CI; no CI-only magic. |
| **CONTRIBUTING.md** | Explains branching, commit format, review process, and links to all discipline docs. |

## 6. Dependency governance

| Rule | Pass condition |
|---|---|
| **Justified additions** | New direct dependencies require PR justification; major ones (framework, datastore, runtime) require an ADR. |
| **License allowlist** | Only approved licenses (e.g. MIT, Apache-2.0, BSD); CI blocks others. |
| **Health check** | New dependencies evaluated for maintenance activity, maintainer count, security history (e.g. OpenSSF Scorecard). |
| **Pinned and locked** | Lockfiles committed; versions pinned ([[release-discipline\|Release Discipline]] §8). |
| **Automated updates** | Dependabot/Renovate opens update PRs; security updates merged within SLA (e.g. critical ≤ 7 days). |
| **Unused removed** | CI detects and flags unused dependencies. |
| **Minimal surface** | Prefer the standard library; avoid dependencies for trivial functionality. |
| **Vendored code owned** | Vendored or forked code has an owner and an upstream-tracking plan. |

## 7. Tech debt register

| Rule | Pass condition |
|---|---|
| **Tracked** | Debt is recorded as issues with a `tech-debt` label, not just TODO comments. |
| **Described** | Each item states: what, why it exists, cost of keeping it, cost of fixing it. |
| **Linked from code** | `TODO(#123)` references the debt issue ([[objective-quality\|Objective Quality]] §6). |
| **Prioritized** | Debt reviewed and ranked regularly alongside feature work. |
| **Budgeted** | A fixed share of capacity (e.g. 15–20%) goes to debt and maintenance. |
| **Exceptions are debt** | Entries in `quality-exceptions.yaml` are tracked as debt items. |
| **Trend visible** | Debt count, age, and exception-allowlist size are reported over time. |

## 8. Deprecation and removal

| Rule | Pass condition |
|---|---|
| **Announced** | Deprecations announced in CHANGELOG with replacement and removal date. |
| **Marked in code** | Deprecated APIs annotated (`@deprecated`, `#[deprecated]`) with replacement. |
| **Usage measured** | Deprecated paths emit metrics so removal is data-driven. |
| **Actually removed** | Deprecated code is removed on schedule; lingering deprecations are debt. |

## 9. Enforcement

| Mechanism | Enforces |
|---|---|
| **CI: CODEOWNERS coverage** | No unowned paths. |
| **CI: catalog schema** | Every service has a valid catalog entry. |
| **CI: docs checks** | Markdown lint, links, spelling, glossary, required README sections. |
| **CI: license & dependency scan** | Allowed licenses; unused and vulnerable dependencies. |
| **PR template** | "Docs updated / ADR linked / dependency justified, or N/A: <reason>". |
| **Quarterly audit** | Stale owners, stale docs, debt trend, deprecations past due. |

---

**Guiding principle:**

> Own everything. Write it down next to the code. Make day one productive. Treat every dependency as a liability. Track debt like features. Delete what nobody maintains.
