# agent_sdlc

How a change goes from a one-line request to running in production: the documents written along the way, the standard each one is held to, and the tools that check it.

Two things live here. The **rule set** says what good looks like at each maturity tier. The **checkers** are the tools that test a document or a repo against it. `checkers/spec-lint` is the first.

## The flow

Each stage produces a document, and each document has a gate before the next stage starts. The documents, who writes and checks each, and the tier each starts at are defined in [DOCUMENTS.yaml](DOCUMENTS.yaml) (draft).

| Stage | Document | Gate | Gate exists today |
|---|---|---|---|
| 1. Ask | Request, with tier, tags and autonomy level | Communicator | no, proposed |
| 2. Define | Spec: one-pager, growing into the PRD at T2 | `spec-lint`, then the owner approves | yes |
| 3. Design | UI mocks, design doc, ADR, threat model, API review, as the kind of change requires | The `DESIGN_` and `SECURITY_THREAT_MODEL_` rules, then the owner approves | rules only, checked by an agent |
| 4. Build | Code and tests | The acceptance checks named in the spec; the rules verified on a commit or a pull request | rules only |
| 5. Review | PR description, check record, review verdict | Reviewer | rules only |
| 6. Release | Changelog entry, load test report | Release gate | rules only |
| 7. Operate | Runbook, postmortem | A postmortem is an input to rule intake ([INTAKE.md](INTAKE.md)) | rules only |

A second loop sits around this one and governs the rules, not any app: [CONSTITUTION.md](CONSTITUTION.md), [INTAKE.md](INTAKE.md), and the [rule steward](agents/rule-steward.md).

## Where things are

| Path | What it is |
|---|---|
| `*_DISCIPLINE.md`, `OBJECTIVE_QUALITY.md`, `TESTING_PHILOSOPHY.md`, and the other discipline documents | The sources the rules are drawn from. |
| [FOUNDATIONS.md](FOUNDATIONS.md), [WRITERS.md](WRITERS.md) | The books and writers behind the discipline documents. |
| `rules/`, [RULES.md](RULES.md), [DIMENSIONS.yaml](DIMENSIONS.yaml), [TAGS.yaml](TAGS.yaml) | The rule records, their index, and the tree they sit in. |
| [MATURITY_MATRIX.md](MATURITY_MATRIX.md), [RULE_SCHEMA.md](RULE_SCHEMA.md), [CONSTITUTION.md](CONSTITUTION.md) | What each tier means, the record formats, and the rules about rules. |
| [DOCUMENTS.yaml](DOCUMENTS.yaml) | The flow: roles, autonomy levels, and every document that passes between the owner and the agents. |
| `agents/` | Written roles for standing agents. |
| `tools/` | The validator, the Rule Manager, and the builders for the index, catalog, and site. |
| `checkers/spec-lint/` | Lints a `SPEC.md`: structure, EARS requirement syntax, glossary as types. Rules in [checkers/spec-lint/RULES.md](checkers/spec-lint/RULES.md). |
| `decisions_adr/` | Decisions about this repository. |

## Run it

```bash
python3 tools/validate.py                                  # the rule set against its constitution
cd checkers/spec-lint && go build -o bin/spec-lint . && go test ./...
checkers/spec-lint/bin/spec-lint check <SPEC.md>           # deterministic rules
```

The semantic rules of `spec-lint` need a model; the steps are in [checkers/spec-lint/SKILL.md](checkers/spec-lint/SKILL.md).

## How spec-lint meets the rule set

| The rule set asks | spec-lint checks |
|---|---|
| One-pager: every requirement is one sentence that a test can be written against | EARS shape, `SPEC-04`, `EARS-24` |
| `DESIGN_PRD_001`: the required sections are present | `SPEC-01`, `SPEC-02` |
| `QUALITY_VOCABULARY_003`: domain nouns in docs are glossary-defined | `GLOSS-01` |
| `QUALITY_VOCABULARY_002`: no banned synonyms | `GLOSS-02` (an undeclared synonym of a declared term) |
| Autonomy level "Fully unattended": what it must not do, and the limits | `## Non-goals`, `## Boundaries`, `SPEC-06` |

## Not joined yet

The two halves sit side by side; these decisions would join them. None has been made.

1. **The spec is not a document in DOCUMENTS.yaml.** Either add it, or name it the required form of the one-pager from T1.
2. **No rule names spec-lint.** The rules in the table above are still checked by an agent. Changing that goes through intake.
3. **Two glossaries.** The rule set expects a `GLOSSARY.yaml` per bounded context; a spec carries its own typed glossary.
4. **Two result vocabularies.** spec-lint reports error, warning, info; a finding in RULE_SCHEMA.md §7 is pass, fail, unknown with a severity.
5. **Traceability stops at the spec.** Nothing checks that the acceptance check named for a `REQ-n` exists or ran.
