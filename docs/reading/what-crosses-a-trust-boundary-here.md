---
tags:
- reading
order: 15
---
# What crosses a trust boundary here?

A feedback form accepts free text, sends it to a service, and emits an analytics event. The same input has several destinations, each with a different reader and retention policy.

Draw the path from entry through storage and telemetry. Mark who authorizes the action and which information the system needs at each stop. A field that belongs in the application record may be inappropriate in a searchable log.

> “The threat model lists assets and trust boundaries with a data-flow diagram.” [[security-threat-model-002]]

> “No passwords, tokens, keys, card numbers, or unredacted PII in logs; redaction is enforced in the logging library.” [[security-data-protection-001]]

Consider what happens when the same allowed action is repeated. The claim to review is about who can change durable state and which limits the service enforces, including for requests that bypass the UI.

> “Scores, balances, permissions, prices, and eligibility are computed and enforced on the server and never trusted from the client.” [[security-abuse-001]]

> “Every action a user can repeat at no cost has a rate limit, a cap, or a recorded review showing it cannot be exploited.” [[security-abuse-003]]

**The question.** At which boundary is each permission enforced, and which data should never reach the next destination?

## Read the complete rules for this decision

- [[security-secrets|Secrets]]
- [[security-threat-model|Threat model]]
- [[security-data-protection|Data protection and privacy]]
- [[security-web|Web security]]
- [[security-abuse|Abuse resistance]]
