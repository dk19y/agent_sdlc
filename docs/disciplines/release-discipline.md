# Release Discipline

## Philosophy

Every change should be **small, traceable, reviewable, and reversible**. The history of the repository is a product in its own right: it should explain *what* changed, *why*, and *how to undo it*.

Companion to [[testing-philosophy|Testing Philosophy]] and [[objective-quality|Objective Quality]]: those define what must pass; this defines how changes move from a developer's machine to production.

Inspired by **Linux, Git, Kubernetes, Chromium, PostgreSQL, Rust, and Google's trunk-based development**.

### Core principles

- **Main is always releasable.**
- Small, atomic changes beat large, batched ones.
- Every commit builds and passes tests on its own.
- Every change is traceable to an issue, a reviewer, and a release.
- Fix forward on main; backport to release branches — never the reverse.
- Releases are reproducible, signed, and immutable.
- Every release can be rolled back.
- Automate the rules; humans review intent, not formatting.

## 1. Commits

| Rule | Pass condition | Inspired by |
|---|---|---|
| **Atomic commits** | One logical change per commit; build and tests pass at every commit. | Linux, Git |
| **Conventional message format** | `type(scope): summary` — `feat`, `fix`, `refactor`, `perf`, `test`, `docs`, `build`, `ci`, `chore`. | Conventional Commits, Angular |
| **Subject line** | ≤ 72 characters, imperative mood ("Add", not "Added"), no trailing period. | Linux, Git |
| **Body explains why** | Non-trivial commits include a body describing motivation and trade-offs. | Linux, PostgreSQL |
| **Issue reference** | Every commit references an issue or ticket (`Refs: #123`, `Fixes: #123`). | Chromium, Kubernetes |
| **Breaking changes declared** | `BREAKING CHANGE:` footer or `!` after type. | Conventional Commits |
| **Signed commits** | Commits are GPG/SSH/Sigstore signed and verified. | Linux, Kubernetes |
| **No secrets** | No credentials, keys, or tokens in any commit. | Industry standard |
| **No generated or large binaries** | Generated artifacts and files above a size limit (e.g. 1 MB) are rejected unless allowlisted. | Chromium |

## 2. Git hooks

Hooks give fast local feedback. **CI is the source of truth** — hooks can be bypassed, CI cannot.

| Hook | Runs | Purpose |
|---|---|---|
| **pre-commit** | Format, lint, type check (changed files), secret scan, large-file check, glossary banned-synonym check | Catch cheap mistakes before they enter history. |
| **commit-msg** | Message format, subject length, issue reference | Enforce traceable, readable history. |
| **pre-push** | Unit tests, focused regression tests, IDL generated-code sync | Avoid pushing broken builds. |
| **post-checkout / post-merge** | Dependency and codegen refresh | Keep local environment consistent. |

Hook rules:

- Hooks are versioned in the repo and installed automatically (e.g. `pre-commit`, `lefthook`, `husky`).
- Pre-commit must complete in **< 10 seconds**; anything slower moves to pre-push or CI.
- `--no-verify` is allowed locally but CI re-runs every hook check.

## 3. Branching model

Default: **trunk-based development** with short-lived branches and release branches cut from main.

| Branch | Purpose | Rules |
|---|---|---|
| `main` | Integration trunk; always releasable. | Protected. No direct pushes. Linear history. |
| `feature/<issue>-<slug>` | Short-lived work branch. | Lives ≤ 2–3 days. Rebased on main, not merged from it. |
| `release/X.Y` | Stabilization and maintenance of a release line. | Protected. Only cherry-picked fixes from main. No new features. |
| `hotfix/<issue>-<slug>` | Urgent fix. | Lands on main first, then cherry-picked to affected release branches. |

**Rules:**

- Unfinished work ships dark behind **feature flags**, not on long-lived branches.
- Branch names include the issue ID.
- Stale branches (no activity > 30 days) are flagged and deleted.

## 4. Pull requests and merging

| Rule | Pass condition |
|---|---|
| **Small PRs** | ≤ 400 changed lines (excluding generated code and tests); larger PRs require justification. |
| **Required review** | ≥ 1 approval; ≥ 2 for security-sensitive, IDL, or release-branch changes. |
| **Code owners** | `CODEOWNERS` approval required for owned paths. |
| **CI green** | All PR-stage checks from [[testing-philosophy\|Testing Philosophy]] and [[objective-quality\|Objective Quality]] pass. |
| **Up to date** | Branch is rebased on current main before merge. |
| **Linear history** | Squash-merge or rebase-merge only; no merge commits on main. |
| **Description** | States what, why, how tested, and rollback plan. Links the issue. |
| **No self-merge without review** | Author cannot approve their own PR. |
| **Conversations resolved** | All review threads resolved before merge. |

## 5. Versioning

Use **Semantic Versioning** (`MAJOR.MINOR.PATCH`):

| Bump | When |
|---|---|
| **MAJOR** | Backward-incompatible API, IDL, data-format, or behavior change. |
| **MINOR** | Backward-compatible new functionality. |
| **PATCH** | Backward-compatible bug fixes only. |

- Pre-releases use suffixes: `1.4.0-rc.1`, `1.4.0-beta.2`.
- Version bumps are **derived from commit types** (`feat` → minor, `fix` → patch, `BREAKING CHANGE` → major), not chosen by hand.
- IDL breaking-change detection ([[objective-quality|Objective Quality]] §2) must agree with the version bump.

## 6. Tagging

| Rule | Pass condition |
|---|---|
| **Format** | `vMAJOR.MINOR.PATCH[-pre]`, e.g. `v2.3.1`, `v2.4.0-rc.1`. |
| **Annotated** | Tags are annotated, never lightweight. |
| **Signed** | Tags are cryptographically signed and verified in CI. |
| **Immutable** | Published tags are never moved or deleted. A bad release gets a new version. |
| **Tag from release branch** | Release tags point to commits on `release/X.Y` (or main for trunk releases) that passed release qualification. |
| **Automated** | Tags are created by the release pipeline, not by hand. |

## 7. Release process

### Cutting a release

1. Cut `release/X.Y` from a green main commit.
2. Tag `vX.Y.0-rc.1`; run **release qualification** ([[testing-philosophy|Testing Philosophy]] §7).
3. Fix issues **on main first**, cherry-pick to `release/X.Y` (`git cherry-pick -x` to record origin).
4. Tag further release candidates until qualification is clean.
5. Tag `vX.Y.0`; the pipeline builds, signs, and publishes artifacts.
6. Generate the changelog and release notes from commit history.

### Backports and hotfixes

- Every backport references the original main commit (`cherry picked from commit ...`).
- A fix that cannot land on main first (e.g. code no longer exists) is documented in the PR.
- Hotfix releases bump PATCH only.

### Support window

- Declare which release lines are supported (e.g. latest two MINOR versions).
- Unsupported branches are archived; no further tags.

## 8. Build artifacts and supply chain

| Rule | Pass condition | Inspired by |
|---|---|---|
| **Reproducible builds** | Building the same tag twice produces bit-identical artifacts. | Reproducible Builds, Debian |
| **Built by CI only** | Release artifacts are never built on developer machines. | SLSA |
| **Signed artifacts** | Binaries, packages, and container images are signed (e.g. Sigstore/cosign). | Sigstore, Kubernetes |
| **Provenance** | Build provenance attestation published (SLSA level ≥ 2). | SLSA |
| **SBOM** | Software bill of materials published with every release. | CISA, SPDX, CycloneDX |
| **Pinned dependencies** | Lockfiles committed; dependencies pinned to exact versions/hashes. | Go, Cargo, npm |
| **Vulnerability scan** | No unresolved critical/high CVEs in shipped dependencies. | Industry standard |
| **Artifacts retained** | Release artifacts, test results, and failure artifacts are retained. | [[testing-philosophy\|Testing Philosophy]] §7 |

## 9. Changelog and release notes

- `CHANGELOG.md` follows [Keep a Changelog](https://keepachangelog.com) format.
- Generated from conventional commits, then edited for human readability.
- Every release lists: Added, Changed, Deprecated, Removed, Fixed, Security.
- Breaking changes include **migration instructions**.
- Deprecations are announced at least one MINOR release before removal.

## 10. Deployment and rollback

| Rule | Pass condition |
|---|---|
| **Progressive rollout** | Canary → partial → full, with automated health checks gating each step. |
| **Feature flags** | Risky or incomplete features ship disabled; flags have owners and removal dates. |
| **Rollback tested** | Rollback to the previous release is exercised before every release. |
| **Backward-compatible migrations** | Schema/data changes use expand → migrate → contract; old and new versions run side by side. |
| **Deploy what was tagged** | Production runs only signed artifacts built from a release tag. |
| **Release audit trail** | Every deployment records who, what version, when, and where. |

## 11. Enforcement

| Mechanism | Enforces |
|---|---|
| **Git hooks** | Fast local checks (§2). |
| **Branch protection** | No direct pushes, required reviews, required checks, linear history, signed commits. |
| **CI** | Re-runs all hook checks; commit message lint; PR size; tests; quality gates. |
| **Release pipeline** | Tagging, versioning, artifact build/sign/publish, changelog, SBOM, provenance. |
| **Periodic audit** | Stale branches, long-lived flags, unsupported release lines, unsigned history. |

---

**Guiding principle:**

> Keep main green. Ship small. Make every change traceable. Fix forward, backport deliberately. Sign what you ship. Never move a tag. Always know how to roll back.
