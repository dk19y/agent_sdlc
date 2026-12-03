# Rule Schema

Defines the records this system runs on: the **rule** (what we check), the **finding** (what an agent reports after checking), the **waiver**, and the **attestation**. Also defines rule packs, the closed vocabularies the records use, how a report is rolled up, and how the rule set is versioned.

- The rules about rules, which this schema implements: [[constitution|Constitution]].
- What an app looks like at each tier, the tier membership test, and the tier questionnaire: [[maturity-matrix|Maturity Matrix]].
- The dimension tree: [dimensions.yaml](../../standard/rules/dimensions.yaml).
- The human-readable index of every rule: [[rules|Rules]].
- The full rule records: `rules/<DIMENSION>.yaml`, one file per dimension.
- The current rule-set version: [VERSION](../../standard/VERSION). History: [CHANGELOG.md](../../standard/CHANGELOG.md).

## 1. Maturity tiers

| Tier | Name | Use it when |
|---|---|---|
| 0 | Prototype | Throwaway or solo exploration, no users. |
| 1 | Team | Internal users, more than one contributor. |
| 2 | Production | Real users or data, on-call exists. |
| 3 | Critical | Revenue, safety, or compliance impact; a platform others build on. |

Tiers are cumulative. An app declares its target tier, its packs, and the rule-set version it is assessed against in `catalog-info.yaml`. It must pass every applicable rule whose `maturity_level` is at or below its tier. A rule above the app's tier is still evaluated and reported, but as advisory.

How to choose an app's tier, and how to decide which tier a rule belongs to, are defined in [[maturity-matrix|Maturity Matrix]] §2 and §3.

## 2. Rule record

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
    doc: operational-readiness.md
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

### Fields

| Field | Required | Meaning |
|---|---|---|
| `id` | yes | `<PILLAR>_<SUB_DIMENSION>_<NNN>`. The pillar code is one word, so it is always the first word of the ID. Never reused. Before 1.0.0 a rule that moves is renamed to match its new place and records its old ID in `formerly`; from 1.0.0 on, IDs are frozen and only the `dimension` and `sub_dimension` fields change. |
| `title` | yes | Short label, at most 8 words, no trailing period. Used in report tables. |
| `dimension` | yes | A dimension code from `standard/rules/dimensions.yaml`. |
| `sub_dimension` | yes | A sub-dimension code under that dimension. |
| `maturity_level` | yes | `0`–`3`: the lowest tier at which the rule is required. Assigned by the membership test in [[maturity-matrix\|Maturity Matrix]] §2. |
| `severity` | yes | How bad a violation is once the rule applies. See §4. |
| `statement` | yes | The pass condition, written so two reviewers would agree on pass or fail. |
| `rationale` | yes | One sentence on why the rule exists. Reports quote it as the explanation. |
| `source.doc` | yes | The discipline document the rule came from. |
| `source.section` | yes | The section in that document, e.g. `"§5"`. |
| `gap` | no | `true` when the rule comes from [[foundations\|Foundations]] §5 and no discipline document states it yet. |
| `applies_when` | yes | List of app facts that must all be true for the rule to apply. Empty list means it applies to every app that has the rule's pack. See §5. |
| `check.method` | yes | How the rule is checked. See §6. |
| `check.evidence` | yes | Where the evidence lives. See §6. |
| `check.how` | yes | One or two sentences telling the checking agent what to look at and what counts as a pass. |
| `check.tool_hint` | no | A tool or kind of tool that can check this deterministically. |
| `cadence` | yes | The event that checks the rule. See §6. |
| `tags` | no | Themes that cut across pillars, such as `verification`. A rule still has exactly one place in the tree. |
| `formerly` | no | The rule's previous ID, if it was renamed before 1.0.0. |
| `remediation` | yes | One sentence on the usual fix. |
| `exception_policy` | yes | `allowlist` if a waiver (§8) may suspend it; `none` if it can never be waived. |
| `pack` | yes | The rule pack the rule belongs to. See §3. |
| `status` | yes | `proposed` (drafted and open for review, not evaluated), `active`, `deprecated` (still evaluated, scheduled for retirement), or `retired` (a tombstone, never evaluated). A proposed rule has `source.doc: PROPOSED` until a discipline document states it. See §12. |
| `since` | yes | The rule-set version that introduced the rule. |
| `revised` | no | The last rule-set version in which the rule's meaning, tier, or severity changed. |
| `effective_from` | no | A date (`YYYY-MM-DD`). Before it, the rule is evaluated and reported as upcoming but does not count toward the verdict. |
| `retired_reason` | on `retired` | One of `out_of_scope`, `insufficient_impact`, `not_practical`, `incorrect`, `duplicate`. |
| `superseded_by` | no | On a retired rule: the ID or IDs that replace it (covers merges and splits). |

### Field standards

How each text field is written. A report quotes these fields directly, so they are written to be read on their own.

| Field | Standard | Not this | This |
|---|---|---|---|
| `title` | A phrase that names the subject, at most 8 words. No word of obligation, no trailing period. Reads well as a table cell. | Teams must always set timeouts. | Explicit timeout on every outbound call |
| `statement` | One present-tense sentence, at most 40 words, describing the state in which the rule passes. One condition. No word of obligation, no word of taste. A threshold is given as a number. Ends with a period. | Code should be clean and well tested. | Cyclomatic complexity is at most 10 per function. |
| `rationale` | One sentence, at most 40 words, naming the failure the rule prevents. It does not restate the rule or call it important. | Timeouts are important. | One slow dependency without a timeout blocks threads and cascades into a full outage. |
| `check.how` | One or two sentences saying where to look, what to count, and what counts as a pass. It tests exactly what the statement says: same scope, same threshold. | Review the code for timeouts. | Find every outbound call site; pass if each sets a finite timeout. |
| `remediation` | One sentence in the imperative giving the usual fix, specific enough to act on. It does not say "comply with the rule". Ends with a period. | Timeouts should be added. | Route outbound calls through a shared client factory that requires a timeout. |

Words the validator flags:

| Kind | Words | Why |
|---|---|---|
| Obligation, in `title` and `statement` | should, shall, must, ought to, need to, has to, have to | A statement describes the passing state. "Every call has a timeout" can be true or false; "every call must have a timeout" is an instruction. |
| Taste, in `statement` | clean, appropriate, proper, good, reasonable, adequate, sufficient, usable, graceful, significant, meaningful, clear, enough, trivial, complex, nice | Two reviewers will not agree on them. Replace the word with what would be observed. |
| Empty, in `rationale` | important, best practice, good practice, is required, is needed | They assert the rule matters without saying what goes wrong. |

A flagged word is a prompt to rewrite, not proof of a fault. Where a taste word is the honest name of something defined elsewhere (a "critical" user journey listed in the feature map), say where it is defined.

Whether the check really tests the statement, and whether the rationale really names a consequence, cannot be decided by word lists. Those are judged by review ([[meta-rule-form-008]], [[meta-rule-form-009]]).

## 3. Rule packs

A pack is a set of rules for one kind of app. An app is assessed against the `base` pack plus every pack it declares. Packs are the coarse applicability switch; `applies_when` handles the fine conditions inside a pack.

| Pack | Assessed when the app... |
|---|---|
| `base` | Always. |
| `service` | is deployed and serves requests or runs jobs in production. |
| `ui` | has a user interface of any kind. |
| `web` | delivers its user interface in a browser. Requires `ui`. |
| `ai` | has AI agents contributing code or operating in its workflow. |
| `meta` | Never. These are the [[meta\|META]] rules, applied to the rule set itself by `tools/validate.py`. |

Every rule belongs to exactly one pack. A rule in a pack the app has not declared produces no finding at all. New kinds of app (mobile, machine learning, data pipeline, library) get a new pack, not new conditions on existing rules.

## 4. Severity

Severity is independent of tier: tier says when a rule starts to apply, severity says how much a violation matters once it does.

| Severity | Meaning | Examples |
|---|---|---|
| `critical` | Security exposure, data loss, legal exposure, or no way to recover. | Secrets in commits; no rollback path; restricted data sent to an unapproved service. |
| `high` | Likely to cause a production incident, or blocks changing the system safely. | No timeouts; no regression tests; main not protected. |
| `medium` | Slows the team or erodes maintainability over time. | Function too long; design doc missing alternatives; stale docs. |
| `low` | Consistency and polish. | Commit subject over 72 characters; naming conventions. |

## 5. `applies_when` vocabulary

A closed list. A rule applies only if every listed fact is true of the app; otherwise the finding is `not_applicable`.

| Fact | True when the app... |
|---|---|
| `has_ui` | has a user interface (web, mobile, desktop). |
| `has_design_system` | uses or provides a design system package. |
| `is_service` | is deployed and serves requests or runs jobs in production. |
| `has_public_api` | exposes an API, event, or library surface that other teams or users consume. |
| `has_idl` | defines interfaces in an IDL (Protobuf, OpenAPI, Thrift, AsyncAPI). |
| `has_codegen` | generates code from IDL or another source. |
| `makes_outbound_calls` | calls other services, databases, caches, or external APIs. |
| `has_datastore` | owns persistent data or a schema. |
| `uses_queues` | uses queues or asynchronous jobs. |
| `uses_cache` | uses a cache. |
| `uses_feature_flags` | uses feature flags. |
| `has_releases` | publishes versioned releases (tags, packages, artifacts). |
| `has_release_branches` | maintains release branches or more than one supported release line. |
| `has_dependencies` | has third-party dependencies. |
| `handles_sensitive_data` | handles PII, credentials, or other restricted data. |
| `has_domain_model` | has a domain layer with business vocabulary. |
| `uses_ai_agents` | has AI agents contributing code or operating in its workflow. |
| `is_memory_unsafe` | contains code in a memory-unsafe language (C, C++, `unsafe` Rust). |
| `is_concurrent` | has shared-state concurrency. |
| `has_ffi` | crosses a language boundary through FFI or an ABI. |
| `has_formal_proofs` | has formally verified components. |
| `has_reference_implementation` | has an independent implementation or model to compare against. |
| `implements_standard` | implements an external protocol or standard. |
| `is_multi_platform` | supports more than one OS, architecture, compiler, or runtime. |
| `is_performance_sensitive` | has stated latency, throughput, or resource requirements. |

## 6. Check method and evidence

| `check.method` | Meaning |
|---|---|
| `tool` | A deterministic tool produces pass or fail (linter, type checker, CI job, scanner). The agent runs it or reads its output. |
| `agent` | An agent reads the evidence and judges it against the statement. |
| `attestation` | Only a human can confirm it. The agent looks for a current attestation record (§9). |

| `check.evidence` | Meaning |
|---|---|
| `repo` | Everything needed is in the repository: code, config, docs, git history. |
| `platform` | Evidence lives outside the repo: branch protection, CI settings, dashboards, alerting, production telemetry, issue tracker. |
| `human` | Evidence is a practice or behavior that leaves no reliable artifact. |

| `cadence` | The rule is checked... | Typical checker |
|---|---|---|
| `commit` | on every commit, in seconds | Hooks and deterministic tools on changed files |
| `pr` | on every pull request, in minutes | Deterministic tools, plus the PR reviewer agent on the diff |
| `nightly` | once a day | The nightly auditor agent, reading the whole repository |
| `release` | when a release is cut or tagged | The release gate agent |
| `weekly` | once a week | The platform auditor agent, for evidence outside the repository |
| `quarterly` | once a quarter | Humans renewing attestations; audits |

Cadence follows cost: the cheapest checks run most often. The cadences in the current records are defaults derived from each rule's check method and place in the tree, and are open to review like any other field.

## 7. Finding record

What an agent emits for each rule it evaluates against an app.

```yaml
- rule_id: OPERATIONS_ERROR_HANDLING_003
  status: fail
  enforcement: enforced
  severity: high
  evidence:
    - file: src/clients/payment.py
      line: 42
      note: requests.post() called with no timeout
  explanation: 3 of 11 outbound call sites have no timeout.
  remediation: Route these three calls through http_client.build(timeout=...).
  confidence: high
```

| Field | Required | Meaning |
|---|---|---|
| `rule_id` | yes | The rule evaluated. |
| `status` | yes | See the table below. |
| `enforcement` | yes | `enforced` (counts toward the verdict), `advisory` (the rule's tier is above the app's), or `upcoming` (before the rule's `effective_from`). |
| `severity` | on `fail` | The rule's severity. |
| `evidence` | on `pass` and `fail` | Where the agent looked: `file` and `line`, or a `url`, plus a `note`. |
| `explanation` | yes | What was found, in one or two sentences, with counts where possible. |
| `remediation` | on `fail` | The specific fix for this app, not the generic one. |
| `confidence` | yes | `high`, `medium`, or `low`. |
| `not_applicable_reason` | on `not_applicable` | Which `applies_when` fact is false. |
| `waiver_id` | on `exempt` | The waiver that suspends the rule. |

| `status` | Meaning | Counts in the denominator |
|---|---|---|
| `pass` | The app meets the statement. | Yes |
| `fail` | The app does not meet the statement. | Yes |
| `not_applicable` | An `applies_when` fact is false for this app. | No |
| `exempt` | A current, approved waiver covers this rule. | No, reported separately |
| `unknown` | The agent could not see the evidence, or an attestation is missing or expired. | Yes, as not passed |
| `error` | The check itself broke (tool crashed, timed out). | Yes, as not passed |

An agent must never guess: when it cannot see the evidence, the status is `unknown`.

## 8. Waiver record

A waiver suspends one rule for one app for a limited time. Waivers live in the app's `quality-exceptions.yaml`. Only rules with `exception_policy: allowlist` can be waived.

```yaml
- id: W-2026-014
  rule_id: QUALITY_SIZE_002
  reason: Generated parser exceeds the function length limit; replacement planned.
  requested_by: orders-team
  approved_by: quality-owners
  approved_on: 2026-11-22
  expires: 2027-02-20
  issue: "#482"
```

| Field | Required | Meaning |
|---|---|---|
| `id` | yes | Unique within the app. |
| `rule_id` | yes | The rule being waived. |
| `reason` | yes | Why the rule cannot be met now. |
| `requested_by` | yes | The owning team. |
| `approved_by` | yes | The owner of the rule's dimension. A team cannot approve its own waiver. |
| `approved_on` | yes | Date of approval. |
| `expires` | yes | At most 90 days after approval. On expiry the rule is evaluated normally again. |
| `issue` | yes | The tracked work that will remove the need for the waiver. Waivers are tech debt. |

A waiver for the app's tier itself (declaring a lower tier than the questionnaire gives) uses the same record with `rule_id: TIER`.

## 9. Attestation record

For rules with `check.method: attestation`, a person states that the practice holds. Attestations live next to the waivers.

```yaml
- rule_id: OPERATIONS_INCIDENTS_001
  attested_by: jane.doe
  attested_on: 2026-11-22
  valid_until: 2027-05-22
  note: Reviewed the last four postmortems; none assign individual blame.
```

An attestation is valid for at most 180 days. Without a current attestation the finding is `unknown`.

## 10. Report and tier verdict

A report for one app records the app's declared tier, its packs, the rule-set version, a roll-up, and the findings.

- **Roll-up**: counts of each status per dimension and per sub-dimension, for enforced findings only.
- **Tier verdict**: the app meets tier N when, among enforced findings for rules at or below N, there is no `fail`, `unknown`, or `error` at `critical` or `high` severity.
- **Score**: the share of enforced `medium` and `low` findings that pass, per dimension. It shows progress between tiers and does not affect the verdict.
- **Waivers**: the verdict always states how many rules are exempt, for example "meets T2 with 4 waivers".
- **Next to fix**: the failing enforced rules, sorted by severity, then by tier, each explained as a gap against its cell in [[maturity-matrix|Maturity Matrix]].
- **Advisory and upcoming** findings are listed in their own sections.

## 11. Versioning

The rule set has one semantic version, stored in `VERSION` and tagged in git.

| Bump | What may change | Effect on an app that meets its tier today |
|---|---|---|
| Patch | Wording, rationale, check instructions, remediation, tool hints. A rule may be loosened, never tightened. | Cannot stop meeting its tier. |
| Minor | New rules (with an `effective_from` at least one minor release ahead), retired or deprecated rules, severity changes, a tier lowered, new packs or facts. | May fail new rules once they take effect. |
| Major | A tier raised, a rule's meaning changed, a matrix cell redefined, the tree restructured. | May fail existing rules. |

Rules for change:

- **IDs are permanent.** A retired rule stays in its file as a tombstone with `status: retired`, a `retired_reason`, and `superseded_by` where relevant.
- **Every release has a changelog entry** listing added, changed, moved, deprecated, and retired rules by ID.
- **Apps pin a version.** A report is always made against the pinned version. Moving to a new major version is a deliberate step, and the last report against the old version is kept.
- **Before 1.0.0** the rule set is a draft: tiers, severities, and the tree may change in any release.

## 12. Review and tracking

Every change to the rule set goes through the same loop, so it can be reviewed before it is enforced and traced afterwards.

1. **Propose.** A new rule is added with `status: proposed`. It appears in the rule browser and the comment server but is never evaluated.
2. **Review.** Reviewers comment on the rule, or on its whole sub-dimension, in the comment server (`python3 tools/server.py`). Comments are stored in `standard/reviews/comments.yaml` with a target, author, time, and status.
3. **Resolve.** Each comment is answered by a change to the rule or by a reply, then marked resolved. A rule with open comments does not become active.
4. **Activate.** The rule becomes `active` in a minor release, with an `effective_from` date, a source document that states it, and a changelog entry.
5. **Track.** The changelog lists every rule that was added, changed, moved, or retired, by ID. Existing rules are challenged the same way: comment, resolve, release.

`standard/reviews/comments.yaml` is committed with the rule set, so the discussion behind a change stays with the change.

### Recurring review

Every rule is re-read on a schedule, whether or not anything prompted it. The record of that lives in `standard/reviews/rule-reviews.yaml`, one entry per rule, written by the Rule Manager.

```yaml
- rule_id: OPERATIONS_ERROR_HANDLING_003
  reviewed_on: '2026-11-22'
  reviewed_by: dhana
  fingerprint: 3f9a1c0b7e2d
  flagged: false
  flag_note: ''
```

| Field | Meaning |
|---|---|
| `reviewed_on`, `reviewed_by` | When the rule was last blessed, and by whom. |
| `fingerprint` | A hash of the rule's substantive fields at the moment it was blessed. |
| `flagged`, `flag_note` | The reviewer wants to come back to this rule, and why. A flag does not change the last review. |

A rule's review is in one of four states:

| State | Meaning |
|---|---|
| Never reviewed | No one has blessed it. |
| Current | Blessed, unchanged since, and blessed within the last 90 days. |
| Changed | Blessed, but its title, statement, rationale, check, tier, severity, applicability, cadence, remediation, pack, or status has changed since. |
| Overdue | Blessed more than 90 days ago. |

The review is kept beside the rule, not inside it, for two reasons: blessing a rule is not a change to the rule, and a review has to go stale by itself when the rule's text changes.
