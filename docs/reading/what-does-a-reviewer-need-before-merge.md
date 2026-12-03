---
tags:
- reading
order: 9
---
# What does a reviewer need before merge?

Two changes pass on separate branches and break main when combined. A reviewer reading either diff needs the intent, evidence for its behavior, and a credible account of the version it will meet at merge.

Separating a structural move from a behavior change lets the reviewer inspect each claim. A small diff helps, but a reviewer still needs to know how a change was exercised and which paths were omitted.

> “Structural changes and behavioral changes go in separate commits and PRs.” [[release-commits-009]]

> “The PR description states what was deliberately not changed and anything the author is unsure about.” [[release-pull-requests-012]]

A branch can pass against an older main. Review approval answers who examined the change. Integration checks answer what happens when that change joins other accepted work.

> “All PR-stage CI checks pass before merge.” [[release-pull-requests-004]]

> “Merges to main go through a merge queue, or equivalent, that tests each change against the current tip before it lands.” [[collaboration-integration-001]]

**The question.** What evidence belongs on this PR, and which evidence must be refreshed when the branch beneath it changes?

## Read the complete rules for this decision

- [[release-commits|Commits]]
- [[release-branching|Branching]]
- [[release-pull-requests|Pull requests and merging]]
- [[collaboration-integration|Integration flow]]
