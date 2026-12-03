---
tags:
- reading
order: 10
---
# Can two people change this repo at the same time?

Two contributors each have a clean worktree. Both start a local server, point it at the same database, and generate a migration with the same name. Separate checkouts solved only one part of concurrency.

Follow an issue from claim to running process. Check who owns the edit and whether ports, data directories, and tests are isolated. Some conflicts are cheaper to prevent through naming or allocation than to resolve at merge time.

> “Local services started from a worktree use ports, database names, cache prefixes, and build directories derived from that worktree.” [[collaboration-workspaces-004]]

> “Database migrations use collision-free identifiers, and CI rejects duplicate or out-of-order migrations.” [[collaboration-conflict-hotspots-003]]

Now imagine that one author goes offline halfway through. A named human, the open PR, and a written handoff let another person discover what is safe to reuse and what is still speculative.

> “Agent commits and PRs name the human who started the task.” [[collaboration-identity-002]]

> “A handoff between actors is written in the issue or PR: current state, what is done, what is next, and known problems.” [[collaboration-handoffs-001]]

**The question.** At a handoff, how would the next contributor distinguish reserved work, verified work, and abandoned work?

## Read the complete rules for this decision

- [[collaboration-work-claims|Work claims]]
- [[collaboration-workspaces|Workspaces and worktrees]]
- [[collaboration-conflict-hotspots|Conflict hot-spots]]
- [[collaboration-identity|Identity]]
- [[collaboration-handoffs|Handoffs and shared conventions]]
