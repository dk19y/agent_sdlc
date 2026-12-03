# spec-lint — rules

`spec-lint` lints spec documents. Rule IDs are stable. A spec comes in one of two shapes, both below: v0, one file that carries its own glossary, and the vault shape, where the glossary is the linked notes around the spec. Only the parser differs (`lint/doc.go`, `lint/glossary.go`, `lint/vault.go`); the rules run on the same parsed model.

Deterministic rules run in the binary (`spec-lint check`). Semantic rules need judgment, so the binary only prepares them (`spec-lint tasks`, one task per rule with all relevant requirements batched); a model answers them, and `spec-lint verify` guards the answers. Semantic findings are never errors: fail becomes `warning`, "unsure" becomes `info`. A model finding is dropped unless its quoted evidence appears verbatim in the requirement, and GLOSS-01 findings are dropped when the noun actually resolves to a declared term, enum value or generic noun.

Severities: `error` (exit code 1), `warning`, `info`.

## v0 document shape

Sections: `## Goal`, `## Glossary`, `## Requirements`, `## Non-goals`, `## Acceptance`, `## Boundaries`. Three line conventions, everything else prose:

    **Upload** (entity) — a file a User submits. Has size (File Size), status (Upload Status). Aliases: file.
    REQ-1: When a User submits an Upload, the Web App shall set the Upload's status to pending.
    - REQ-1: `go test ./upload -run TestSubmitSetsPending`

Glossary kinds (closed — rules decide on them): actor, entity, value, enum, event, feature. Events may carry the `failure` flag. An enum's definition starts with its values. A requirement is held to EARS when it starts with Where/While/When/If or contains "shall"; anything else is free-form (quality, constraint).

## Vault document shape

A spec with no `## Glossary` section takes its terms from the vault it sits in: the nearest folder above it that holds `.obsidian/`, or its own folder when there is none. The other five sections are as in v0. Example: `testdata/vault/`.

Every note in the vault whose properties name a `kind` is a term. The note's name is the term's name, `aliases` are its aliases, `failure: true` is the failure flag, and its text up to the first `## ` heading is the definition, written as in v0. A note with no `kind` is some other document and is left alone.

    terms/Upload.md
    ---
    kind: entity
    aliases: [file]
    ---
    A file a [[User]] submits. Has size ([[File Size]]), status ([[Upload Status]]).

    REQ-1: When a [[User]] submits an [[Upload]], the [[Web App]] shall set the [[Upload]]'s status to pending.

A term note is named exactly as the term is written in a sentence (`Web App.md`), because the name is what a link shows. Every other note, the spec included, is named in lower case with hyphens. A link names a term by the note's name. `[[Upload|file]]` shows "file" for the term Upload. Before any rule runs, each link is reduced to the words it shows, so every rule, and the model, reads the same sentence as in v0. Terms can be shared by every spec in the vault. A finding about a term is reported at the term's note.

## Document — SPEC

SPEC-01 a required section is missing (Goal, Glossary, Requirements, Acceptance: error; Non-goals, Boundaries: warning).
SPEC-02 a required section is empty.
SPEC-03 requirement ID malformed or duplicated, or Requirements has text but no `REQ-n:` items.
SPEC-04 a requirement has no acceptance check.
SPEC-05 an acceptance check references an unknown requirement.
SPEC-06 Boundaries lacks one of Always / Ask first / Never.
SPEC-10 vague term in a requirement (quickly, robust, appropriate, as needed, …).
SPEC-11 "and/or".
SPEC-12 placeholder (TBD, TODO, ???) — error.
SPEC-13 a bound without a unit ("within 2").

## EARS shape

EARS-01 tries to be EARS but does not parse (no "shall", missing comma before the system, non-keyword preamble).
EARS-02 clauses out of order (Where → While → When/If) or a repeated When/If/Where.
EARS-03 more than one "shall"; or a free-form requirement uses must/should/will/may (info).
EARS-04 If without then, or then without If.
EARS-05 When and If in one requirement.
EARS-06 the response states more than one behaviour.
EARS-07 the trigger has alternatives ("or").
EARS-08 passive response ("shall be notified").
EARS-09 negative requirement, "shall not" (info).
EARS-20 semantic: the When-trigger is a lasting state, not an event.
EARS-22 semantic: keyword mismatch — a failure under When, or normal operation under If.
EARS-24 semantic: the response is not externally observable or testable.

## Glossary — GLOSS

GLOSS-01 semantic: a domain noun in a requirement is not declared.
GLOSS-02 semantic: a noun looks like an undeclared synonym of a declared term. Deterministic for a link: `[[Upload|document]]` shows a word that is neither the term's name nor an alias.
GLOSS-03 a declared term is used by no requirement or attribute (info).
GLOSS-04 entry malformed, kind missing or unknown, unknown flag, or no definition.
GLOSS-05 a name or alias is declared twice.
GLOSS-06 an enum lists fewer than two values.
GLOSS-07 a definition uses its own term.
GLOSS-08 an attribute's type is neither declared nor builtin.
GLOSS-09 a link in a requirement or a definition names no declared term — error.

## Types — EARS slots against glossary kinds

TYPE-01 the system is not a declared actor.
TYPE-02 a While-state uses no declared enum value (warning).
TYPE-05 a Where-clause names no feature.

## Not yet

Coverage rules (every failure event handled by an If…then, every enum value reached, conflicting responses), glossary ↔ code type drift, golden sets to measure semantic-rule precision, inline suppressions.
