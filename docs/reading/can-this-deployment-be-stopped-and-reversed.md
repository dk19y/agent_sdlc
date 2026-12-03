---
tags:
- reading
order: 12
---
# Can this deployment be stopped and reversed?

An old worker is still draining jobs when the new service starts writing a different schema. A healthy process and a successful deploy command tell you very little about that overlap.

Readiness governs when traffic reaches a process. A staged schema change governs which versions can share data. A useful rollout exercise puts an old reader alongside a new writer and actually tries recovery.

> “A readiness endpoint reports whether the instance can serve traffic, including critical dependencies.” [[operations-health-002]]

> “Schema and data changes use expand, migrate, contract; old and new versions run side by side.” [[release-deployment-004]]

A rollback promise can be rehearsed before release. Later, usage data can tell an owner whether real clients still depend on the deprecated path before the final removal.

> “Rollback to the previous release is exercised before every release.” [[release-deployment-003]]

> “Deprecated paths emit usage metrics so removal is data-driven.” [[ownership-deprecation-003]]

**The question.** What signal stops this rollout, and at which step would restoration begin to require a data migration?

## Read the complete rules for this decision

- [[release-deployment|Deployment and rollback]]
- [[operations-health|Health, lifecycle, and configuration]]
- [[operations-readiness|Production readiness]]
- [[ownership-deprecation|Deprecation and removal]]
