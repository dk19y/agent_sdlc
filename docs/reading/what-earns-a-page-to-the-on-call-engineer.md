---
tags:
- reading
order: 14
---
# What earns a page to the on-call engineer?

At 2 a.m. CPU briefly spikes. At noon a small fraction of checkouts start failing for hours. The second incident can hurt more customers while looking less dramatic on a resource graph.

A user-journey objective gives an alert a denominator and a window. A runbook gives the person who receives it a first action. Ask whether the dashboard exposes enough context to decide if that action is warranted.

> “Each critical user journey has availability and latency SLIs with targets.” [[operations-slo-001]]

> “Every alert has a clear action; alerts with no action are deleted.” [[operations-alerts-002]]

After recovery, compare the first customer impact with the first signal an engineer could act on. That gap points to a concrete postmortem action and can reveal recurring work worth automating.

> “The postmortem records how the incident was detected and how it should have been; missing signals become tasks.” [[operations-incidents-003]]

> “Toil (manual, repetitive, automatable work) is measured and capped.” [[operations-toil-001]]

**The question.** Which user outcome warrants waking someone, and what can the person do immediately after opening the page?

## Read the complete rules for this decision

- [[operations-slo|Service level objectives]]
- [[operations-dashboards|Dashboards]]
- [[operations-alerts|Alerts]]
- [[operations-runbooks|Runbooks]]
- [[operations-incidents|Incidents and postmortems]]
- [[operations-toil|Toil]]
