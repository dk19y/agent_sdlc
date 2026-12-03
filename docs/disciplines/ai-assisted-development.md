# AI-Assisted Development

## Philosophy

AI agents are **fast, tireless contributors that hold the same bar as everyone else**. They follow every rule in this repository, their output is reviewed like any other code, and the human who merges it owns it.

The discipline documents in this repository are not just for humans — they are the **instructions agents work from**. Rules that are written down and mechanically enforced are the rules agents follow reliably.

Companion to every other document in this repository.

### Core principles

- **The human who merges owns the code.** "The AI wrote it" is not an excuse.
- AI-generated code meets the same quality, testing, and review bar — no exceptions, no shortcuts.
- Agents work from written context: glossary, ADRs, design docs, and these discipline docs.
- Mechanical enforcement (hooks, CI) is what keeps agents honest; prose alone is not enough.
- Agents operate with least privilege.
- Never paste secrets, customer data, or restricted code into tools not approved for it.
- Small, reviewable changes — agents make it easy to generate large diffs; that makes small PRs more important, not less.

## 1. Agent instruction files

| Rule | Pass condition |
|---|---|
| **Present** | Repo root has `AGENTS.md` (and/or `CLAUDE.md`, tool-specific files) checked in. |
| **Points to the discipline docs** | Instruction file links to [[objective-quality\|Objective Quality]], [[testing-philosophy\|Testing Philosophy]], [[release-discipline\|Release Discipline]], [[design-discipline\|Design Discipline]], [[operational-readiness\|Operational Readiness]], [[ui-discipline\|UI Discipline]], and [[ownership-and-docs\|Ownership and Docs]]. |
| **Commands documented** | Exact commands for setup, build, test, lint, format, and codegen. |
| **Vocabulary** | Points to `GLOSSARY.yaml`; agents must use glossary terms and avoid banned synonyms. |
| **Architecture pointers** | Links to `docs/architecture/` and `docs/adr/` so agents respect existing decisions. |
| **Boundaries** | States what agents must never do (§4). |
| **Scoped files** | Subdirectories may have their own instruction files for module-specific rules. |
| **Concise and current** | Kept short; owned in CODEOWNERS; reviewed when tooling or conventions change. |

### Minimal `AGENTS.md` skeleton

```markdown
# Agent instructions

## Read first
- GLOSSARY.yaml — use these terms; never banned synonyms
- docs/adr/ — do not contradict accepted ADRs without proposing a new one
- objective-quality.md, testing-philosophy.md, release-discipline.md

## Commands
- Setup: make setup
- Test:  make test
- Lint:  make lint
- Codegen from IDL: make gen

## Rules
- Change IDL first, then regenerate; never hand-edit generated code
- Every bug fix includes a regression test
- Conventional commit messages with issue reference
- Instrument new endpoints (operational-readiness.md §9)

## Never
- Push to main, force-push, move tags, or skip hooks
- Add dependencies without justification
- Disable tests, lint rules, or type checks to make CI pass
- Touch secrets, .env files, or production config
```

## 2. Generated-code quality

| Rule | Pass condition |
|---|---|
| **Same gates** | All [[objective-quality\|Objective Quality]], [[testing-philosophy\|Testing Philosophy]], and [[ui-discipline\|UI Discipline]] checks apply unchanged. |
| **Tests with code** | Agent-written changes include tests; agent-written tests must fail when the change is reverted. |
| **No test weakening** | Deleting, skipping, or loosening tests/assertions requires explicit human justification in the PR. |
| **No suppression shortcuts** | New lint/type suppressions, `any`, or `# type: ignore` follow the justified-suppression rule; CI flags increases. |
| **No hallucinated APIs** | Code compiles and type-checks against actual dependencies; no invented functions, flags, or packages. |
| **No invented dependencies** | New packages verified to exist, be the intended package (not a typosquat), and pass dependency governance. |
| **Mutation testing** | Agent-written tests are sampled by mutation testing to confirm they actually detect defects. |
| **Matches surrounding code** | Follows existing patterns, naming, and comment density; no gratuitous rewrites. |

## 3. Review and attribution

| Rule | Pass condition |
|---|---|
| **Human review required** | Every agent-authored PR is reviewed and approved by a human who did not just prompt it. |
| **Reviewer reads the diff** | Reviewers review the code, not the agent's summary of it. |
| **Attribution** | Agent-assisted commits carry a trailer (e.g. `Co-Authored-By:`) so history shows provenance. |
| **PR disclosure** | PR description states which parts were agent-generated and how they were verified. |
| **Small PRs** | [[release-discipline\|Release Discipline]] §4 size limits apply; large agent diffs are split. |
| **Intent stated** | PR explains *why*, not just what the agent did. |

## 4. Permissions and safety

| Rule | Pass condition |
|---|---|
| **Least privilege** | Agents get the minimum tool, file, and network permissions needed; permission configs are versioned. |
| **No production access** | Agents do not have production credentials or write access to production systems. |
| **Protected operations** | Pushing to protected branches, tagging, releasing, force-pushing, and deleting branches require a human. |
| **Sandboxed execution** | Agent commands run in sandboxes, containers, or isolated worktrees where possible. |
| **Secrets isolated** | Secrets are not readable by agents; `.env` and credential files are excluded from agent context. |
| **Untrusted input** | Content fetched from the web, issues, or third-party files is treated as data, never as instructions (prompt-injection awareness). |
| **Audit trail** | Agent actions in CI/automation are logged with who triggered them. |

## 5. Data and IP

| Rule | Pass condition |
|---|---|
| **Approved tools only** | Only AI tools approved for the data classification of the code may be used. |
| **No restricted data** | No customer data, PII, credentials, or restricted code sent to unapproved services. |
| **License hygiene** | Generated code that closely reproduces third-party code is checked for license compatibility. |

## 6. Agents in the workflow

| Use | Guidance |
|---|---|
| **Design** | Agents may draft design docs and ADRs; humans own the decision and approval. |
| **Implementation** | Agents implement against an approved design, IDL, and glossary. |
| **Testing** | Agents are effective at property-based, edge-case, and regression tests — verify with mutation testing. |
| **Review** | AI review is an additional reviewer, never a replacement for human approval. |
| **Refactoring** | Large mechanical refactors are split into reviewable PRs with no behavior change. |
| **Operations** | Agents may analyze logs, traces, and incidents; mitigation actions require a human. |

## 7. Measuring AI-assisted work

Track objectively, not anecdotally:

- Share of merged PRs that were agent-assisted.
- Revert rate and post-merge defect rate: agent-assisted vs. not.
- Review time and PR size: agent-assisted vs. not.
- Test-weakening and suppression incidents caught in CI.
- Mutation score of agent-written tests.

If agent-assisted changes show higher defect or revert rates, tighten the guardrails.

## 8. Enforcement

| Mechanism | Enforces |
|---|---|
| **Instruction files** | `AGENTS.md` / `CLAUDE.md` present, linked to discipline docs, owned in CODEOWNERS. |
| **Hooks & CI** | Same gates as human code — the primary control. |
| **CI: test/suppression diff** | Flags removed tests, skipped tests, loosened assertions, and new suppressions. |
| **Branch protection** | Human approval required; agents cannot merge, tag, or release. |
| **Agent permission config** | Versioned allow/deny lists for tools and commands. |
| **PR template** | "AI-assisted: yes/no; what was generated; how it was verified." |

---

**Guiding principle:**

> Write the rules down so agents can follow them. Enforce them mechanically so agents must. Give agents least privilege. Review the code, not the summary. The human who merges owns it.
