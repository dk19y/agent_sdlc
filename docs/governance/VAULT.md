# VAULT.md

How the documents in this repository, and the documents an app writes under it, are kept: as a vault of notes that name each other with `[[links]]`.

Status: draft. A convention, not yet a rule. Making any of it a rule goes through [[INTAKE]].

## 1. This repository

`docs/` is an Obsidian vault. Open the folder in Obsidian and start at [[Home]]. On GitHub the same files read as plain Markdown with the links shown in brackets.

| Folder | Written by | Holds |
|---|---|---|
| `disciplines/` | People | The discipline documents the rules are drawn from, such as [[OBJECTIVE_QUALITY]]. |
| `governance/` | People | [[CONSTITUTION]], [[RULE_SCHEMA]], [[MATURITY_MATRIX]], [[INTAKE]], this note. [[RULES]] is generated. |
| `foundations/` | People | [[FOUNDATIONS]] and [[WRITERS]]. |
| `agents/`, `decisions/` | People | Roles for standing agents, such as [[rule-steward]], and decisions about this repository. |
| `rules/`, `areas/`, `pillars/`, `tiers/` | `tools/build_vault.py` | One note per rule, per sub-dimension, per pillar and per tier. |
| `flow/` | `tools/build_vault.py` | [[Flow]], and one note per document, role, autonomy level and tag. |
| `reading/` | `tools/build_vault.py` | One note per reading chapter: a question, the rules that bear on it, the areas to read in full. |

A generated note is replaced on every build. To change one, change its source: `rules/*.yaml`, `flow/*.yaml`, or the chapter in `apogee/`.

## 2. Names

A note is named for what a link to it says, so a link reads the same in prose as the thing it names.

| Note | Named by | Example |
|---|---|---|
| Rule | Its id | [[QUALITY_VOCABULARY_002]] |
| Area (sub-dimension) | Pillar and sub-dimension code | [[QUALITY_VOCABULARY]] |
| Pillar | Its code | [[QUALITY]] |
| Tier | T0 to T3 | [[T2]] |
| Discipline or governance document | Its file name | [[DESIGN_DISCIPLINE]] |
| Document, role, autonomy level, tag | Its name | [[PRD]], [[Reviewer]], [[Merge on green]], [[Personal data]] |
| Reading chapter | Its question, without the question mark | [[What belongs on every commit]] |

No two notes share a name, whatever folder they are in.

## 3. Writing links

- Name a document by its note: `[[DESIGN_DISCIPLINE]] §5`. The section stays outside the link.
- Name a rule by its id: `[[META_RULE_FORM_001]]`.
- Show other words with a bar: `[[QUALITY_VOCABULARY|Domain vocabulary]]`. Inside a table, write the bar as `\|`.
- A file that is not a note, such as `rules/DIMENSIONS.yaml`, keeps an ordinary Markdown link.
- Text inside a code fence is never linked.

## 4. Building and checking

```bash
python3 tools/build_index.py     # docs/governance/RULES.md
python3 tools/build_vault.py     # the generated notes, then the link check
python3 tools/build_vault.py --check
```

The check fails when a link names no note or two notes share a name.

## 5. The documents an app writes

The same shape serves the documents in [[Flow]]. An app keeps its documents in a vault. A domain term is a note with a `kind`; a [[One-pager]], [[PRD]], [[Design doc]] or [[ADR]] names a term by linking to it, and names the document it grew from the same way.

Two rules become mechanical once the terms are notes:

| Rule | In a vault |
|---|---|
| [[QUALITY_VOCABULARY_003]] | A domain noun is declared when its link resolves to a term note. |
| [[DOCS_TRACEABILITY_001]] | A document links to its predecessor, and the link resolves. |

`checkers/spec-lint` reads a spec kept this way. The note format and the rules it applies are in `checkers/spec-lint/RULES.md`, under "Vault document shape"; a worked example is in `checkers/spec-lint/testdata/vault/`.
