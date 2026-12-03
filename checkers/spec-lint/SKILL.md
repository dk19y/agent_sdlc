---
name: spec-lint
description: Lint a SPEC.md, standalone or in a vault of linked term notes — document structure, EARS requirement syntax, glossary-as-types — then judge the semantic rules (undeclared nouns, event vs state, When vs If, testable response). Use when the user asks to lint, check or review a spec, or types /spec-lint <file>.
---

# /spec-lint — Lint a spec

Rules and the two document shapes (v0, and a spec in a vault whose notes are its glossary): `/Users/dhana/agent_sdlc/checkers/spec-lint/rules.md`. The steps are the same for both; give the spec file, not the folder.

## Steps

1. **Build if needed** (Go 1.24+):
   ```bash
   cd /Users/dhana/agent_sdlc/checkers/spec-lint && [ bin/spec-lint -nt main.go ] || go build -o bin/spec-lint .
   ```
   If the build fails, stop and show the error.

2. **Deterministic rules**:
   ```bash
   /Users/dhana/agent_sdlc/checkers/spec-lint/bin/spec-lint check --json <SPEC.md>
   ```
   Exit 1 means error-severity findings — still continue. Exit 2 is a usage/I-O failure: stop and report it.

3. **Semantic tasks**:
   ```bash
   /Users/dhana/agent_sdlc/checkers/spec-lint/bin/spec-lint tasks <SPEC.md>
   ```
   Returns a JSON array of tasks, one per rule: `rule`, `instructions`, `answer_shape`, `glossary`, `items`.

4. **Answer each task.** Judge every task independently, following its `instructions` exactly and returning JSON in its `answer_shape`. If the Agent tool is available, give each task to its own subagent with `model: haiku` and the task JSON as the prompt (ask it to reply with only the JSON); otherwise answer inline. Do not judge rules a task does not ask about. Evidence must be copied verbatim from the requirement.

   Collect the answers into one JSON array, `[{"rule": "...", "items": [...]}, ...]`, and write it to a temp file.

5. **Verify the answers** (the binary drops findings whose evidence is not in the spec, or nouns that are actually declared):
   ```bash
   /Users/dhana/agent_sdlc/checkers/spec-lint/bin/spec-lint verify --json <SPEC.md> <answers.json>
   ```

6. **Report.** Merge the findings from steps 2 and 5, sorted by line. Show errors first, then warnings, then info, as `line · RULE · message`, with the suggestion underneath when there is one. A finding that carries a `file` is in a term note, not in the spec: show that file with the line. End with counts per severity and how many model findings were dropped.

   Do not edit the spec unless the user asks. If they ask for fixes, rewrite the flagged requirements one at a time and re-run from step 2.
