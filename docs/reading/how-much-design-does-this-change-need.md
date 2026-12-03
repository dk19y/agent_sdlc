---
tags:
- reading
order: 5
---
# How much design does this change need?

Consider an irreversible schema migration and a reversible label change. Both have a reason. The cost of discovering a mistaken assumption is very different once the old data has been removed.

The product requirement records who needs the change and how success will be measured. The design review is where alternatives, recovery, and unresolved questions become visible while the choice can still change.

> “Any hard-to-reverse change has a design doc regardless of size.” [[design-required-artifacts-007]]

> “At least two alternatives are considered, including "do nothing", with reasons for rejection.” [[design-rfc-003]]

After the decision, a maintainer discovering a surprising storage choice should be able to follow the implementation back to its reason. A later reversal can point to the original decision and explain what changed.

> “Superseded ADRs link to their replacement and vice versa.” [[design-adr-004]]

> “From any commit on main, the PR, the issue, and any design doc, ADR, or PRD behind it can be reached by following links.” [[docs-traceability-005]]

**The question.** What is the smallest durable record that would let a future maintainer explain this decision and safely reverse it?

## Read the complete rules for this decision

- [[design-required-artifacts|Required artifacts]]
- [[design-prd|Product requirements]]
- [[design-rfc|Design docs and RFCs]]
- [[design-adr|Architecture decision records]]
- [[docs-traceability|Traceability]]
