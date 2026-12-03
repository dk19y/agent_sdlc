---
tags:
- reading
order: 16
---
# Can we account for what entered the build?

A library saves a few lines in the application but brings transitive packages, new licenses, and a second update schedule. The question for the reviewer extends beyond whether the import compiles.

A dependency proposal can name the capability, owner, and alternatives. A lockfile then makes the selected versions inspectable when two builders produce different results.

> “New direct dependencies are justified in the PR; major ones require an ADR.” [[security-dependencies-001]]

> “Lockfiles are committed; dependencies are pinned to exact versions or hashes.” [[security-dependencies-009]]

The shipped binary raises another question. Its inventory describes the components inside it. Its provenance connects that particular artifact to the build that produced it. A team investigating a release may need both records.

> “Build provenance attestation is published (SLSA level 2 or higher).” [[security-supply-chain-004]]

> “An SBOM is published with every release.” [[security-supply-chain-005]]

**The question.** Starting with a shipped artifact, could you identify its inputs, its builder, and the owner of a dependency update?

## Read the complete rules for this decision

- [[security-dependencies|Dependency governance]]
- [[security-supply-chain|Supply chain]]
