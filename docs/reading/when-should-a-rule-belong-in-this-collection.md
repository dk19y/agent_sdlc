---
tags:
- reading
order: 20
---
# When should a rule belong in this collection?

A proposed rule says every team should write good tests. Two reviewers can agree with the sentiment and reach opposite verdicts on the same repository. Consider what evidence would settle the disagreement.

Try the statement on one passing example and one failing example. Then run its prescribed check on both. This exposes cases where a precise-looking check only tests a proxy for what the sentence promises.

> “Every rule states one pass condition that two reviewers would judge the same way.” [[meta-rule-form-001]]

> “Every rule's check instructions test the same scope and the same threshold as its statement, and say where to look and what counts as a pass.” [[meta-rule-form-008]]

Before adding another rule, compare its failure case with existing rules. Sometimes a narrower condition or a better example repairs the existing one. If a new rule earns its place, its tier determines which teams will carry the cost.

> “A proposal is settled at the first step of the intake ladder that fits: no change before an amendment, an amendment before a new rule, a new rule before a new sub-dimension, a sub-dimension before a pillar.” [[meta-intake-002]]

> “Every rule sits in the lowest tier at which it is worth its cost, as defined by the membership test in MATURITY_MATRIX.md.” [[meta-tiers-001]]

**The question.** Would you keep, narrow, combine, or retire this rule after two independent reviewers try to apply it?

## Read the complete rules for this decision

- [[meta-rule-form|Form of a rule]]
- [[meta-tree|Shape of the tree]]
- [[meta-tiers|Shape of the tiers]]
- [[meta-change|Change control]]
- [[meta-checking|Shape of checking]]
- [[meta-intake|Intake and upkeep]]
