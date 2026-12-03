---
tags:
- reading
order: 2
---
# What belongs on every commit?

A developer corrects one label and waits for a sanitizer suite. A second developer changes a parser and skips the same suite. A stage policy has to explain what each developer gets for that wait.

A clean checkout gives the local result meaning. The hook then has a time budget, while CI can repeat a check when a developer bypasses the hook. Running a check in both places buys fast feedback locally and enforcement at merge.

> “pre-commit completes in under 10 seconds.” [[environment-hooks-006]]

> “CI re-runs every hook check, so `--no-verify` cannot bypass them.” [[environment-hooks-007]]

The testing policy names suites on every PR. The release policy asks whether all gates are green. Read them together for a copy change and a parser change. A decision to vary the required evidence by change type would need wording that tells CI how to tell the two apart.

> “Every PR runs unit, integration, property-based, differential, and sanitizer tests.” [[testing-stages-002]]

> “Release qualification requires zero unjustified exceptions and all gates green.” [[quality-gates-004]]

**The question.** What must finish before a commit, before merge, and before a release? Where would you move the first check that exceeds its budget?

## Read the complete rules for this decision

- [[environment-setup|Setup]]
- [[environment-dev-loop|Dev loop]]
- [[environment-hooks|Git hooks]]
- [[quality-gates|Quality gates]]
- [[testing-stages|Execution stages]]
