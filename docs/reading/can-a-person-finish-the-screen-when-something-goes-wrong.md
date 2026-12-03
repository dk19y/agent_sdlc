---
tags:
- reading
order: 6
---
# Can a person finish the screen when something goes wrong?

A reviewer presses Bless while the network is slow. The next card appears, then the save fails. The behavior of that moment belongs in the design as much as the appearance of the card.

Walk the action once with a keyboard and once with a narrow viewport. At the moment the card changes, look for focus, confirmation, and a path back. A mock can record who owns the current card while a request is pending.

> “Destructive actions are reversible (undo) rather than guarded by confirmation dialogs.” [[ui-states-009]]

> “Every interactive element is keyboard reachable and operable, with visible focus and no traps.” [[ui-accessibility-002]]

Now replace the short English label with a longer translation. Shared components give teams one place to fix the layout. A design review can use an actual expanded string and the same button states the implementation will exercise.

> “Long text, missing data, large numbers, RTL, and localization expansion are shown.” [[design-mocks-004]]

> “Layouts tolerate about 40% text expansion; pseudo-localization is tested in CI.” [[ui-i18n-004]]

**The question.** If the action fails or the user changes their mind, what stays visible, what has been saved, and where does focus go?

## Read the complete rules for this decision

- [[design-mocks|UI mocks]]
- [[ui-design-system|Design system]]
- [[ui-states|States and content]]
- [[ui-accessibility|Accessibility]]
- [[ui-i18n|Internationalization and copy]]
