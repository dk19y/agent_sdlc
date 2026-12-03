<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/brand/plumb-dark.svg">
  <img src="docs/brand/plumb-light.svg" alt="Plumb" height="56">
</picture>

# Plumb

**An opinionated way to build, test and verify software (SDLC) using agents.**

Give it one line. Plumb lays out the whole life cycle: every document that gets written, every gate it has to pass, and the exact instructions each agent receives.

**[Try the flow → dk19y.github.io/agent_sdlc](https://dk19y.github.io/agent_sdlc/)**

[![The flow for one request at tier T1: the owner gives one line, agents write and review, scripts check, and the owner decides at two red gates.](site/flow.png)](https://dk19y.github.io/agent_sdlc/)

- **Agents do the work.** One writes, another reviews, a third keeps the record. No agent checks its own work.
- **Scripts check what a script can.** Most of the rules that gate a merge are decided by a tool, before anyone spends attention on the change.
- **You decide at the red boxes.** How many there are is up to you: approve every plan, or hear only when something fails.

Behind the flow is a written standard: 585 rules, each a pass condition two reviewers would judge the same way, sorted into four maturity tiers. Version 0.7.0, a draft.

## How it fits together

```mermaid
flowchart LR
    A[Ask<br/>request] --> B[Define<br/>spec, PRD]
    B --> C[Design<br/>mocks, design doc, ADR]
    C --> D[Build<br/>code, tests]
    D --> E[Review<br/>PR, check record]
    E --> F[Release<br/>changelog]
    F --> G[Operate<br/>runbook, postmortem]
    G -. what went wrong becomes a rule .-> R[(Rule set)]
    R -. the standard at every gate .-> B & C & D & E & F
```

Each stage produces a document. Each document has a maker, a checker, and rules it is held to before the next stage starts. How strict the gate is depends on the app's tier and on how much autonomy the owner has given the agents.

Around that loop sits a second one that governs the rules themselves: a constitution, an intake procedure for new rules, and a validator that checks the rule set against its own rules.

## What is in here

| | Count | Where |
|---|---|---|
| Rules | 585 (468 active, 117 proposed) | `standard/rules/*.yaml` |
| Pillars | 13: quality, testing, release, design, operations, UI, ownership, docs, environment, security, AI, collaboration, and rules about rules | `standard/rules/dimensions.yaml` |
| Tiers | 4: T0 prototype, T1 team, T2 production, T3 critical | [maturity-matrix](docs/governance/maturity-matrix.md) |
| Discipline documents | 8, the prose the rules are drawn from | `docs/disciplines/` |
| Flow documents | 21, with 6 roles and 4 autonomy levels | `standard/flow/documents.yaml` |
| Reading chapters | 20, each a question a reviewer faces | `docs/reading/` |
| Checkers | 1: `spec-lint` | `tools/spec-lint/` |

A rule looks like this:

```yaml
- id: OPERATIONS_ERROR_HANDLING_003
  title: Explicit timeout on every outbound call
  maturity_level: 2          # required from T2 Production
  severity: high
  statement: Every outbound call has an explicit timeout.
  rationale: One slow dependency without a timeout blocks threads and cascades into a full outage.
  check:
    method: agent            # tool | agent | attestation
    how: Find every outbound call site; pass if each sets a finite timeout.
  remediation: Route outbound calls through a shared client factory that requires a timeout argument.
```

## Where to start

| You want to | Go to |
|---|---|
| Read the standard | [docs/home.md](docs/home.md), or open `docs/` as a vault in Obsidian and follow the `[[links]]` |
| Start from a real question, such as "what does a reviewer need before merge?" | [docs/reading/](docs/reading/) |
| See what a change has to produce | [docs/flow/flow.md](docs/flow/flow.md) |
| Find out which tier an app is | [maturity-matrix](docs/governance/maturity-matrix.md) §3 |
| See every rule on one page | [docs/governance/rules.md](docs/governance/rules.md) |
| Browse and filter rules in a browser | open `site/index.html` locally |
| Understand how a rule is written and changed | [constitution](docs/governance/constitution.md), [rule-schema](docs/governance/rule-schema.md), [intake](docs/governance/intake.md) |
| Review, comment on and bless rules | `python3 tools/server.py`, then http://localhost:8765 |
| Lint a spec | below |

## Linting a spec

`spec-lint` checks the document at the Define stage: that the required sections exist, that each requirement is one testable sentence in EARS form ("When X, the System shall Y"), that every requirement has an acceptance check, and that every domain word is declared.

```bash
cd tools/spec-lint && go build -o bin/spec-lint .
bin/spec-lint check testdata/vault-bad/upload-files.md
```

```
upload-files.md:9   GLOSS-09 error   REQ-1 links to [[Queue]], which is not a declared term
upload-files.md:10  GLOSS-02 warning REQ-2 shows "document" for [[Upload]], which is neither its name nor an alias
terms/User.md:4     GLOSS-04 error   "User" has unknown kind "person"
```

A spec can carry its own glossary, or sit in a vault where each domain term is a note and a requirement names it with a link. The rules and both formats are in [tools/spec-lint/rules.md](tools/spec-lint/rules.md). Rules that need judgment, such as whether a response is testable, are answered by a model and then guarded by the binary; the steps are in [SKILL.md](tools/spec-lint/SKILL.md).

## Layout

```
docs/        read: the vault
  disciplines/  governance/  foundations/  reading/  agents/  decisions/    written by people
  rules/  areas/  pillars/  tiers/  flow/                                   generated, one note each
standard/    edit: the source of truth
  rules/       the rule records, one YAML file per pillar
  flow/        the documents, roles, autonomy levels and tags of the flow
  reviews/     comments, decisions and recurring reviews of the rules
  VERSION  CHANGELOG.md
tools/       run: validator, Rule Manager, builders, and spec-lint/
site/        generated: the standards site and rule browser
.github/     the workflow that builds and publishes the public site on every push
```

Edit the YAML in `standard/` and the notes people write. Everything else is rebuilt from them.

## What is real and what is not yet

| Works today | Draft or missing |
|---|---|
| The rule set, its validator and the Rule Manager | Only 51 of 468 active rules have a current review |
| The vault, with a check that every link resolves | The flow in `standard/flow/documents.yaml` is not yet approved |
| `spec-lint`, deterministic and model-judged rules | No tool here assesses an app against the rules and gives a tier verdict |
| The catalog and standards site | No rule names `spec-lint` as its check, and its results are not yet in the rule set's finding format |

## Working on it

Needs Python 3 with PyYAML, and Go 1.24 or later for `spec-lint`.

```bash
python3 tools/validate.py       # the rule set against its constitution
python3 tools/build_index.py    # docs/governance/rules.md
python3 tools/build_vault.py    # the generated notes, then check every link
python3 tools/build_catalog.py && python3 tools/build_browser.py && python3 tools/build_site.py
python3 tools/build_pages.py    # the public site, into _site/ (also needs markdown-it-py)
python3 tools/build_pages.py --capture   # also retake the front page's screenshot (needs Chrome and Pillow)
cd tools/spec-lint && go test ./...
```

File names are lower case with hyphens. The conventions for notes and links are in [docs/governance/vault.md](docs/governance/vault.md). A change to a rule goes through [intake](docs/governance/intake.md) and gets a line in [CHANGELOG.md](standard/CHANGELOG.md).
