---
tags:
- reading
order: 4
---
# When does a code-quality threshold earn its place?

A function grows from 79 to 81 lines when someone adds an error case. Splitting it satisfies one threshold. Whether the next reader can follow the error case is a second question.

The size rules measure several different properties. A line count measures length. Cognitive complexity assigns cost to control flow such as nested decisions. For a numerical gate, try the same function with the named analyzer and ask whether two reviewers would get the same result.

> “Function length is at most 80 lines.” [[quality-size-002]]

> “Cognitive complexity is at most 15 per function.” [[quality-size-004]]

A suppression creates work that outlives the PR. An owner can explain why it exists. A debt issue can track when to revisit it. Your question about an ETA matters here because a falling count across the whole repo says little about one exception that has sat for a year.

> “Every exception has a written reason and an owner.” [[quality-exceptions-002]]

> “The allowlist is reviewed periodically and shrinks over time.” [[quality-exceptions-003]]

**The question.** Which threshold should block this change, and what would make an exception specific enough to revisit?

## Read the complete rules for this decision

- [[quality-size|Size and complexity]]
- [[quality-naming|Naming conventions]]
- [[quality-hygiene|Structure and hygiene]]
- [[quality-exceptions|Exceptions]]
- [[ownership-tech-debt|Tech debt]]
