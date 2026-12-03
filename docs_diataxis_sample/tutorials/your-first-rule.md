# Write your first rule

**This tutorial teaches you how to add a new rule to the rule set.** By the end you will have a `proposed` rule that passes the validator and is open for review. It takes about 30 minutes.

You do not need to know the schema in advance. You will meet each field as it becomes relevant.

## Before you start

You need:

- a local clone of the repository,
- Python 3.10 or newer,
- a specific behavior you have seen in real code that you want to codify (a vague preference will not survive the validator).

Pick your rule's one-sentence pass condition before you open a file. Write it on paper. If you cannot write it as a single present-tense sentence that two reviewers would judge the same way, do not proceed — rewrite the condition first.

## Step 1 — pick a dimension and sub-dimension

Open `DIMENSIONS.yaml`. Find the dimension your rule belongs to; if two feel plausible, pick the one closest to the *failure the rule prevents*. Note the dimension code (e.g. `QUALITY`) and a sub-dimension under it (e.g. `TESTS`).

Expected: you can say out loud, "this rule prevents X, which is a QUALITY problem about TESTS."

## Step 2 — add a draft record

Open `rules/QUALITY.yaml`. Scroll to the end of the `TESTS` sub-dimension. Add:

```yaml
- id: QUALITY_TESTS_042
  title: Flaky tests are quarantined within 24 hours
  dimension: QUALITY
  sub_dimension: TESTS
  maturity_level: 2
  severity: high
  statement: Every test that failed intermittently in the last 7 days is either fixed or moved to the quarantine suite.
  rationale: An untreated flake erodes trust in the whole suite within a week.
  source:
    doc: TESTING_PHILOSOPHY.md
    section: "§4"
  applies_when: []
  check:
    method: agent
    evidence: platform
    how: Read the last 7 days of CI results; a test with 1+ intermittent failures and 1+ successes is flaky; confirm each is either stable or in the quarantine config.
  cadence: nightly
  remediation: Move the flake to the quarantine suite and open an issue to root-cause it within two sprints.
  exception_policy: allowlist
  pack: base
  status: proposed
  since: "0.3.0"
```

Pick the next free number for your sub-dimension. IDs never repeat.

## Step 3 — run the validator

```sh
python3 tools/validate.py
```

Expected output: your new rule's ID in the `proposed` count, no errors. If the validator rejects it, read the error and fix the one field it points at — do not skip the check.

Common first-time failures:

- `statement` contains an obligation word ("must", "should"). Rewrite as a state: *"Every test ... is quarantined"*, not *"Teams must quarantine every test"*.
- `rationale` says "important" or "best practice". Rewrite to name the failure: *"erodes trust in the suite within a week."*
- `applies_when` uses a fact not in the closed list. Open `RULE_SCHEMA.md §5` and pick an existing one, or leave the list empty.

## Step 4 — open it for comment

```sh
python3 tools/server.py
```

Open the browser link it prints, find your rule, add a comment on it explaining the behavior you saw that prompted it. Share the link with whoever owns the dimension.

## What you did

You wrote a rule as a *record*, not as prose. You let the validator check the record's shape, and the comment server opened it for review. Nothing you did required memorizing the schema — you met it field by field.

## Next

- Learn [how to add a rule under an existing rule](../how-to/amend-a-rule.md) when yours turns out to be a near-duplicate.
- Read [why rules are records, not prose](../explanation/why-records.md) to understand why the validator is so strict.
- Look up the [full rule record reference](../reference/rule-record.md).
