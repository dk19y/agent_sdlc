# Foundations

## Philosophy

The rules in this repository are not arbitrary. They are distilled from a small set of books that have shaped strong software engineers for decades. This document records **the ideas that matter**, where they come from, and which of our rules they justify.

The ideas matter more, not less, in an era of AI-assisted development: agents generate code quickly but have no taste of their own. Durable ideas must be written down and turned into rules.

## 1. Design and complexity

### A Philosophy of Software Design — John Ousterhout

The most important book for day-to-day code.

| Idea | Meaning | Where it lands |
|---|---|---|
| **Complexity = dependencies + obscurity** | Complexity is anything that makes a system hard to understand or modify. It comes from things depending on each other and from things that are not obvious. | [[objective-quality\|Objective Quality]] |
| **Deep modules** | A good module has a simple interface hiding a powerful implementation. Shallow modules — big interface, little functionality — are a red flag. | [[objective-quality\|Objective Quality]] §4 |
| **Information hiding** | Each module encapsulates design decisions. Information leakage — the same knowledge appearing in multiple modules — is a red flag. | [[design-discipline\|Design Discipline]], [[objective-quality\|Objective Quality]] §6 |
| **Define errors out of existence** | Design APIs so error cases cannot occur, rather than forcing every caller to handle them. | [[design-discipline\|Design Discipline]] §7 |
| **Strategic vs. tactical programming** | Tactical programming gets it working; strategic programming invests 10–20% in good design. Tactical tornadoes leave debt behind. | [[ownership-and-docs\|Ownership and Docs]] §7 |
| **Design it twice** | Always consider at least two designs before choosing. | [[design-discipline\|Design Discipline]] §5 (alternatives considered) |
| **Comments describe what isn't obvious** | Comments capture intent, invariants, units, and rationale — things the code cannot say. | [[objective-quality\|Objective Quality]] §6 |
| **Pull complexity downward** | It is better for a module's implementer to suffer complexity than for all its callers to. | [[design-discipline\|Design Discipline]] §7 |

**Tension to manage:** Ousterhout warns that hard function-length limits produce shallow, fragmented code ("classitis"). Size limits in [[objective-quality|Objective Quality]] §4 should be applied with depth in mind, not as a reason to split cohesive logic.

### Domain-Driven Design — Eric Evans

| Idea | Meaning | Where it lands |
|---|---|---|
| **Ubiquitous language** | One vocabulary shared by domain experts and engineers, used in conversation, docs, and code. | [[objective-quality\|Objective Quality]] §1 (GLOSSARY.yaml) |
| **Bounded contexts** | A term has one precise meaning *within a context*. "Order" in Billing and "Order" in Shipping may differ. Each context has its own model and glossary. | [[objective-quality\|Objective Quality]] §1 |
| **Context maps** | Explicitly document how bounded contexts relate and translate between each other. | [[design-discipline\|Design Discipline]], [[ownership-and-docs\|Ownership and Docs]] §4 |
| **Entities, value objects, aggregates** | Model identity, immutable values, and consistency boundaries explicitly. | [[objective-quality\|Objective Quality]] §3 (domain types) |

### The Pragmatic Programmer — Andrew Hunt & David Thomas

| Idea | Meaning | Where it lands |
|---|---|---|
| **DRY is about knowledge** | Every piece of *knowledge* has a single authoritative representation. Identical-looking code encoding different rules is not duplication. | [[objective-quality\|Objective Quality]] §4 |
| **Orthogonality** | Changing one thing should not affect unrelated things. | [[objective-quality\|Objective Quality]] §6 (layering) |
| **Broken windows** | Tolerated mess invites more mess. Fix small problems immediately. | [[objective-quality\|Objective Quality]] (strict gates) |
| **Tracer bullets** | Build a thin, working end-to-end slice first, then flesh it out. | [[design-discipline\|Design Discipline]] |
| **Don't program by coincidence** | Know *why* the code works, not just that it seems to. | [[testing-philosophy\|Testing Philosophy]] |
| **Automate everything** | Manual procedures drift; automated ones are repeatable. | [[release-discipline\|Release Discipline]], [[ownership-and-docs\|Ownership and Docs]] §5 |

### Tidy First? — Kent Beck

| Idea | Meaning | Where it lands |
|---|---|---|
| **Separate structure from behavior** | Structural changes (refactors, renames, moves) and behavioral changes go in separate commits and PRs. | [[release-discipline\|Release Discipline]] §1, §4 |
| **Tidy first, when it pays** | Small tidyings before a change make the change easier; do them when the payoff is near. | [[ownership-and-docs\|Ownership and Docs]] §7 |
| **Coupling drives cost** | The cost of software is dominated by the cost of changing it, which is dominated by coupling. | [[objective-quality\|Objective Quality]] §6 |

### Working Effectively with Legacy Code — Michael Feathers

| Idea | Meaning | Where it lands |
|---|---|---|
| **Legacy code = code without tests** | Age doesn't make code legacy; lack of tests does. | [[testing-philosophy\|Testing Philosophy]] |
| **Characterization tests** | Before changing untested code, write tests that pin down its current behavior. | [[testing-philosophy\|Testing Philosophy]] §1 |
| **Seams** | Places where behavior can be altered without editing the code — the entry point for testing. | [[testing-philosophy\|Testing Philosophy]] §2 (dependency injection) |

## 2. Usability — for users and for developers

### The Design of Everyday Things — Don Norman

| Idea | Meaning | Where it lands |
|---|---|---|
| **Affordances & signifiers** | It should be obvious what can be done and how. | [[ui-discipline\|UI Discipline]], [[design-discipline\|Design Discipline]] §7 |
| **Mapping** | Controls relate naturally to their effects. | [[ui-discipline\|UI Discipline]] |
| **Feedback** | Every action produces an immediate, visible result. | [[ui-discipline\|UI Discipline]] §2 |
| **Constraints** | Make wrong actions impossible rather than warning about them. | [[objective-quality\|Objective Quality]] §3 (types), [[design-discipline\|Design Discipline]] §7 |
| **Conceptual models** | The user's mental model should match how the system actually behaves. | [[design-discipline\|Design Discipline]], [[objective-quality\|Objective Quality]] §1 |
| **Gulfs of execution & evaluation** | How hard it is to figure out how to act, and how hard it is to tell what happened. | [[ui-discipline\|UI Discipline]], [[operational-readiness\|Operational Readiness]] |
| **"Human error" is design error** | If people repeatedly make the same mistake, the design is wrong. | Everywhere |

**Key extension:** these principles apply equally to **APIs, CLIs, error messages, configuration, and developer tools**. Developers are users too. An API that is easy to misuse is a design failure.

### The Humane Interface — Jef Raskin

| Idea | Meaning | Where it lands |
|---|---|---|
| **Modes cause errors** | The same action meaning different things in different states causes mistakes. Avoid modes or make them unmistakable. | [[ui-discipline\|UI Discipline]], [[design-discipline\|Design Discipline]] §7 |
| **Habituation** | Users act on autopilot; confirmation dialogs become reflexive and protect nothing. | [[ui-discipline\|UI Discipline]] |
| **Undo over confirmation** | Make actions reversible instead of asking "Are you sure?". | [[ui-discipline\|UI Discipline]], [[release-discipline\|Release Discipline]] §10 (rollback) |
| **Keyboard-first & monotony** | Efficient interfaces are keyboard-operable and offer one way to do each thing. | [[ui-discipline\|UI Discipline]] §3 |

### Don't Make Me Think — Steve Krug

| Idea | Meaning | Where it lands |
|---|---|---|
| **Self-evident over self-explanatory** | If it needs explaining, it isn't obvious enough. | [[ui-discipline\|UI Discipline]], [[ownership-and-docs\|Ownership and Docs]] |
| **Users scan, not read** | Design for scanning: clear hierarchy, short copy, obvious actions. | [[ui-discipline\|UI Discipline]] §4, [[ownership-and-docs\|Ownership and Docs]] §3 |
| **Usability testing is cheap** | Watching a few users find problems beats debating them. | [[ui-discipline\|UI Discipline]] §6 |

## 3. Engineering at scale

### Software Engineering at Google — Titus Winters, Tom Manshreck, Hyrum Wright

| Idea | Meaning | Where it lands |
|---|---|---|
| **Programming integrated over time** | Software engineering is programming plus time and scale. Judge every decision by the expected lifespan of the code. | Everywhere |
| **Hyrum's Law** | With enough users, every observable behavior of a system will be depended on by somebody — documented or not. | [[design-discipline\|Design Discipline]] §7, [[ownership-and-docs\|Ownership and Docs]] §8 |
| **The Beyoncé Rule** | "If you liked it, you should have put a test on it." Infrastructure changes that break untested code are the code owner's problem. | [[testing-philosophy\|Testing Philosophy]] |
| **Shift left** | Find problems as early as possible — in the editor, then pre-commit, then review, then CI. | [[release-discipline\|Release Discipline]] §2, [[objective-quality\|Objective Quality]] |
| **Code review for readability** | Review ensures code is understandable to others, consistent, and owned. | [[release-discipline\|Release Discipline]] §4 |
| **One-version rule** | One version of each dependency across the codebase. | [[ownership-and-docs\|Ownership and Docs]] §6 |
| **Deprecation is a skill** | Removing old systems deliberately is as important as building new ones. | [[ownership-and-docs\|Ownership and Docs]] §8 |
| **Knowledge sharing scales** | Documentation, mentoring, and written standards scale teams; tribal knowledge does not. | [[ownership-and-docs\|Ownership and Docs]] |

### Site Reliability Engineering — Google (Beyer, Jones, Petoff, Murphy)

| Idea | Meaning | Where it lands |
|---|---|---|
| **SLOs and error budgets** | Reliability is a target, not an absolute. The error budget balances velocity against stability. | [[operational-readiness\|Operational Readiness]] §7 |
| **Toil** | Manual, repetitive, automatable work that scales with load. Measure it and cap it. | [[ownership-and-docs\|Ownership and Docs]], [[operational-readiness\|Operational Readiness]] |
| **Blameless postmortems** | Focus on systems and processes, not individuals. | [[operational-readiness\|Operational Readiness]] §10 |
| **Alert on symptoms** | Page on user impact, not on causes. | [[operational-readiness\|Operational Readiness]] §7 |

### Accelerate — Nicole Forsgren, Jez Humble, Gene Kim

| Idea | Meaning | Where it lands |
|---|---|---|
| **DORA metrics** | Four objective measures of delivery performance: **deployment frequency, lead time for changes, change failure rate, time to restore service**. | [[release-discipline\|Release Discipline]] |
| **Speed and stability are not trade-offs** | High performers are both faster and more stable. | [[release-discipline\|Release Discipline]] |
| **Trunk-based development & CI** | Small batches integrated continuously predict high performance. | [[release-discipline\|Release Discipline]] §3 |
| **Loosely coupled architecture** | Teams that can test and deploy independently deliver better. | [[design-discipline\|Design Discipline]] |

### Release It! — Michael Nygard

| Idea | Meaning | Where it lands |
|---|---|---|
| **Stability patterns** | Timeouts, circuit breakers, bulkheads, fail fast, steady state. | [[operational-readiness\|Operational Readiness]] §5 |
| **Stability antipatterns** | Integration points, cascading failures, unbounded result sets, blocked threads. | [[operational-readiness\|Operational Readiness]] §5 |
| **Design for production** | Production is the only environment that matters; design for it from the start. | [[operational-readiness\|Operational Readiness]] |
| **Architecture Decision Records** | Nygard proposed the ADR format. | [[design-discipline\|Design Discipline]] §6 |

### Designing Data-Intensive Applications — Martin Kleppmann

| Idea | Meaning | Where it lands |
|---|---|---|
| **Reliability, scalability, maintainability** | The three concerns of data systems, traded off explicitly. | [[design-discipline\|Design Discipline]] §5 |
| **Explicit consistency models** | State which guarantees you provide: linearizability, serializability, eventual consistency. | [[design-discipline\|Design Discipline]] §5, [[testing-philosophy\|Testing Philosophy]] §3 |
| **The log as a foundation** | Append-only logs unify replication, streams, and derived data. | [[design-discipline\|Design Discipline]] |
| **Schema evolution** | Data outlives code; encodings must be forward and backward compatible. | [[design-discipline\|Design Discipline]] §7, [[release-discipline\|Release Discipline]] §10 |

## 4. People, teams, and systems

### The Mythical Man-Month — Fred Brooks

| Idea | Meaning | Where it lands |
|---|---|---|
| **Conceptual integrity** | The most important property of a system is a single, coherent design vision. | [[design-discipline\|Design Discipline]], this repository |
| **Brooks's Law** | Adding people to a late project makes it later. | — |
| **No Silver Bullet** | Essential complexity cannot be eliminated by tools; only accidental complexity can. | Everywhere |
| **Plan to throw one away** | The first version teaches you what the system should be. | [[design-discipline\|Design Discipline]] (prototypes) |

### Conway's Law — Melvin Conway

| Idea | Meaning | Where it lands |
|---|---|---|
| **Systems mirror communication structure** | Organizations produce designs that copy their communication structures. Design teams and architecture together. | [[ownership-and-docs\|Ownership and Docs]] §1–2 |

### Team Topologies — Matthew Skelton & Manuel Pais

| Idea | Meaning | Where it lands |
|---|---|---|
| **Cognitive load is a design constraint** | Size module and service boundaries so one team can hold them in their heads. | [[ownership-and-docs\|Ownership and Docs]] §1 |
| **Inverse Conway maneuver** | Shape teams to produce the architecture you want. | [[ownership-and-docs\|Ownership and Docs]] |
| **Team types** | Stream-aligned, platform, enabling, and complicated-subsystem teams. | [[ownership-and-docs\|Ownership and Docs]] |

### Staff Engineer — Will Larson / The Staff Engineer's Path — Tanya Reilly

| Idea | Meaning | Where it lands |
|---|---|---|
| **Write it down** | Written standards, design docs, and strategies scale influence beyond one person. | This repository |
| **Set technical direction** | Staff engineers define where the system is going and why. | [[design-discipline\|Design Discipline]] |
| **Raise the floor** | Make the default path the good path so everyone's work improves. | All discipline docs |
| **Big picture, execution, leveling up** | The three pillars of staff work: strategy, delivering hard projects, and growing others. | — |

## 5. Gaps these books expose

Ideas from these books not yet fully reflected in the discipline documents:

1. **DORA metrics** (Accelerate) — objective delivery measurement.
2. **Hyrum's Law** (SWE at Google) — all observable API behavior is a contract.
3. **Bounded contexts** (DDD) — one glossary per context, not one global glossary.
4. **Deep modules vs. size limits** (Ousterhout) — measure depth, not just length.
5. **Structure vs. behavior separation** (Tidy First?) — separate commits and PRs.
6. **Norman's principles for developer experience** — APIs, CLIs, and error messages as designed interfaces.
7. **Undo over confirmation** (Raskin) — reversible actions instead of dialogs.
8. **Toil** (SRE) — measure and cap manual repetitive work.

## 6. Reading list

| Book | Author(s) | Read for |
|---|---|---|
| A Philosophy of Software Design | John Ousterhout | Managing complexity in code |
| Domain-Driven Design | Eric Evans | Modeling and vocabulary |
| The Pragmatic Programmer | Andrew Hunt & David Thomas | Craft and habits |
| Tidy First? | Kent Beck | Small, safe structural change |
| Working Effectively with Legacy Code | Michael Feathers | Changing untested code safely |
| The Design of Everyday Things | Don Norman | Usability principles |
| The Humane Interface | Jef Raskin | Modes, habituation, keyboard-first design |
| Don't Make Me Think | Steve Krug | Practical web usability |
| Software Engineering at Google | Winters, Manshreck, Wright | Engineering over time and scale |
| Site Reliability Engineering | Beyer, Jones, Petoff, Murphy | Running production systems |
| Accelerate | Forsgren, Humble, Kim | Measuring delivery performance |
| Release It! | Michael Nygard | Production stability |
| Designing Data-Intensive Applications | Martin Kleppmann | Data systems and trade-offs |
| The Mythical Man-Month | Fred Brooks | Projects, people, conceptual integrity |
| Team Topologies | Skelton & Pais | Team structure and cognitive load |
| Staff Engineer / The Staff Engineer's Path | Will Larson / Tanya Reilly | Technical leadership |

---

**Guiding principle:**

> Fight complexity. Speak the domain's language. Make the right thing easy and the wrong thing impossible. Engineer for time, not just for today. Measure delivery. Write it down so the ideas outlive the people.
