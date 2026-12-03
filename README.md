# agent_sdlc

How a change goes from a one-line request to running in production when an owner directs agents: the documents written along the way, the standard each one is held to, and the tools that check it.

Start at [docs/home.md](docs/home.md). `docs/` is an Obsidian vault: open that folder in Obsidian to follow the `[[links]]` and see the graph.

## Layout

| Path | What it is |
|---|---|
| `docs/` | The vault. Discipline documents, governance and reading chapters written by people, plus one generated note per rule, area, pillar, tier, document and role. Conventions: [docs/governance/vault.md](docs/governance/vault.md). |
| `rules/` | The rule records, one YAML file per pillar, and `dimensions.yaml`, the tree they sit in. The source of truth for every rule. |
| `flow/` | `documents.yaml` and `tags.yaml`: every document that passes between the owner and the agents, the roles, the autonomy levels, and what a tag brings. Draft. |
| `reviews/` | Comments, decisions and recurring reviews of the rules. |
| `checkers/spec-lint/` | Lints a spec: structure, EARS requirement syntax, glossary as types. Reads a standalone spec or one in a vault of linked term notes. |
| `tools/` | The validator, the Rule Manager, and the builders for the index, vault, catalog and site. |
| `catalog/` | The generated standards site and rule browser. |
| `examples/` | A sample documentation set laid out by purpose. |

File names are lower case with hyphens. The exceptions are the conventional ones (`README.md`, `CHANGELOG.md`, `VERSION`, `SKILL.md`), Python modules, and a spec's term notes, which are named as the term is written.

## The flow

Each stage produces a document, and each document has a gate before the next stage starts. The full table, with who writes and checks each document, is [docs/flow/flow.md](docs/flow/flow.md).

| Stage | Document | Gate | Gate exists today |
|---|---|---|---|
| 1. Ask | Request, with tier, tags and autonomy level | Communicator | no, proposed |
| 2. Define | Spec: one-pager, growing into the PRD at T2 | `spec-lint`, then the owner approves | yes |
| 3. Design | UI mocks, design doc, ADR, threat model, API review, as the kind of change requires | The `DESIGN_` and `SECURITY_THREAT_MODEL_` rules, then the owner approves | rules only |
| 4. Build | Code and tests | The acceptance checks named in the spec; the rules verified on a commit or a pull request | rules only |
| 5. Review | PR description, check record, review verdict | Reviewer | rules only |
| 6. Release | Changelog entry, load test report | Release gate | rules only |
| 7. Operate | Runbook, postmortem | A postmortem is an input to rule intake | rules only |

A second loop governs the rules, not any app: the constitution, intake, and the rule steward, all under `docs/governance/` and `docs/agents/`.

## Run it

```bash
python3 tools/validate.py            # the rule set against its constitution
python3 tools/build_index.py         # docs/governance/rules.md
python3 tools/build_vault.py         # the generated notes, then check every link
python3 tools/build_catalog.py && python3 tools/build_browser.py && python3 tools/build_site.py   # catalog/

cd checkers/spec-lint && go build -o bin/spec-lint . && go test ./...
bin/spec-lint check testdata/vault/upload-files.md
```

The Python tools need PyYAML. The semantic rules of `spec-lint` need a model; the steps are in [checkers/spec-lint/SKILL.md](checkers/spec-lint/SKILL.md).

## Not joined yet

The rule set and the checker sit side by side. These decisions would join them; none has been made.

1. **The spec is not a document in `flow/documents.yaml`.** Either add it, or name it the required form of the one-pager from T1.
2. **No rule names spec-lint.** Rules such as `DESIGN_PRD_001` and `QUALITY_VOCABULARY_003` cover what it checks. Pointing them at it goes through intake.
3. **Where the terms live.** The rule set expects a `GLOSSARY.yaml` per bounded context. A spec in a vault takes its terms from notes. One has to become the source of the other.
4. **Two result vocabularies.** spec-lint reports error, warning, info; a finding in the rule schema §7 is pass, fail, unknown with a severity.
5. **Traceability stops at the spec.** Nothing checks that the acceptance check named for a `REQ-n` exists or ran.
