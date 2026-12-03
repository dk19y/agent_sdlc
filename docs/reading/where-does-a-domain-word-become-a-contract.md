---
tags:
- reading
order: 1
---
# Where does a domain word become a contract?

Imagine a checkout PR that adds a customer identifier. The product brief says “buyer”, the API says “customer”, and the handler accepts a string. A reviewer has three decisions to make. Do the words mean the same thing? Can two identifiers be mixed up? What will callers depend on once this ships?

The glossary rules ask a word to survive the journey from requirement to interface. Your note about needing both local and global vocabulary raises a concrete test. If Billing and Support use “account” differently, where would someone look up each definition, and where would they find the mapping?

> “Every domain noun used in PRD and design docs is defined in the glossary.” [[quality-vocabulary-003]]

> “Each bounded context has its own glossary, not one global glossary.” [[quality-vocabulary-008]]

A named OrderId lets an interface distinguish the order argument from a CustomerId. A prefix such as order- on the wire is a separate format decision. Consider a call with the two arguments reversed, then a client reading yesterday’s response. The type check and the compatibility check catch different mistakes.

> “Domain identifiers and quantities use named types (`OrderId`, `Money`) at public boundaries.” [[quality-types-005]]

> “No backward-incompatible IDL change without an explicit version bump.” [[quality-contracts-004]]

**The question.** Which terms must every team share, which belong to one context, and what evidence should a reviewer see when either changes?

## Read the complete rules for this decision

- [[quality-vocabulary|Domain vocabulary]]
- [[quality-contracts|Contracts and IDL]]
- [[quality-types|Type quality]]
- [[design-api-review|API review]]
