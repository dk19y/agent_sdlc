---
tags:
- reading
order: 3
---
# What would make a failing test convincing?

Suppose a saved comment appears on the next rule after you undo a blessing. A green suite is possible even with that bug. A useful review starts by naming the visible outcome and the observation that would catch it.

A small end-to-end case could seed two rules, comment on the first, bless it, undo, then reopen both. It can assert which rule owns the comment and retain both IDs on failure. That gives concrete meaning to a critical flow being runnable by name.

> “Each critical user flow can be exercised end to end by one named command that exits non-zero on failure.” [[environment-verifiability-002]]

> “Every failure reports enough information to reproduce it.” [[testing-test-quality-002]]

Line coverage can show that the undo handler ran. A wrong-owner assertion tests whether it worked. Independent fixtures make that assertion repeatable, and a disposable destination makes the data-writing example safe to run twice.

> “Coverage is measured and used to find gaps, not as the sole quality measure.” [[testing-test-quality-006]]

> “Seeding, fuzzing, and any other verification that writes data can only target a disposable environment, never production.” [[environment-verifiability-007]]

**The question.** For one critical flow, what incorrect behavior must turn the check red, and what will the failure leave behind for the next person?

## Read the complete rules for this decision

- [[testing-core|Core test types]]
- [[testing-isolation|Isolation and infrastructure]]
- [[testing-test-quality|Test quality]]
- [[environment-verifiability|Verifiability]]
