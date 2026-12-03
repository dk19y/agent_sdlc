# Vault

How the documents in this repository, and the documents an app writes under it, are kept: as a vault of notes that name each other with `[[links]]`.

Status: draft. A convention, not yet a rule. Making any of it a rule goes through [[intake|Intake]].

## 1. This repository

`docs/` is an Obsidian vault. Open the folder in Obsidian and start at [[home|Home]]. On GitHub the same files read as plain Markdown with the links shown in brackets.

| Folder | Written by | Holds |
|---|---|---|
| `disciplines/` | People | The discipline documents the rules are drawn from, such as [[objective-quality\|Objective Quality]]. |
| `governance/` | People | [[constitution\|Constitution]], [[rule-schema\|Rule Schema]], [[maturity-matrix\|Maturity Matrix]], [[intake\|Intake]], this note. [[rules\|Rules]] is generated. |
| `foundations/` | People | [[foundations\|Foundations]] and [[writers\|Writers]]. |
| `agents/`, `decisions/` | People | Roles for standing agents, such as [[rule-steward\|Rule Steward]], and decisions about this repository. |
| `reading/` | People | One chapter per question: a change followed through the decisions a reviewer faces, the rules that bear on it, the areas to read in full. |
| `rules/`, `areas/`, `pillars/`, `tiers/` | `tools/build_vault.py` | One note per rule, per sub-dimension, per pillar and per tier. |
| `flow/` | `tools/build_vault.py` | [[flow\|Flow]], and one note per document, role, autonomy level and tag. |

A generated note is replaced on every build. To change one, change its source: `standard/rules/*.yaml` or `standard/flow/*.yaml`.

## 2. Names

A note's file name is lower case, its words joined by hyphens. No two notes share a name, whatever folder they are in.

| Note | File name | Link |
|---|---|---|
| Rule | Its id | `[[quality-vocabulary-002]]` |
| Area (sub-dimension) | Pillar and sub-dimension code | `[[quality-vocabulary\|Domain vocabulary]]` |
| Pillar | Its code | `[[quality\|QUALITY]]` |
| Tier | t0 to t3 | `[[t2\|T2]]` |
| Discipline or governance document | Its title | `[[design-discipline\|Design Discipline]]` |
| Document, role, autonomy level, tag | Its name | `[[prd\|PRD]]`, `[[merge-on-green\|Merge on green]]` |
| Reading chapter | Its question | `[[what-belongs-on-every-commit\|What belongs on every commit?]]` |

A rule's id stays as it is everywhere else: `QUALITY_VOCABULARY_002` in the records, in reports and in prose. Only its file name and its link are lower case. Each rule, area, pillar and tier note carries its code as an alias, so a search for the code finds it.

## 3. Writing links

- A link points at the file name and shows readable words: `[[design-discipline|Design Discipline]] §5`. The section stays outside the link.
- A rule is linked by its id alone: `[[meta-rule-form-001]]`.
- Inside a table, write the bar as `\|`.
- A file that is not a note, such as `standard/rules/dimensions.yaml`, keeps an ordinary Markdown link.
- Text inside a code fence is never linked.
- A reading chapter quotes a rule as `> “the statement” [[rule-id]]`. The check below fails when the rule's statement has changed since it was quoted.

## 4. Building and checking

```bash
python3 tools/build_index.py     # docs/governance/rules.md
python3 tools/build_vault.py     # the generated notes, then the check
python3 tools/build_vault.py --check
```

The check fails when a link names no note, two notes share a name, a file name is not lower case with hyphens, or a quoted rule no longer matches its record.

## 5. The documents an app writes

The same shape serves the documents in [[flow|Flow]]. An app keeps its documents in a vault. A domain term is a note with a `kind`; a [[one-pager|One-pager]], [[prd|PRD]], [[design-doc|Design doc]] or [[adr|ADR]] names a term by linking to it, and names the document it grew from the same way.

A term note is the one exception to the naming rule: it is named exactly as the term is written in a sentence (`Web App.md`), because its name is what a link shows.

Two rules become mechanical once the terms are notes:

| Rule | In a vault |
|---|---|
| [[quality-vocabulary-003]] | A domain noun is declared when its link resolves to a term note. |
| [[docs-traceability-001]] | A document links to its predecessor, and the link resolves. |

`tools/spec-lint` reads a spec kept this way. The note format and the rules it applies are in `tools/spec-lint/rules.md`, under "Vault document shape"; a worked example is in `tools/spec-lint/testdata/vault/`.
