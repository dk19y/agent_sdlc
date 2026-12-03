---
tags:
- reading
order: 19
---
# Can the next maintainer find their way?

Give a new contributor a failing service and its repository. Time how long it takes to find the owner, run the checks, and identify the component that controls the failure.

The catalog identifies the service. Ownership rules connect paths to reviewers. An architecture diagram helps the contributor choose where to look when a request crosses component boundaries.

> “Every path matches a CODEOWNERS rule; CI fails on unowned paths.” [[ownership-code-owners-001]]

> “Every system has C4 context and container diagrams.” [[docs-architecture-001]]

Now change a build command. The onboarding guide and agent instructions are two entry points into the same engineering workflow. Decide where the command lives and who notices when those entry points drift apart.

> “It documents the exact commands for setup, build, test, lint, format, and codegen.” [[environment-agent-instructions-003]]

> “Docs carry an owner; docs untouched for 12 months are reviewed or deleted.” [[docs-standards-009]]

**The question.** Which document or command would the new maintainer reach first, and who is responsible for keeping that entry point accurate?

## Read the complete rules for this decision

- [[docs-standards|Docs as code]]
- [[docs-architecture|Architecture diagrams]]
- [[ownership-code-owners|Code ownership]]
- [[ownership-catalog|Service catalog]]
- [[environment-onboarding|Onboarding]]
- [[environment-agent-instructions|Agent instruction files]]
