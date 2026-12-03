# Constitution

The rules about rules. This document governs the rule set itself: what a rule is, how rules are written, how they are placed, how they change, and how they are checked.

An app is never assessed against the constitution. The rule set is. Each article below is backed by [[meta|META]] rules in `standard/rules/meta.yaml`, and `python3 tools/validate.py` checks the ones a tool can check on every change.

## Where it sits

| Layer | What it is | Who is held to it |
|---|---|---|
| **Constitution** (this document, [[meta\|META]] rules) | What a rule is and how the rule set changes | The rule set |
| **Maturity matrix** ([[maturity-matrix\|Maturity Matrix]]) | What an app looks like at each tier | Rule authors |
| **Pillars and rules** ([dimensions.yaml](../../standard/rules/dimensions.yaml), `standard/rules/`) | What is checked | Apps |
| **Findings** ([[rule-schema\|Rule Schema]]) | What was found | The enforcement agents |

The discipline documents ([[objective-quality|Objective Quality]] and the others) and [[foundations|Foundations]] are the sources the rules are drawn from.

## Article 1. What a rule is

1. A rule states one pass condition that two reviewers would judge the same way. [[meta-rule-form-001]]
2. A rule is a principle, not an incident. It names no specific event, person, or date, and makes sense to someone who was not there. [[meta-rule-form-002]]
3. A rule is a complete record using the closed vocabularies in [[rule-schema|Rule Schema]]. [[meta-rule-form-003]]
4. An active rule cites the discipline document that states it. [[meta-rule-form-004]]
5. What cannot be checked by a tool, an agent, or an expiring attestation is a guideline. Guidelines live in [[foundations|Foundations]]. [[meta-rule-form-005]]
6. Every text field follows its standard in [[rule-schema|Rule Schema]]: the title names the subject, the statement describes the passing state, the rationale names the failure prevented, and the remediation is an instruction. [[meta-rule-form-006]] [[meta-rule-form-007]] [[meta-rule-form-009]] [[meta-rule-form-010]]
7. The check tests what the statement says: same scope, same threshold. [[meta-rule-form-008]]

## Article 2. The tree

1. Every rule sits in exactly one sub-dimension of exactly one pillar. Themes that cut across pillars are tags. [[meta-tree-001]]
2. The tree is two levels deep. A sub-dimension holds 2 to 15 rules. [[meta-tree-002]]
3. A pillar is added only when its rules cannot be a sub-dimension of an existing pillar, and the reason is recorded. [[meta-tree-003]]

## Article 3. The tiers

1. A rule sits in the lowest tier at which it is worth its cost. Tier is not importance and not ease of checking. [[meta-tiers-001]]
2. A critical rule does not wait past T1. [[meta-tiers-002]]
3. Every pillar says something by T1, and no tier brings more than 70% of a pillar at once. [[meta-tiers-003]] [[meta-tiers-004]]
4. Every pillar has a row in the maturity matrix; a rule is evidence for its cell. [[meta-tiers-005]]
5. Rules that rest only on human attestation stay under 5% of the set. [[meta-tiers-006]]

## Article 4. Change

1. IDs are unique and never reused. Before 1.0.0 a moved rule may be renamed, and records its former ID; from 1.0.0 on, IDs do not change. [[meta-change-001]] [[meta-change-005]]
2. A rule enters as proposed, is reviewed through comments, and becomes active only in a release with its comments resolved. [[meta-change-002]]
3. Every release is recorded: VERSION matches the changelog, and the changelog names the rules that changed. [[meta-change-003]]
4. A retired rule remains as a tombstone with its reason. [[meta-change-004]]
5. The index and the browser are generated from the records. [[meta-change-006]]

## Article 5. Checking

1. Every rule names the event that checks it. [[meta-checking-001]]
2. The cheapest checks run most often: what a tool can check from the repository runs at commit or PR. [[meta-checking-002]]
3. What a tool can check is not left to judgment. [[meta-checking-003]]
4. A finding never guesses. When the evidence cannot be seen, the status is unknown. ([[rule-schema|Rule Schema]] §7)

## Article 6. Intake and upkeep

1. Every proposed change is compared with the existing rules before anything is added. [[meta-intake-001]]
2. The smallest change wins: no change before an amendment, an amendment before a new rule, a new rule before a new sub-dimension, a sub-dimension before a pillar. [[meta-intake-002]]
3. Every proposal is recorded with its outcome and reason, including the ones that change nothing. [[meta-intake-003]]
4. Rules earn their place: each quarter, rules that never fail, are often waived, or are mostly unknown are amended, automated, or retired. [[meta-intake-004]]

5. Every active rule is re-read on a schedule: it has a recorded review of its current text that is at most 90 days old. [[meta-intake-005]]

The full procedure is in [[intake|Intake]].

## Amending the constitution

The constitution changes the same way a rule does: a proposed [[meta|META]] rule, comments, resolution, and a release. Changing an article is a major version.
