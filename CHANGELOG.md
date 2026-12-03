# Changelog

All notable changes to the rule set. Versioning rules are in [RULE_SCHEMA.md](RULE_SCHEMA.md) §11.

## 0.7.0 - 2026-11-22

### Added
- Recurring review. Each rule shows when it was last reviewed and by whom; a review blesses the rule's current text and goes stale if the rule changes or after 90 days. A rule can be flagged for a later look. Stored in `rule-reviews.yaml`.
- Proposed rule `META_INTAKE_005` and constitution Article 6 clause 5.
- Rule Manager: Bless and Flag for later on each rule, a review filter, and a light theme with a dark toggle.
- Rule Manager keyboard: one key per action for moving, reviewing, deciding problems, and filtering; a help sheet (`?`); a command palette (`Cmd K`) that goes to any rule or pillar and runs bulk actions with a confirmation step.
- Rule Manager review priority: every rule is ranked for review with its reasons shown, and `R` starts a queue of everything needing review, most urgent first.

## 0.6.0 - 2026-11-22

### Added
- Field standards in RULE_SCHEMA.md §2: how `title`, `statement`, `rationale`, `check.how`, and `remediation` are written, with the word lists the validator flags.
- Proposed rules `META_RULE_FORM_006` to `META_RULE_FORM_010`, and constitution Article 1 clauses 6 and 7.
- `tools/validate.py` checks titles, statements, rationales, and remediations against the field standards.
- `tools/server.py` is now the Rule Manager: an explorer tree, rule and problem lists, a rule detail pane with its findings and comments, and the maturity matrix. Accepting or dismissing a finding is recorded in `decisions.yaml`.
- `reviews/meta-review/`: the first agent review of all 579 rules against four constitution rules (115 findings; no rule changed).

## 0.5.0 - 2026-11-22

### Added
- `INTAKE.md`: the procedure that maintains the rule set, from where proposals come from, through the decision ladder, to the quarterly health review.
- Constitution Article 6 and sub-dimension `META_INTAKE` with 4 proposed rules.
- `agents/rule-steward.md`: the role file for the agent that runs intake.
- `tools/similar.py`: lists the existing rules nearest to a proposed statement.

## 0.4.0 - 2026-11-22

### Added
- `CONSTITUTION.md` and the `META` pillar: 23 proposed rules about the rule set itself, in five sub-dimensions. Never applied to an app.
- `tools/validate.py`, which checks the rule set against the constitution, and `tools/build_index.py`, which generates `RULES.md`.
- Pillar `ENVIRONMENT` (development environment). Reason it is a pillar and not a sub-dimension: its rules were scattered across Docs, Release, AI, and Collaboration, and every agent-checked rule in every other pillar depends on an agent being able to set up, run, and verify the app.
- Sub-dimensions `DOCS_TRACEABILITY`, `SECURITY_ABUSE`, `AI_ROLES`, `AI_AUTONOMY`, `AI_ROUTINES`, `AI_TRACES`.
- 69 proposed rules: 11 in `ENVIRONMENT`, 4 in `DOCS_TRACEABILITY`, 4 in `DESIGN_PRD`, 3 in `RELEASE_PULL_REQUESTS`, 3 in `RELEASE_DEPLOYMENT`, 5 in `SECURITY_ABUSE`, 16 in the four new `AI` sub-dimensions, and 23 in `META`.
- Rule fields `cadence` (set on every rule as a derived default), `tags`, and `formerly`.

### Moved (old ID is kept in each rule's `formerly` field)
- `DOCS_ONBOARDING_001`–`006` to `ENVIRONMENT_SETUP`, `ENVIRONMENT_DEV_LOOP`, and `ENVIRONMENT_ONBOARDING`.
- `RELEASE_HOOKS_001`–`007` to `ENVIRONMENT_HOOKS`.
- `AI_INSTRUCTIONS_001`–`007` to `ENVIRONMENT_AGENT_INSTRUCTIONS`.
- `COLLABORATION_WORKSPACES_006` to `ENVIRONMENT_SETUP`.
- `DESIGN_FLOW_001`–`003` to `DOCS_TRACEABILITY`.

### Removed
- Sub-dimensions `DOCS_ONBOARDING`, `RELEASE_HOOKS`, `AI_INSTRUCTIONS`, and `DESIGN_FLOW`, now empty.
- `tools/add_collaboration.py`, a one-off generator superseded by the records it produced.

## 0.3.0 - 2026-11-22

### Added
- Proposed dimension `COLLABORATION` with 38 proposed rules in 7 sub-dimensions: work claims, workspaces and worktrees, integration flow, conflict hot-spots, release coordination, identity, and handoffs. None are enforced yet.
- Rule status `proposed`, and the review and tracking loop (RULE_SCHEMA.md §12).
- `tools/server.py`: a local server for browsing the rules and commenting on them; comments are stored in `comments.yaml`.

## 0.2.0 - 2026-11-22

### Added
- `MATURITY_MATRIX.md`: what an app looks like at each tier in each dimension, the tier membership test for rules, and the questionnaire for choosing an app's tier.
- Rule packs (`base`, `service`, `ui`, `web`, `ai`). Every rule now has a `pack` field.
- Rule fields `status`, `since`, `revised`, `effective_from`, `retired_reason`, `superseded_by`.
- Finding statuses `exempt` and `error`; finding field `enforcement` (`enforced`, `advisory`, `upcoming`).
- Waiver record and attestation record, both with mandatory expiry.
- A per-dimension score for medium and low findings in the report.
- Versioning rules for the rule set, and this changelog.

### Changed
- The tier verdict now treats `unknown` and `error` at critical or high severity as blocking.
- Web-only rules (Core Web Vitals, bundle budgets, browser matrix, browser-side security) moved from applying to every UI to the `web` pack.

## 0.1.0 - 2026-11-22

### Added
- 468 rules extracted from the nine discipline documents, in 10 dimensions and 72 sub-dimensions.
- `DIMENSIONS.yaml`, `RULES.md`, `RULE_SCHEMA.md`, and `rules/<DIMENSION>.yaml`.
