---
tags:
- reading
order: 17
---
# Who takes responsibility for an AI-assisted change?

An agent proposes a new package and a passing test. A reviewer needs to know whether the package is the intended one and whether the test would have failed before the change.

A package name that resolves is only a first check. Compare its publisher and upstream project with the intended dependency. Then inspect the diff and its tests directly, including any change that makes a failing assertion easier to pass.

> “New packages are verified to exist, be the intended package (not a typosquat), and pass dependency governance.” [[ai-generated-code-006]]

> “Reviewers review the diff, not the agent's summary of it.” [[ai-review-002]]

Responsibility also begins before the diff exists. The available tools and data determine what an agent can read or change. The review needs a named human for approval and a clear boundary for operational actions.

> “Agents get minimum tool, file, and network permissions; permission configs are versioned.” [[ai-permissions-001]]

> “Agents may analyze logs, traces, and incidents; mitigation actions require a human.” [[ai-workflow-005]]

**The question.** What can this agent do on its own, and what evidence must the human have before accepting the change?

## Read the complete rules for this decision

- [[ai-generated-code|Generated-code quality]]
- [[ai-review|Review and attribution]]
- [[ai-permissions|Permissions and safety]]
- [[ai-data|Data and IP]]
- [[ai-workflow|Agents in the workflow]]
