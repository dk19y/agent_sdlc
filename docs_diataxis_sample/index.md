# Engineering practices, at Dhana

A rule set, a verdict, and the discipline behind both. Built for teams who want a clear answer to *"is this code ready?"* — and the writing that explains why we check the things we check.

---

## Four ways to read this

|  | **Practical** | **Theoretical** |
|---|---|---|
| **Learning** | [Tutorials](./tutorials/) — hands-on, teach the skill | [Explanation](./explanation/) — why the system is the way it is |
| **Working** | [How-to guides](./how-to/) — recipes for things you already understand | [Reference](./reference/) — the records, vocabularies, and schemas |

**If you have never run a check**, start with [Tutorials](./tutorials/).
**If you are adding or changing a rule**, go to [How-to guides](./how-to/).
**If you want the exact shape of a record, a vocabulary, or a verdict calculation**, go to [Reference](./reference/).
**If something feels arbitrary and you want to know why**, read [Explanation](./explanation/).

---

## What the system is

- **Rules** state one pass condition each, with a rationale and a check.
- **Tiers** (0 Prototype, 1 Team, 2 Production, 3 Critical) say *when* a rule starts to apply.
- **Severity** (low, medium, high, critical) says *how much* a violation matters once it does.
- **Findings** are what an agent reports after checking: `pass`, `fail`, `not_applicable`, `exempt`, `unknown`, `error`.
- **Verdict**: an app meets tier N when every enforced finding at or below N passes, at `critical` and `high` severity.

The schema, the validator, the comment server, the review log, the browser — all of it lives in [the repository](https://example.invalid/sde-best-practices). This site is the *reading side*.

---

## Status

- **Version** 0.2 (pre-1.0; the rule set is still a draft)
- **Last release notes**: [CHANGELOG](../CHANGELOG.md)
- **Last review sweep**: see [rule-reviews.yaml](../rule-reviews.yaml)
