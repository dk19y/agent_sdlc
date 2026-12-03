# Maturity Matrix

The level above the rules. It describes **what an app looks like at each maturity tier**, in each dimension, the way an engineering competency matrix describes what an engineer looks like at each level.

The rules in `standard/rules/` are the evidence for this matrix: every rule belongs to exactly one cell (its dimension and its tier). If a rule does not help prove the description in its cell, it is in the wrong cell or the description is wrong.

- The rules about rules: [[constitution|Constitution]]
- Rule records and reports: [[rule-schema|Rule Schema]]
- Dimension tree: [dimensions.yaml](../../standard/rules/dimensions.yaml)
- Rule index: [[rules|Rules]]

## 1. The four tiers

| | T0 Prototype | T1 Team | T2 Production | T3 Critical |
|---|---|---|---|---|
| **In one sentence** | It runs, and I can show it to someone. | A teammate can pick it up and change it safely without asking me. | Strangers depend on it, and we know it is broken before they tell us. | Its failure is an incident for the business, and we can prove what we shipped and that it survives failure. |
| **Who uses it** | The author. | Colleagues. | Customers or other teams. | Many customers, or other teams build on it. |
| **Who maintains it** | One person, from memory. | A team, from the repo. | A team with on-call, from runbooks. | A team with on-call, backed by audits and measurement. |
| **What failure costs** | Nothing. | Colleagues' time. | Users, money, or reputation. | Revenue, safety, or compliance. |
| **How change happens** | Straight to main. | Reviewed PRs with tests in CI. | Designed in writing, rolled out progressively, reversible. | Signed, attested, and gated by error budgets. |
| **What "done" means** | It works on my machine. | It passes CI and a teammate approved it. | It is observable, documented, and can be rolled back. | It has been proven under failure and its provenance is verifiable. |

Tiers are cumulative: a T2 app also looks like a T1 and a T0 app.

## 2. Membership test: which tier does a rule belong to?

A rule goes in the lowest tier whose test it meets.

| Tier | A rule belongs here when... |
|---|---|
| **T0** | Breaking it can hurt someone other than the author even in a throwaway (a leaked secret, restricted data sent to the wrong place, a typosquatted package), **or** following it costs nothing (a formatter). |
| **T1** | A second person needs it to change the code safely. It is cheap, needs no specialist, and pays off within weeks. |
| **T2** | It prevents or shortens a user-facing incident, or makes a production change traceable and reversible. It needs real investment or operational capability. |
| **T3** | It only pays off when failure is very costly or the threat is deliberate. It needs specialists or significant ongoing cost, **or** it is assurance (proof, audit, measurement) that lower-tier practices actually hold. |

A rule's tier is about when it becomes worth its cost, not how important it sounds and not how easy it is to check.

## 3. Which tier is my app?

Answer four questions. The highest tier any answer points to is the app's minimum tier. A team may declare a higher tier, and may only declare a lower one with a recorded waiver.

| Question | T0 | T1 | T2 | T3 |
|---|---|---|---|---|
| **Who uses it?** | Only me. | My team or other colleagues. | Customers, or other teams in production. | A large population, or other teams build on it. |
| **What happens if it is down for a day?** | Nothing. | Colleagues are inconvenienced. | Users are affected; revenue or reputation takes a hit. | Safety, contractual, or business-critical impact. |
| **What data does it touch?** | None, or synthetic. | Internal, non-sensitive. | Personal or customer data. | Regulated data (financial, health, and similar). |
| **How long will it live?** | Days to weeks. | Months. | Years, with on-call. | Years, as a dependency of other systems. |

The declared tier, the answers, and the rule-set version are recorded in the app's `catalog-info.yaml`.

## 4. The matrix

Each cell describes what you would observe in an app at that tier. "Nothing required" means no rule applies yet, not that anything goes.

### QUALITY: Code quality

| Tier | What you would see |
|---|---|
| **T0** | The code is formatted, lint-clean, and follows the language's naming conventions. |
| **T1** | Types are checked in strict mode. Files and functions are small. There is no dead code, no import cycles, and no unexplained suppression. Every TODO points at an issue. A glossary of domain terms exists. |
| **T2** | Public interfaces are defined in an IDL with breaking-change detection. Complexity thresholds and layering are enforced on every PR. Docs, IDL, and code use the same glossary words. Every exception to a rule sits in one owned allowlist. |
| **T3** | Domain concepts are named types at every boundary. Vocabulary coverage is measured. The exception list shrinks over time, and nightly reports show the trend. |

### TESTING: Testing

| Tier | What you would see |
|---|---|
| **T0** | Nothing required. The author tries it by hand. |
| **T1** | Unit and integration tests run on every change. Every fixed bug has a regression test. Tests are independent, have clear assertions, and report enough to reproduce a failure. |
| **T2** | End-to-end tests cover real user workflows. Failure paths are tested as hard as success paths. Tests are hermetic, flaky ones are quarantined, and performance regressions are caught automatically. A release qualification suite gates every release. |
| **T3** | The app is attacked on purpose: fuzzing, fault injection, crash recovery, stress, and soak tests. Mutation testing shows the tests detect defects. Critical invariants are proven where feasible. Deep validation runs nightly and weekly. |

### RELEASE: Release

| Tier | What you would see |
|---|---|
| **T0** | Nothing required. Commits go straight to main. |
| **T1** | Main is protected and always releasable. Changes arrive as small, reviewed PRs with green CI. Commits are atomic, conventional, and linked to issues. Versions follow SemVer and a changelog exists. |
| **T2** | Branches live for days, and unfinished work hides behind flags. The pipeline, not a person, produces versions, tags, and artifacts. Rollouts are progressive with automated health gates, rollback is rehearsed, migrations are backward compatible, and delivery metrics are tracked. |
| **T3** | Commits, tags, and artifacts are signed. Production runs only signed artifacts built from a release tag. Stale branches, long-lived flags, and unsigned history are audited. |

### DESIGN: Design

| Tier | What you would see |
|---|---|
| **T0** | Nothing required. The prototype is the design. |
| **T1** | Significant decisions are written down as design docs and ADRs in the repo. |
| **T2** | Features start from a PRD that says what the product is not, cites its evidence, and is checked against its metrics after launch. Design docs weigh alternatives and are approved by named reviewers. Public APIs get an API review. No UI is built without an approved mock. |
| **T3** | Drift between design and implementation is recorded. CI refuses new services or interfaces without a linked design. Every observable API behavior is treated as a contract. |

### OPERATIONS: Operations

| Tier | What you would see |
|---|---|
| **T0** | Nothing required. The author watches it run. |
| **T1** | Logs are structured. Bad configuration fails at startup with a clear error. Errors keep their cause chain. |
| **T2** | Every request is measured and traceable end to end. Every outbound call has a timeout and bounded retries. The service has health probes, graceful shutdown, SLOs, and a standard dashboard. Alerts fire on user impact and each one links to a runbook. Incidents end with a blameless postmortem and a regression test. |
| **T3** | Error budgets decide whether risky releases go out. Unreliable dependencies sit behind circuit breakers. Profiling is continuous, alert rules are tested, CI enforces instrumentation, and toil is measured and capped. |

### UI: User interface

Applies only to apps with a user interface.

| Tier | What you would see |
|---|---|
| **T0** | Nothing required. The happy path works. |
| **T1** | Loading, empty, error, and success states exist. Markup is semantic and every control has an accessible name. Components are tested by role, not by CSS selector. |
| **T2** | The UI is built from design-system tokens and components and matches the approved mock in every state. It meets WCAG 2.2 AA, checked by tools and by a screen reader. Text is externalized, performance budgets fail the build, and visual, end-to-end, and cross-browser tests run in CI. Client errors and real-user metrics are collected. |
| **T3** | Layouts survive right-to-left text and long translations. Design-tool components and code components share names and tokens. Destructive actions can be undone. |

### OWNERSHIP: Ownership

| Tier | What you would see |
|---|---|
| **T0** | Nothing required. The author owns everything. |
| **T1** | Every path in the repo has an owner whose approval is required. Tech debt is tracked as issues, not only as comments. |
| **T2** | Owners are teams with at least two active people. The service has a catalog entry naming its owner, tier, and dependencies. Debt is described, ranked, and given a share of capacity. Deprecated code is announced, marked, and removed on schedule. |
| **T3** | Stale owners are detected automatically. The catalog is validated in CI. Debt trends and deprecated-path usage are measured, and a quarterly audit checks all of it. |

### DOCS: Documentation

| Tier | What you would see |
|---|---|
| **T0** | Nothing required. |
| **T1** | A README says what the project is and how to run and test it. Docs live in the repo and are reviewed like code. One page states which written artifact each kind of change needs. |
| **T2** | The repo follows the standard layout. API and config reference is generated, never hand-written. Docs change in the same PR as the behavior, and links and style are checked in CI. Architecture diagrams exist as code. Any commit on main can be traced to its PR, its issue, and the design or decision behind it. |
| **T3** | Docs are organized by purpose (tutorial, how-to, reference, explanation). Docs nobody has touched in a year are reviewed or deleted. Complex parts have component diagrams and context maps. |

### ENVIRONMENT: Development environment

| Tier | What you would see |
|---|---|
| **T0** | Nothing required. |
| **T1** | One command turns a fresh checkout into a working environment, including the services the app needs, with pinned tool versions and no real secrets. The same commands run locally and in CI, and hooks catch cheap mistakes before they are committed. One command puts the app in a known state. A contributor guide and an agent instruction file say how work is done here. |
| **T2** | Setup is proven on a clean checkout in CI. Every critical flow can be run by name and fails loudly. A feature map lists features, flows, and invariants, and every invariant is checked by a command. Proof for a PR can be captured by command. A new engineer or agent opens a PR on day one. |
| **T3** | Nothing further required. |

### SECURITY: Security

| Tier | What you would see |
|---|---|
| **T0** | No credentials in any commit. |
| **T1** | Dependencies are locked and each new one is justified. No secrets ship in bundles, no sensitive data lands in logs, and no unsanitized HTML reaches the page. |
| **T2** | Designs that cross a trust boundary have a threat model. Shipped dependencies have no critical or high vulnerabilities, licenses are allowlisted, and updates are automated. Artifacts are built only by CI. Telemetry carries no sensitive data and tracking respects consent. |
| **T3** | Builds are reproducible. Artifacts are signed and ship with provenance and a bill of materials. Threats are enumerated systematically, and each dependency exists in one version. |

### AI: AI-assisted development

Applies only where AI agents contribute code or operate in the workflow.

| Tier | What you would see |
|---|---|
| **T0** | Generated code compiles against real dependencies. New packages are verified to be real and intended. No restricted data goes to an unapproved tool. |
| **T1** | A human who did not write the prompt reviews the diff. Agent code passes the same gates, tests are not weakened, and commits show provenance. Agents hold no production credentials. Every standing agent has a written role and a named autonomy level, and migrations, deploys, money, and credentials always need a human. |
| **T2** | Agent permissions are minimal, versioned, and sandboxed. PRs disclose what was generated and how it was verified. CI flags removed tests and new suppressions. No agent merges unattended outside approved low-risk lanes, and new agents earn write access in stages. Routines run on events, stay silent when nothing changed, and every run leaves a trace. |
| **T3** | Agent-assisted work is measured against the same outcomes as human work (revert rate, defect rate, mutation score), and guardrails tighten when the numbers get worse. |

### COLLABORATION: Collaboration

Proposed in 0.3.0; under review, not yet enforced.

| Tier | What you would see |
|---|---|
| **T0** | Nothing required. One person, one working copy. |
| **T1** | Every task has one owner, one branch, and its own worktree. Nobody touches work they do not own. Every commit shows a real human or agent, and which human an agent acted for. Lockfile and generated-code conflicts are resolved by regenerating. A red main stops all merges until it is fixed or reverted. Handoffs are written down. |
| **T2** | A merge queue keeps main green while many changes land. Parallel worktrees run without colliding on ports, databases, or caches. Migrations, changelogs, and shared registries are structured so concurrent changes do not conflict. Reviews get a response within a day and open work is capped. Only the pipeline or release owners can tag, freezes are enforced automatically, and deployments run one at a time. |
| **T3** | Conflict hot-spots are found from history and restructured. Every fix is tracked across each release line it must reach. |

## 5. How to use the matrix

- **Placing a new rule**: pick the dimension, then apply the membership test in §2. Check that the rule is evidence for the description in that cell.
- **Reviewing tiers**: read a cell, then read its rules in the rule browser. A rule that proves more or less than the cell describes should move.
- **Explaining a report**: a failed rule is reported as a gap against its cell, for example "Operations at T2 expects every outbound call to have a timeout".
- **Changing a cell**: a cell description is part of the rule set and is versioned with it. Changing what a tier means is a major version.
