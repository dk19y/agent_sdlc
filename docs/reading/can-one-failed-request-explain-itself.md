---
tags:
- reading
order: 13
---
# Can one failed request explain itself?

A customer sees a timeout. The handler records an error, the retry wrapper records another, and the worker finishes later. An on-call engineer needs to know whether this was one failed order or three unrelated events.

Start at the public boundary. A stable code gives the caller something reliable to handle. A cause chain gives the engineer the internal reason. Logging where the error is handled keeps retries and propagation from multiplying the apparent failures.

> “Every error returned across a boundary has a stable, documented code.” [[operations-error-handling-001]]

> “An error is logged once, where it is handled.” [[operations-logs-005]]

A trace can connect that individual request to its worker. Metrics answer how often the failure happens across requests. A request ID is useful in the first investigation and can create an unbounded number of time series in the second.

> “Background jobs link to the originating trace via span links.” [[operations-traces-007]]

> “Labels never contain user IDs, request IDs, emails, raw URLs, or other unbounded values.” [[operations-metrics-010]]

**The question.** Which code will the caller receive, where will the cause be recorded, and how will on-call distinguish one bad request from a growing outage?

## Read the complete rules for this decision

- [[operations-error-handling|Error handling]]
- [[operations-logs|Logs]]
- [[operations-traces|Traces]]
- [[operations-metrics|Metrics]]
- [[operations-signals|Signals]]
