# Intake

How the rule set maintains itself: where proposed changes come from, how each one is decided, where the decision is recorded, and how rules that no longer earn their place leave.

This is the working procedure behind Article 6 of [[constitution|Constitution]]. The rule steward ([[rule-steward|Rule Steward]]) runs it; people approve its outcomes.

## 1. Where proposals come from

The process is fed by signals, not by someone remembering to review the rules.

| Source | The signal | Usual outcome |
|---|---|---|
| **Incident or postmortem** | The detection review names a check that would have caught it. | New rule, or an existing rule moved to a lower tier. |
| **Comment** | An open comment on a rule or sub-dimension in `standard/reviews/comments.yaml`. | Amend the rule, or reply and resolve. |
| **Disputed finding** | A team shows that a `fail` was wrong. | Amend the statement or the check instructions. |
| **Waivers** | The same rule is waived by many apps. | Wrong tier, or wrong rule: amend or retire. |
| **Finding statistics** | A rule never fails, or is always `unknown`. | Automate it, fix its check, or retire it. |
| **Validator** | A constitution rule fails. | Restructure: move tiers, merge or split sub-dimensions. |
| **Outside source** | A book, framework, or another team's practice. | Usually an amendment; sometimes new rules. |
| **New kind of app** | Rules keep coming back `not_applicable` or misapplied. | A new pack or a new `applies_when` fact. |

## 2. The decision ladder

Take one proposal at a time and stop at the first step that settles it. The steps are ordered from the cheapest outcome to the most expensive, so the rule set changes as little as it can.

| Step | Question | Test | Outcome if yes |
|---|---|---|---|
| **1** | Is it a rule at all? | It has one pass condition two reviewers would judge the same way, and it is a principle, not an incident. | If no: record it as a guideline in [[foundations\|Foundations]], or extract the principle and start again. |
| **2** | Is it about the rule set, not about apps? | Its subject is rules, tiers, or the tree. | Handle it as a [[meta\|META]] rule and continue from step 3 inside [[meta\|META]]. |
| **3** | Is it already covered? | An existing rule would fail in every case this proposal would fail. Run `python3 tools/similar.py "<statement>"` for the shortlist. | **No change.** At most, add the case to the existing rule's check instructions. |
| **4** | Would changing an existing rule cover it? | Same subject, same evidence, same checker. The existing rule's statement, threshold, tier, or severity can be adjusted so one rule covers both. | **Amend** the existing rule. Set `revised`. |
| **5** | Is it only for one kind of app? | It applies to a workload type, not a concern. | Put it in a **pack** (new or existing), then continue to step 6 for its place in the tree. |
| **6** | Does an existing sub-dimension's definition cover it? | Read the definition in dimensions.yaml; the proposal fits without stretching it. | **New rule** in that sub-dimension. |
| **7** | Does an existing pillar's definition cover it? | The pillar fits, no sub-dimension does, and at least two rules share the new concern. | **New sub-dimension** in that pillar. |
| **8** | Is it a new pillar? | All five hold: no pillar's definition covers it without being rewritten; it has about ten rules across at least three sub-dimensions; a matrix row can be written for all four tiers; a different expert would answer for it; reports would mislead without it. | **New pillar**, with the reason recorded in the changelog. |
| **9** | None of the above | It cuts across pillars with no home of its own. | It is a **tag** on rules that already exist, or it is not ready. |

Two tie-breakers:

- **Amend before adding.** If steps 4 and 6 both seem to fit, amend.
- **Sub-dimension before pillar.** If steps 7 and 8 both seem to fit, add the sub-dimension. A pillar that failed the five-part test today can be proposed again when it has grown.

## 3. Placing a new or amended rule

Once the ladder says a rule is added or changed, set the rest of the record in this order:

1. **Tier**: the membership test in [[maturity-matrix|Maturity Matrix]] §2. Check the rule is evidence for the description in its matrix cell.
2. **Severity**: [[rule-schema|Rule Schema]] §4.
3. **Check**: prefer a tool, then an agent on the repository, then an agent with platform access, then an attestation.
4. **Cadence**: from the check, cheapest most often.
5. **Pack and `applies_when`**.
6. **Status**: `proposed`. It becomes active only through the review loop in [[rule-schema|Rule Schema]] §12.

## 4. Recording the decision

Every proposal gets one entry in `intake.yaml`, whatever the outcome, so the same idea is not argued twice.

```yaml
- id: I-0007
  date: 2026-11-22
  source: outside source          # one of the sources in §1
  proposal: Bug-fix PRs must show the bug reproduced before the fix.
  nearest: [RELEASE_PULL_REQUESTS_006, TESTING_CORE_004]
  outcome: new_rule               # not_a_rule | covered | amended | new_rule | new_sub_dimension | new_pillar | new_pack | tag | deferred
  result: [RELEASE_PULL_REQUESTS_010]
  reason: >
    Not covered: _006 asks for a description and TESTING_CORE_004 for a regression test,
    neither for the reproduction. Fits the existing sub-dimension, so no new one.
  decided_by: rule-steward
  approved_by: release-owners
```

## 5. Keeping the set healthy

Adding is only half of maintenance. Each quarter the steward reads the finding statistics for every active rule and acts on four signals:

| Signal | What it suggests | Action |
|---|---|---|
| **Never fails**, across every app, for two quarters | Everyone does it already, or the check is too weak to fail. | Strengthen the check, automate it and stop spending agent time, or retire it. |
| **Often waived** (more than a quarter of the apps it applies to) | The tier is too low, or the rule does not fit real work. | Raise the tier, narrow its applicability, or retire it. |
| **Mostly `unknown`** | The evidence cannot be reached. | Fix access, change the check, or demote it to a guideline. |
| **Often disputed** | The statement or check instructions are unclear. | Amend. |

Two limits keep growth deliberate:

- **A cap per release.** A release activates at most 25 rules. More than that and nobody reviews them properly.
- **Something leaves when something large arrives.** A release that adds a sub-dimension or pillar also states what was merged, amended, or retired in the same review, even if the answer is "nothing, because...".

## 6. Rhythm and who decides

| When | What happens |
|---|---|
| **On each signal** | The steward runs the ladder, drafts the change as `proposed`, and writes the intake entry. |
| **Monthly** | Open comments are resolved; ready proposals are activated in a minor release. |
| **Quarterly** | The health review in §5, the validator's failures, and waiver and attestation expiry. |

| Outcome | Who approves |
|---|---|
| No change, or a wording amendment | The steward |
| A new rule, or an amendment that changes tier, severity, or meaning | The owner of the pillar |
| A new sub-dimension or pack | The owner of the pillar and the owner of the rule set |
| A new pillar, or any change to the constitution | The owner of the rule set |
