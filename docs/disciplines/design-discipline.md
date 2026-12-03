# Design Discipline

## Philosophy

The cheapest bug is the one caught **before code exists**. Every significant change is decided in writing, reviewed by the right people, and recorded so future engineers know not only *what* was built but *why*.

Companion to [[objective-quality|Objective Quality]], [[testing-philosophy|Testing Philosophy]], and [[release-discipline|Release Discipline]].

Inspired by **Google design docs, Rust RFCs, Python PEPs, Kubernetes KEPs, Michael Nygard's ADRs, and Amazon's working-backwards PR/FAQ**.

### Core principles

- **Write it down before you build it.**
- Problem before solution; goals *and* non-goals.
- Always consider alternatives — a design with one option was not designed.
- Decisions are immutable records; they are superseded, never rewritten.
- One vocabulary from PRD → Design → IDL → Code (see [[objective-quality|Objective Quality]] §1).
- Review effort scales with blast radius and reversibility.
- A design is done when it is approved, not when it is written.

## 1. Artifact flow

```
PRD ──▶ UI Mocks ──▶ Design Doc ──▶ ADR(s) ──▶ IDL ──▶ Code
 what     how it       how it        why this    contract   implementation
 & why    looks        works         choice
```

Every artifact links to the one before it. Every PR links to its design doc or states why none was needed.

## 2. When each artifact is required

| Change | PRD | UI mocks | Design doc | ADR | API review | Threat model |
|---|---|---|---|---|---|---|
| Bug fix / small refactor | — | — | — | — | — | — |
| New user-facing feature | ✅ | ✅ if UI | ✅ if > 1 week | if decision made | if IDL changes | if trust boundary |
| New service or component | ✅ | — | ✅ | ✅ | ✅ | ✅ |
| New / changed public API or IDL | — | — | ✅ | if decision made | ✅ | if trust boundary |
| New dependency, framework, or datastore | — | — | ✅ | ✅ | — | ✅ |
| Data model / schema change | — | — | ✅ | if decision made | — | if PII |
| Cross-team or cross-service change | ✅ | — | ✅ | ✅ | ✅ | — |

**Rule:** if a change is hard to reverse, it requires a design doc regardless of size.

## 3. PRD (Product Requirements Document)

Owned by product; reviewed by engineering and design.

| Section | Contents |
|---|---|
| **Problem** | Who has the problem, evidence it exists, cost of not solving it. |
| **Users & scenarios** | Personas and concrete user journeys. |
| **Goals** | Measurable outcomes. |
| **Non-goals** | Explicitly out of scope. |
| **Success metrics** | How we know it worked; baseline and target. |
| **Requirements** | Functional and non-functional (latency, scale, availability, compliance). |
| **Glossary terms** | New or changed domain terms → must land in `GLOSSARY.yaml`. |
| **Open questions** | Unresolved items with owners. |

## 4. UI mocks and prototypes

**No UI implementation without an approved mock.** See [[ui-discipline|UI Discipline]] for implementation rules.

| Rule | Pass condition |
|---|---|
| **Linked** | Mock is linked from the PRD, design doc, and implementing PRs. |
| **All states** | Empty, loading, error, partial, success, permission-denied, and offline states are designed. |
| **Edge content** | Long text, missing data, large numbers, RTL, and localization expansion are shown. |
| **Responsive** | Mobile, tablet, and desktop breakpoints are covered. |
| **Design-system components** | Mocks use existing design-system components; new components are flagged explicitly. |
| **Accessibility annotated** | Focus order, keyboard interaction, and screen-reader labels are specified. |
| **Glossary vocabulary** | UI copy uses glossary terms; no banned synonyms. |
| **Approved** | Design and product sign-off recorded before implementation starts. |

## 5. Design doc / RFC

Lives in the repo: `docs/design/YYYY-MM-<slug>.md`.

### Template

| Section | Contents |
|---|---|
| **Metadata** | Author(s), reviewers, status (Draft / In Review / Approved / Implemented / Abandoned), links to PRD and mocks. |
| **Context** | Background a new engineer needs. |
| **Goals / Non-goals** | Copied or refined from the PRD. |
| **Proposed design** | Architecture diagram, components, data flow, data model, API/IDL sketch. |
| **Alternatives considered** | At least two, including "do nothing", with reasons for rejection. |
| **Cross-cutting concerns** | Security, privacy, observability, performance, cost, accessibility. |
| **Threat model** | Required when a trust boundary is crossed (§8). |
| **Testing strategy** | Which techniques from [[testing-philosophy\|Testing Philosophy]] apply. |
| **Rollout & rollback** | Feature flags, migrations, staged rollout, how to undo. |
| **Observability** | New metrics, logs, traces, and SLOs (see [[operational-readiness\|Operational Readiness]]). |
| **Open questions** | Unresolved items with owners and deadlines. |

### Review rules

| Rule | Pass condition |
|---|---|
| **Named reviewers** | At least one reviewer from each affected team; a designated approver. |
| **Time-boxed** | Review window declared (e.g. 5 business days); silence is not approval. |
| **Comments resolved** | All comments resolved or explicitly deferred before approval. |
| **Status kept current** | Status updated when implemented or abandoned. |
| **Drift recorded** | Significant implementation deviations produce an ADR or design-doc update. |

## 6. ADRs (Architecture Decision Records)

One decision per record. Lives in `docs/adr/NNNN-<slug>.md`.

### Template

```markdown
# 0007. Use PostgreSQL for the Order store

- Status: Accepted            # Proposed | Accepted | Deprecated | Superseded by 0012
- Date: 2026-11-22
- Deciders: @alice, @bob
- Links: design doc, PRD, issue

## Context
What forces are at play — requirements, constraints, trade-offs.

## Decision
What we decided, in one or two sentences.

## Alternatives considered
Each option with pros and cons.

## Consequences
What becomes easier, what becomes harder, what we must now do.
```

### Rules

| Rule | Pass condition |
|---|---|
| **Numbered** | Sequential, zero-padded, never reused. |
| **Immutable** | Accepted ADRs are not edited except for status; changes produce a new ADR that supersedes the old one. |
| **Bidirectional links** | Superseded ADR links to its replacement and vice versa. |
| **Indexed** | `docs/adr/README.md` lists every ADR with status (generated). |
| **Required triggers** | New datastore, language, framework, major dependency, protocol, architectural pattern, or reversal of a prior decision. |

## 7. API review

Every change to an IDL or public API is reviewed by an API owner.

| Rule | Pass condition |
|---|---|
| **API style guide** | Changes follow the project's API style guide (naming, resource modeling, versioning). |
| **Error model** | Uses the standard error model: stable error codes, human message, machine-readable details. |
| **Pagination** | List endpoints are paginated with opaque cursors. |
| **Idempotency** | Mutating operations accept idempotency keys or are naturally idempotent. |
| **Compatibility** | Breaking changes follow [[release-discipline\|Release Discipline]] §5 versioning. |
| **Vocabulary** | Names come from `GLOSSARY.yaml`. |
| **Documented** | Every method, message, and field has a description. |

## 8. Threat model

Required when a design crosses a trust boundary, handles PII/secrets, or adds an external dependency.

| Section | Contents |
|---|---|
| **Assets** | What we protect (data, credentials, availability). |
| **Trust boundaries** | Where untrusted input enters; data-flow diagram. |
| **Threats** | Enumerated using STRIDE (Spoofing, Tampering, Repudiation, Information disclosure, Denial of service, Elevation of privilege). |
| **Mitigations** | Control for each threat, or accepted risk with owner. |
| **Data classification** | Public / internal / confidential / restricted; PII fields identified; retention period. |

## 9. Enforcement

| Mechanism | Enforces |
|---|---|
| **PR template** | Link to design doc / ADR / mock, or "N/A: <reason>". |
| **CI check** | New IDL files, new services, or new top-level dependencies require a linked design doc or ADR. |
| **ADR lint** | Numbering, required sections, status values, supersede links. |
| **CODEOWNERS** | `docs/adr/`, `docs/design/`, and IDL paths require architecture/API owner review. |
| **Periodic audit** | Design docs stuck in Draft/In Review; implemented designs never marked Implemented. |

---

**Guiding principle:**

> Define the problem before the solution. Show what it looks like before building it. Consider alternatives. Record every decision and why. Let future engineers read the history instead of guessing it.
