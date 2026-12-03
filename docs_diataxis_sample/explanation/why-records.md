# Why rules are records, not prose

The simplest version of "engineering standards" is a wiki page: a list of things engineers should do, written in prose, with paragraphs justifying each. Most companies have one. Most of those pages rot within a year.

This project does not.

## What prose cannot do

A prose rule is read, not evaluated. It has no ID, so it cannot be referenced in a review. It has no severity, so two readers argue about whether a violation is a blocker or a nit. It has no `applies_when`, so it applies to everything or nothing. It has no check, so no one knows what passing looks like. It has no `status`, so retired rules linger as advice. It has no `since`, so we cannot tell when it entered the set or whether an app was assessed against it.

A rule set that cannot answer *"does this app pass this specific rule today?"* is not a rule set. It is a reading list.

## What records make possible

A record is machine-readable. That buys five things:

1. **Determinism.** Two agents checking the same app against the same rule set emit the same findings, modulo evidence they can see. A reader asking "does this app meet tier 2?" gets the same answer regardless of who runs the check.
2. **Change control.** A record has an ID, a `since`, a `revised`, a `status`, and a changelog entry per release. We can say what the rule was last quarter and what it is now. Prose cannot.
3. **Selective applicability.** `applies_when` means a rule about queues does not fire on an app with no queues. Prose rules either apply to every app (which produces false positives) or carry a parenthetical caveat (which readers skip).
4. **Rolled-up verdicts.** Findings compose into a tier verdict, a dimension score, and a next-to-fix list. Prose can only produce a list of grievances.
5. **Reviewable discussion.** Comments attach to a record by ID. The review stays with the rule across edits. A prose wiki edit loses the discussion in the diff.

## What we give up

Records are more rigid than prose. The validator flags empty rationales, taste words, and obligation words — things that read fine in English but hide the rule's substance. Writing a good record takes longer than writing a good paragraph. We chose that cost because the alternative — prose that drifts, loses its reviewers, and eventually gets quietly ignored — is the one we have seen every team suffer before.

## The deeper reason

A rule is a claim that someone will later check. Prose makes the claim hard to check; a record makes the check possible. Everything else — the validator, the tier verdict, the comment server, the fingerprint — is downstream of that one choice.

If you remember one thing from this page: **a rule is a record because a rule has to be answerable.**

## Related

- Reference: [Rule record](../reference/rule-record.md)
- Explanation: [Why we close our vocabularies](./why-closed-vocabularies.md)
- Explanation: [Why the check must test the statement](./why-check-tests-statement.md)
