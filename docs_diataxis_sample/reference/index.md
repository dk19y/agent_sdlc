# Reference

**Reference tells you exactly what the records, vocabularies, and verdicts are.** It is dry on purpose. It does not teach, explain, or recommend — those are [Tutorials](../tutorials/) and [Explanation](../explanation/).

Use it when you know what you are looking for.

## Records

- [Rule record](./rule-record.md) — every field, required or optional
- [Finding record](./finding-record.md) — what an agent emits per rule per app
- [Waiver record](./waiver-record.md)
- [Attestation record](./attestation-record.md)
- [Review record](./review-record.md)

## Vocabularies (closed lists)

- [Dimensions and sub-dimensions](./dimensions.md)
- [Maturity tiers](./tiers.md) — 0 Prototype, 1 Team, 2 Production, 3 Critical
- [Severity](./severity.md) — critical, high, medium, low
- [Finding status](./finding-status.md) — pass, fail, not_applicable, exempt, unknown, error
- [`applies_when` facts](./applies-when.md)
- [Check methods](./check-methods.md) — tool, agent, attestation
- [Check evidence](./check-evidence.md) — repo, platform, human
- [Cadence](./cadence.md) — commit, pr, nightly, release, weekly, quarterly
- [Rule packs](./packs.md) — base, service, ui, web, ai, meta

## Verdicts

- [Tier verdict](./tier-verdict.md) — the exact rule
- [Report roll-up](./report-rollup.md)
- [Score](./score.md) — medium- and low-severity progress

## Tooling

- [`tools/validate.py`](./tools-validate.md)
- [`tools/check.py`](./tools-check.md)
- [`tools/similar.py`](./tools-similar.md)
- [`tools/server.py`](./tools-server.md)
- [`tools/build_index.py`](./tools-build-index.md)

## Change control

- [Versioning rules](./versioning.md) — patch, minor, major
- [Status workflow](./status-workflow.md) — proposed → active → deprecated → retired
- [Fingerprint](./fingerprint.md) — how review freshness is computed
