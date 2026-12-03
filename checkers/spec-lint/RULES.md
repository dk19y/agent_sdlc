# spec-lint — rules

`spec-lint` lints spec documents. Rule IDs are stable; the document format they run on is v0 (`SPEC.md`, below) and will be replaced by a vault-style format — only the parser (`lint/doc.go`, `lint/glossary.go`) changes, the rules run on the parsed model.

Deterministic rules run in the binary (`spec-lint check`). Semantic rules need judgment, so the binary only prepares them (`spec-lint tasks`, one task per rule with all relevant requirements batched); a model answers them, and `spec-lint verify` guards the answers. Semantic findings are never errors: fail becomes `warning`, "unsure" becomes `info`. A model finding is dropped unless its quoted evidence appears verbatim in the requirement, and GLOSS-01 findings are dropped when the noun actually resolves to a declared term, enum value or generic noun.

Severities: `error` (exit code 1), `warning`, `info`.

## v0 document shape

Sections: `## Goal`, `## Glossary`, `## Requirements`, `## Non-goals`, `## Acceptance`, `## Boundaries`. Three line conventions, everything else prose:

    **Upload** (entity) — a file a User submits. Has size (File Size), status (Upload Status). Aliases: file.
    REQ-1: When a User submits an Upload, the Web App shall set the Upload's status to pending.
    - REQ-1: `go test ./upload -run TestSubmitSetsPending`

Glossary kinds (closed — rules decide on them): actor, entity, value, enum, event, feature. Events may carry the `failure` flag. An enum's definition starts with its values. A requirement is held to EARS when it starts with Where/While/When/If or contains "shall"; anything else is free-form (quality, constraint).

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
GLOSS-02 semantic: a noun looks like an undeclared synonym of a declared term.
GLOSS-03 a declared term is used by no requirement or attribute (info).
GLOSS-04 entry malformed, kind missing or unknown, unknown flag, or no definition.
GLOSS-05 a name or alias is declared twice.
GLOSS-06 an enum lists fewer than two values.
GLOSS-07 a definition uses its own term.
GLOSS-08 an attribute's type is neither declared nor builtin.

## Types — EARS slots against glossary kinds

TYPE-01 the system is not a declared actor.
TYPE-02 a While-state uses no declared enum value (warning).
TYPE-05 a Where-clause names no feature.

## Not yet

Coverage rules (every failure event handled by an If…then, every enum value reached, conflicting responses), glossary ↔ code type drift, golden sets to measure semantic-rule precision, inline suppressions.
