# OBJECTIVE_QUALITY.md

## Philosophy

Code quality should be **measured, not debated**. A quality rule belongs here only if a tool can check it and produce a pass/fail result that any two reviewers would agree on.

Companion to [TESTING_PHILOSOPHY.md](TESTING_PHILOSOPHY.md): testing verifies *behavior*; objective quality verifies *structure, contracts, and vocabulary*.

### Core principles

- **If it can't be checked mechanically, it isn't a rule — it's a guideline.**
- Turn taste into thresholds; arbitrary-but-consistent beats perfect-but-debatable.
- One vocabulary from **PRD → Design → IDL → Code**.
- Contracts first: interfaces are defined in an IDL before they are implemented.
- Every exception is explicit, justified, and auditable.
- Enforce in CI, not in code review.

## 1. Domain vocabulary (Ubiquitous Language)

Talking about the code should sound like talking about the product. Names come from a shared domain vocabulary, not from the individual developer.

Inspired by Domain-Driven Design (Eric Evans).

### Source of truth: `GLOSSARY.yaml`

```yaml
terms:
  Order:
    definition: A customer's confirmed request to buy one or more Items.
    synonyms_banned: [purchase, cart, request]
  Customer:
    definition: A person or org with a billing account.
    synonyms_banned: [client, user, buyer]
qualifiers:            # allowed modifiers
  [pending, confirmed, cancelled, active, primary, total, max, min]
technical_suffixes:    # allowed non-domain words
  [id, count, list, map, repo, service, handler, request, response]
```

### Checks

| Check | Applies to | Pass condition |
|---|---|---|
| **Banned synonyms** | PRD, design docs, IDL, code | No banned synonym appears anywhere. |
| **Doc ↔ glossary** | PRD, design docs | Every domain noun used is defined in the glossary. |
| **IDL ↔ glossary** | IDL | Every entity, message, and enum name is a glossary term. |
| **Identifier decomposition** | Code (domain layer) | Every identifier splits into `qualifier* + term + suffix?`. `pendingOrderCount` ✅ — `procData2` ❌ |
| **Vocabulary coverage** | Code (domain layer) | ≥ 95% of identifier tokens are glossary terms, qualifiers, or technical suffixes. |
| **New-term discipline** | Pull requests | A new domain noun in code requires a glossary diff in the same PR. |

**Subjective part, made explicit:** choosing the *right* word is decided once, in glossary review (product + design + engineering). Enforcement after that is mechanical.

## 2. Contracts (IDL)

| Check | Pass condition |
|---|---|
| **IDL present** | Every public service, API, event, and cross-module boundary is defined in an IDL (Protobuf, Thrift, OpenAPI, AsyncAPI, etc.). |
| **IDL compiles** | All IDL files compile/validate with zero errors. |
| **Generated code in sync** | Regenerating from IDL produces no diff. |
| **Breaking-change detection** | No backward-incompatible IDL change without an explicit version bump (e.g. `buf breaking`, `openapi-diff`). |
| **IDL documented** | 100% of IDL messages, fields, and methods have descriptions. |

## 3. Type quality

| Check | Pass condition |
|---|---|
| **Strict mode** | Type checker runs in strictest mode with zero errors (`mypy --strict`, `tsc --strict`, `-Werror`, etc.). |
| **Type coverage** | ≥ 95% of expressions/declarations are typed. |
| **No escape hatches at boundaries** | No `any` / `Any` / `interface{}` / `Object` in public signatures. |
| **Justified suppressions** | Every `type: ignore`, `@ts-ignore`, `unsafe`, or cast carries a written reason. |
| **Domain types over primitives** | Domain identifiers and quantities use named types (`OrderId`, `Money`), not raw `string`/`int`, at public boundaries. |

## 4. Size and complexity

| Metric | Threshold |
|---|---|
| **Module / file length** | ≤ 1000 lines |
| **Function length** | ≤ 80 lines |
| **Cyclomatic complexity** | ≤ 10 per function |
| **Cognitive complexity** | ≤ 15 per function |
| **Parameters per function** | ≤ 5 |
| **Nesting depth** | ≤ 4 |
| **Duplicated code** | < 3% |

Generated code is excluded from size and complexity limits.

## 5. Naming conventions

Beyond vocabulary (Section 1), names must follow mechanical rules:

| Check | Pass condition |
|---|---|
| **Case convention** | Matches language convention (snake_case, camelCase, PascalCase) — enforced by linter. |
| **Minimum length** | ≥ 3 characters, except conventional loop indices (`i`, `j`, `k`). |
| **Banned generic names** | No `data`, `info`, `tmp`, `temp`, `obj`, `val`, `foo`, `bar`, `stuff`, `thing`, `manager`, `helper`, `util`. |
| **No numeric suffixes** | No `order2`, `customerNew`, `handlerFinal`. |
| **Booleans read as predicates** | Booleans start with `is`, `has`, `can`, `should`. |

## 6. Structure and hygiene

| Check | Pass condition |
|---|---|
| **Lint clean** | Zero linter warnings. |
| **Format clean** | Formatter produces no diff. |
| **No import cycles** | Module dependency graph is acyclic. |
| **Layering enforced** | Declared layer rules hold (e.g. domain does not import infrastructure). |
| **Public API documented** | 100% of exported symbols have doc comments. |
| **No dead code** | Zero unused functions, types, imports, and variables. |
| **Tracked TODOs** | Every `TODO` / `FIXME` references an issue. |
| **Justified suppressions** | Every lint suppression carries a written reason. |

## 7. Exceptions

Thresholds are deliberately strict. Exceptions are allowed but must be:

- Listed in a single allowlist file (e.g. `quality-exceptions.yaml`).
- Accompanied by a written reason and owner.
- Reviewed periodically; the allowlist should shrink over time.

Inline suppressions without a reason fail the build.

## 8. Enforcement stages

| Stage | Checks |
|---|---|
| **Developer loop** | Lint, format, type check, naming conventions |
| **Pull request** | All of the above + size/complexity, IDL sync and breaking-change, glossary checks, new-term discipline |
| **Nightly** | Vocabulary coverage report, duplication report, exception-allowlist trend |
| **Release qualification** | Zero unjustified exceptions; all gates green |

---

**Guiding principle:**

> Speak the product's language. Define contracts before code. Make the type system carry the meaning. Keep units small. Measure everything; argue about nothing.
