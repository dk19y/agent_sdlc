---
tags:
- reading
order: 8
---
# Which failures deserve stronger evidence?

Imagine a crash after a journal entry is written and before the caller receives success. The caller retries. A normal completion test says little about the resulting state.

A recovery test can interrupt the operation at that boundary and inspect the restarted system. A consistency check then has something precise to assert, such as one committed debit for one accepted transfer.

> “Crash-recovery tests verify state is recoverable after unexpected termination.” [[testing-reliability-002]]

> “Consistency tests verify the stated transactional or linearizability guarantees.” [[testing-reliability-004]]

A proof has assumptions about the system it models. A generator or foreign-function boundary can introduce behavior outside them. The release decision therefore needs to identify both the invariant and which executable artifact the evidence covers.

> “A proof of source is never taken as proof of generated code; the translation boundary is verified or independently tested.” [[testing-formal-verification-007]]

> “No release unless formal proof checks pass, where applicable.” [[testing-release-criteria-002]]

**The question.** For the highest-cost failure here, what invariant must survive, and which pieces of the shipped system does our evidence actually cover?

## Read the complete rules for this decision

- [[testing-reliability|Reliability and systems testing]]
- [[testing-formal-verification|Formal verification]]
- [[testing-release-criteria|Release criteria]]
