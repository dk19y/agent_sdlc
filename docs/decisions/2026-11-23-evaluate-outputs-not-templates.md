# ADR · Evaluate model outputs, don't template model thought

- **Date:** 2026-11-23
- **Status:** Accepted
- **Deciders:** Dhana, with Claude as sounding board

## Context

Started trying to build a "promptbook" (`pb`) tool that would let the user invoke named styles or triggers (`write like Shreyas`, `prod grade`) and have the model apply a precise template to constrain output.

Three forces pushed us off that path:

1. **Empirical.** 12 blind A/B experiments (precise template vs loose prompt) ended 6-6. Precise won for structural styles (frameworks, doctrine, numbers-up-front). Loose won for voice-heavy styles (press-release, abrasive, war-story) — the templates came out as caricature.
2. **External.** Dan Luu's *Astra testing* (2026-11) shows the same pattern empirically: adding a "skill" (= a precise template) helped some models + effort levels and *hurt* others; the "improved" skill was worse than no skill in many cases.
3. **Philosophical.** The user already built a rigorous rule system based on pass conditions a verifier checks *after* work is done. Templating prompts contradicts that pattern — it prescribes *how to work* instead of *what good looks like*.

## Decision

Stop building a prompt/template library. **Build an evaluator library instead.**

- Let the model do whatever it does — any template, voice, chain-of-thought it wants.
- Define evaluators as pass conditions: "the output names the problem before the solution," "the output uses MUST/SHOULD/MAY correctly," etc.
- After generation, run evaluators against the output. Emit `pass / fail / unknown` per criterion.
- Aggregate to a verdict the same way the SDLC rule system does.

**Evaluators are rules in the existing schema.** No parallel universe. Same validator, same verdict pipeline, same fingerprint review. `applies_when` targets output categories (`is_prd`, `is_design_doc`) instead of app facts.

## Rule format (frozen at 5 fields)

```yaml
- id: EVAL_PRD_PROBLEM_FIRST
  rule: The output names the problem being solved before describing the solution.
  why: A PRD that leads with features before problem erodes decision quality in review.
  enforcement: MUST
  tier: 2
```

- `id`, `enforcement`, `tier` — closed vocabulary, read by tools (verdict, applicability).
- `rule`, `why` — free-form prose, read by humans and models.
- `status` — implicit `Accepted` unless specified (`Proposed`, `Deprecated`, `Superseded`).
- `check` — optional; add only when the `rule`'s wording doesn't make the check obvious.

Closed vocabulary lives on exactly the four fields a tool reads to make a decision. Everything else is free prose. See [feedback_closed_vocab_scope.md](../../../.claude/projects/-Users-dhana/memory/feedback_closed_vocab_scope.md).

## Consequences

**Good:**

- Model-agnostic. Same bar whether the output came from Claude, GPT-6 Astra, or a human.
- Template-optional. If a template helps, use it; if it backfires, drop it. Eval still judges.
- No new machinery. Evaluators ride the existing rule schema + validator + verdict pipeline.
- Avoids the "wall of mud" the user warned about — determinism stays in the verdict, flexibility stays in generation.

**Costs:**

- Writing a good evaluator is harder than writing a good template. "The output is clear" is not a rule; "the output defines every acronym on first use" is.
- Evaluators lag the generator — you only know it was wrong after producing it.
- Requires a second model call (or programmatic check) per evaluation. Non-trivial at scale.

## Related

- Experiment log: 12 blind A/B tests, 6-6 result. Pattern: precise wins for structural styles, loose wins for voice-heavy styles.
- External evidence: [Dan Luu, *Astra testing*](https://danluu.com/astra-testing/) — skills that help some models hurt others; "improved" skills can get worse.
- Vocabulary scope: 4 closed fields (`enforcement`, `status`, `finding.status`, `tier`); everything else free-form.
- Prior design iteration: `pb` tool scaffold (never built) — a flat library of style files with alias resolution. Rejected in favor of evaluator library.

## Next

- When ready, translate the first 5-10 evaluators into the schema (`is_prd` + `is_design_doc` + `is_code_review_comment`).
- Decide where evaluators live in the pillar tree. Candidate: a new `PROMPTBOOK` pillar, or a sub-dimension under an existing pillar like [[quality|QUALITY]] or [[collaboration|COLLABORATION]].
- No code to write yet. Design frozen; implementation on hold.
