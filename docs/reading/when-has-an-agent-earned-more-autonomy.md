---
tags:
- reading
order: 18
---
# When has an agent earned more autonomy?

A scheduled reviewer posts the same finding every morning. It has completed every run, yet nobody's decision has changed. Counting successful runs misses both the cost and the interruption.

Start with one owner and one job. Make the trigger and conditions for speaking explicit. A silent run and a stuck run can look alike from the outside, so the operator also needs a trace.

> “A routine that finds nothing to report produces no message.” [[ai-routines-003]]

> “Every agent run records what triggered it, what it inspected, what it decided, and what it changed.” [[ai-traces-001]]

Before granting write access, examine what happened to earlier changes. Reverts, defects, and reviewer effort can reveal costs that a higher output count conceals. The permitted action still depends on the application's risk.

> “A new agent runs read-only first, then draft-only, and gains the ability to act only after a recorded review of its results.” [[ai-autonomy-004]]

> “Revert rate and post-merge defect rate are compared: agent-assisted vs. not.” [[ai-measurement-002]]

**The question.** What result would justify expanding this agent’s permissions, and what observation would make you narrow them again?

## Read the complete rules for this decision

- [[ai-roles|Agent roles]]
- [[ai-autonomy|Autonomy and human gates]]
- [[ai-routines|Routines]]
- [[ai-traces|Traces and cost]]
- [[ai-measurement|Measurement]]
