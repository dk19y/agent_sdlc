---
tags:
- reading
order: 7
---
# What evidence would make us ship this interface?

A fast laptop on the office network can make a slow page look ready. The same page can pass a screenshot comparison while its primary action is unreachable on a supported phone.

A declared browser and viewport matrix makes a compatibility promise testable. A deterministic visual test helps explain whether a screenshot changed because of a layout change or because the test captured a different moment.

> “Visual tests freeze time, fonts, animations, and data.” [[ui-testing-004]]

> “The declared browser and viewport matrix is tested.” [[ui-testing-007]]

Lab measurements catch regressions before release. A per-route measurement from users can reveal a slow path hidden by the site average. For either number to support a decision, name the workload, population, percentile, and baseline.

> “Performance comparisons use controlled environments and repeated measurements.” [[testing-performance-008]]

> “Core Web Vitals and key interaction timings are collected per route from real users.” [[ui-observability-003]]

**The question.** On which device and trip through the product would a performance or compatibility regression change the release decision?

## Read the complete rules for this decision

- [[ui-testing|UI testing]]
- [[ui-performance|Performance budgets]]
- [[ui-observability|Frontend observability]]
- [[testing-performance|Performance and compatibility]]
