# Rule record

A rule is one YAML entry in `rules/<DIMENSION>.yaml`. This page lists every field. For why the record is shaped this way, read [Why rules are records, not prose](../explanation/why-records.md).

## Example

```yaml
- id: OPERATIONS_ERROR_HANDLING_003
  title: Explicit timeout on every outbound call
  dimension: OPERATIONS
  sub_dimension: ERROR_HANDLING
  maturity_level: 2
  severity: high
  statement: Every outbound call has an explicit timeout.
  rationale: One slow dependency without a timeout blocks threads and cascades into a full outage.
  source:
    doc: OPERATIONAL_READINESS.md
    section: "§5"
  applies_when: [makes_outbound_calls]
  check:
    method: agent
    evidence: repo
    how: Find every outbound client construction and call site; confirm a finite timeout is set explicitly or inherited from a shared wrapper that sets one.
    tool_hint: Semgrep or lint rule on client constructors
  cadence: nightly
  remediation: Route outbound calls through a shared client factory that requires a timeout argument.
  exception_policy: allowlist
  pack: service
  status: active
  since: "0.1.0"
```

## Fields

| Field | Required | Values | Notes |
|---|---|---|---|
| `id` | yes | `<PILLAR>_<SUB_DIMENSION>_<NNN>` | Never reused. Before 1.0.0, a moved rule is renamed and records its old ID in `formerly`. |
| `title` | yes | at most 8 words, no trailing period | Table-cell short. |
| `dimension` | yes | a code from [`DIMENSIONS.yaml`](./dimensions.md) | |
| `sub_dimension` | yes | a sub-dimension under that dimension | |
| `maturity_level` | yes | `0`–`3` | The lowest tier at which the rule is required. |
| `severity` | yes | `critical` · `high` · `medium` · `low` | See [Severity](./severity.md). |
| `statement` | yes | one present-tense sentence, at most 40 words | Describes the passing state. No obligation words, no taste words, no "should". |
| `rationale` | yes | one sentence, at most 40 words | Names the failure the rule prevents. |
| `source.doc` | yes | discipline doc the rule came from | `PROPOSED` while in draft. |
| `source.section` | yes | section anchor, e.g. `"§5"` | |
| `gap` | no | `true` when the rule has no discipline doc yet | From [FOUNDATIONS §5](../../FOUNDATIONS.md). |
| `applies_when` | yes | list of facts from the [closed list](./applies-when.md) | Empty list means it applies to every app with the rule's pack. |
| `check.method` | yes | `tool` · `agent` · `attestation` | See [Check methods](./check-methods.md). |
| `check.evidence` | yes | `repo` · `platform` · `human` | |
| `check.how` | yes | one or two sentences | Must test exactly what the statement says — same scope, same threshold. |
| `check.tool_hint` | no | a tool or kind of tool | |
| `cadence` | yes | `commit` · `pr` · `nightly` · `release` · `weekly` · `quarterly` | The cheapest checks run most often. |
| `tags` | no | cross-cutting themes, e.g. `verification` | A rule still has exactly one place in the tree. |
| `formerly` | no | a previous ID | Only valid before 1.0.0. |
| `remediation` | yes | one imperative sentence | The usual fix, specific enough to act on. |
| `exception_policy` | yes | `allowlist` · `none` | Whether a [waiver](./waiver-record.md) may suspend it. |
| `pack` | yes | [one pack](./packs.md) | Every rule belongs to exactly one. |
| `status` | yes | `proposed` · `active` · `deprecated` · `retired` | See [Status workflow](./status-workflow.md). |
| `since` | yes | rule-set version that introduced the rule | |
| `revised` | no | last version in which the meaning, tier, or severity changed | |
| `effective_from` | no | `YYYY-MM-DD` | Reported as upcoming before this date. |
| `retired_reason` | on `retired` | `out_of_scope` · `insufficient_impact` · `not_practical` · `incorrect` · `duplicate` | |
| `superseded_by` | no | ID(s) that replaced the rule | On retired rules. |

## Field standards

Each of `title`, `statement`, `rationale`, `check.how`, and `remediation` has a standard the validator enforces:

- No words of obligation in `title` or `statement`: should, shall, must, ought to, need to, has to, have to.
- No words of taste in `statement`: clean, appropriate, proper, good, reasonable, adequate, sufficient, usable, graceful, significant, meaningful, clear, enough, trivial, complex, nice.
- No empty words in `rationale`: important, best practice, good practice, is required, is needed.

A flagged word is a prompt to rewrite, not a verdict.

## Validation

```sh
python3 tools/validate.py
```

The validator checks:

- schema shape (all required fields present, types correct),
- ID uniqueness and format,
- vocabulary membership (`applies_when`, `severity`, `status`, etc. come from closed lists),
- flagged words in the four text fields,
- `status` progressions (a `retired` rule has a `retired_reason`; an `effective_from` is in the future when `status: proposed`),
- source document exists.

What it does *not* check: whether the statement actually tests what the check says. That is a human review step (`META_RULE_FORM_008`).
