---
tags:
- reading
order: 11
---
# What exactly are we calling a release?

A patch for the previous release line is ready while a breaking API change waits on main. If the version, tag, release notes, and built artifact point at different changes, a customer cannot determine what they installed.

Start with the compatibility promise. The version tells a caller what kind of change to expect. The changelog gives them a migration path when an expectation actually breaks.

> “IDL breaking-change detection agrees with the version bump.” [[release-versioning-004]]

> “Breaking changes include migration instructions.” [[release-changelog-004]]

Follow the candidate from a qualified commit to a published tag. If there are two supported lines, somebody also needs to know where the fix landed and which line still needs it.

> “Release tags point to commits that passed release qualification.” [[release-tagging-005]]

> “Every fix lists the release lines it must reach and is tracked until all backports land.” [[collaboration-release-coordination-006]]

**The question.** Given a version reported by a customer, could you recover the exact commit, its qualification evidence, and the migration advice?

## Read the complete rules for this decision

- [[release-versioning|Versioning]]
- [[release-tagging|Tagging]]
- [[release-process|Release process]]
- [[release-changelog|Changelog and release notes]]
- [[collaboration-release-coordination|Release coordination]]
