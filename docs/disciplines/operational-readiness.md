# Operational Readiness

## Philosophy

Code is not done when it passes tests — it is done when **you can tell what it is doing in production**. Observability is a feature that developers build, not something operations adds later.

This document is written from the **developer's point of view**: what every engineer must instrument, emit, and verify in code before it ships.

Companion to [[design-discipline|Design Discipline]], [[testing-philosophy|Testing Philosophy]], and [[release-discipline|Release Discipline]].

Inspired by **Google SRE, OpenTelemetry, Honeycomb, Brendan Gregg's USE method, Tom Wilkie's RED method, and Stripe/Amazon operational culture**.

### Core principles

- **If it isn't observable, it isn't shippable.**
- Instrument while writing the code, not after the incident.
- Every request is traceable end to end.
- Logs are structured data, not prose.
- Measure what users experience, not just what machines do.
- Every alert is actionable and links to a runbook.
- Failure is expected; design so it is detectable, contained, and recoverable.
- Every incident ends with a permanent improvement.

## 1. The three signals (plus one)

| Signal | Answers | Standard |
|---|---|---|
| **Metrics** | *Is* something wrong? How much? | OpenTelemetry metrics / Prometheus |
| **Logs** | *What* happened in this specific event? | Structured JSON via OpenTelemetry logs |
| **Traces** | *Where* did time go across services? | OpenTelemetry tracing, W3C Trace Context |
| **Profiles** | *Which code* is consuming CPU/memory? | Continuous profiling (pprof, Pyroscope, Parca) |

All four are correlated through shared **trace ID**, **service name**, and **version**.

## 2. Metrics

### Required metrics

| Category | Metric | Method |
|---|---|---|
| **Every request-serving endpoint** | Rate, Errors, Duration (histogram) | RED |
| **Every resource (pools, queues, threads, disks)** | Utilization, Saturation, Errors | USE |
| **Every outbound dependency call** | Rate, errors, duration, per dependency | RED |
| **Every queue / async job** | Enqueue rate, processing rate, depth, age of oldest item, failures, retries | — |
| **Every cache** | Hit rate, miss rate, evictions, size | — |
| **Business events** | Domain outcomes (`orders_confirmed_total`, `payments_failed_total`) | — |
| **Build info** | `build_info{version, commit, build_time} 1` | — |

### Rules

| Rule | Pass condition |
|---|---|
| **Naming** | `<domain>_<noun>_<unit>[_total]`, snake_case, base units (`_seconds`, `_bytes`). Domain nouns from `GLOSSARY.yaml`. |
| **Histograms for latency** | Latency recorded as histograms, never averages. Report p50, p95, p99. |
| **Bounded cardinality** | Labels never contain user IDs, request IDs, emails, raw URLs, or other unbounded values. |
| **Consistent labels** | Standard labels: `service`, `endpoint`, `method`, `status_class`, `dependency`. |
| **Errors classified** | Errors labeled by stable error code / class, not by message text. |
| **Documented** | Every metric has a description and unit. |

## 3. Logs

### Required fields (every log line)

| Field | Example |
|---|---|
| `timestamp` | RFC 3339 UTC with milliseconds |
| `level` | `DEBUG`, `INFO`, `WARN`, `ERROR` |
| `service`, `version`, `env` | `order-service`, `2.3.1`, `prod` |
| `trace_id`, `span_id` | W3C Trace Context IDs |
| `event` | Stable machine-readable name: `order.confirmed` |
| `message` | Short human-readable summary |
| Context fields | `order_id`, `customer_id`, `error_code`, `duration_ms` |

### Log levels

| Level | Use when | Production default |
|---|---|---|
| **ERROR** | Request or operation failed and needs attention. | On |
| **WARN** | Unexpected but handled; degraded behavior; retry succeeded. | On |
| **INFO** | Significant business or lifecycle events (startup, config loaded, order confirmed). | On |
| **DEBUG** | Developer diagnostics. | Off, dynamically enableable |

### Rules

| Rule | Pass condition |
|---|---|
| **Structured only** | No `print`, `console.log`, or unstructured string logging (lint-enforced). |
| **Stable event names** | Dashboards and alerts key on `event`, never on `message` text. |
| **No sensitive data** | No passwords, tokens, keys, full card numbers, or unredacted PII. Redaction enforced in the logging library. |
| **Log once** | An error is logged once, where it is handled — not at every layer it passes through. |
| **Errors carry context** | Error logs include error code, cause chain, and relevant domain IDs. Stack traces for unexpected errors. |
| **No log-and-throw** | Either handle-and-log or wrap-and-rethrow; never both. |
| **Volume budget** | No per-item logging inside hot loops; sample high-volume INFO logs. |
| **Domain vocabulary** | Event names and field names use glossary terms. |

## 4. Traces

| Rule | Pass condition |
|---|---|
| **Context propagation** | Trace context propagated across every HTTP, RPC, queue, and async boundary (W3C `traceparent`). |
| **Inbound spans** | Every request handler creates a server span. |
| **Outbound spans** | Every DB query, cache call, external API call, and queue publish creates a client span. |
| **Meaningful internal spans** | Significant internal steps (validation, pricing, serialization of large payloads) get spans. |
| **Semantic conventions** | Span names and attributes follow OpenTelemetry semantic conventions. |
| **Errors recorded** | Failed spans set error status and record the exception. |
| **Async linkage** | Background jobs link to the originating trace via span links. |
| **Sampling** | Head sampling for volume; tail sampling to always keep errors and slow requests. |

## 5. Error handling for operability

| Rule | Pass condition |
|---|---|
| **Stable error codes** | Every error returned across a boundary has a stable, documented code. |
| **Classified** | Errors classified as client error, server error, dependency error, or timeout — reflected in metrics. |
| **Timeouts everywhere** | Every outbound call has an explicit timeout; no infinite waits. |
| **Bounded retries** | Retries use exponential backoff with jitter, a max attempt count, and only for idempotent/retryable errors. |
| **Circuit breakers** | Calls to unreliable dependencies are protected by circuit breakers or load shedding. |
| **Graceful degradation** | Non-critical dependency failure degrades the feature, not the whole request. |
| **Cause preserved** | Wrapped errors preserve the original cause chain. |

## 6. Health, lifecycle, and configuration

| Rule | Pass condition |
|---|---|
| **Liveness endpoint** | Reports whether the process should be restarted. Does not check dependencies. |
| **Readiness endpoint** | Reports whether the instance can serve traffic, including critical dependencies. |
| **Startup logging** | Logs version, commit, effective config (secrets redacted), and feature-flag state. |
| **Graceful shutdown** | Stops accepting traffic, drains in-flight work, flushes telemetry, then exits within a bounded time. |
| **Config validated at startup** | Invalid configuration fails fast with a clear error. |
| **Feature flags observable** | Flag evaluations are visible in logs/traces; flag state exposed via metrics or an endpoint. |

## 7. SLOs, dashboards, and alerts

### SLOs

| Rule | Pass condition |
|---|---|
| **Defined per user journey** | Each critical journey has availability and latency SLIs, e.g. "99.9% of `ConfirmOrder` requests succeed within 300 ms". |
| **Measured from metrics** | SLIs computed from existing RED metrics, not ad-hoc queries. |
| **Error budget** | Error budget tracked; budget exhaustion pauses risky releases (see [[release-discipline\|Release Discipline]] §10). |
| **In code repo** | SLO definitions versioned alongside the service (e.g. OpenSLO, Sloth). |

### Dashboards

| Rule | Pass condition |
|---|---|
| **Dashboards as code** | Dashboards are versioned in the repo and reviewed like code. |
| **Standard service dashboard** | Every service has: SLO status, RED per endpoint, dependency health, saturation, version deployed. |
| **Deploy markers** | Deployments and flag changes are annotated on dashboards. |

### Alerts

| Rule | Pass condition |
|---|---|
| **Alert on symptoms** | Page on SLO burn rate (user impact), not on raw CPU or single errors. |
| **Actionable** | Every alert has a clear action; alerts with no action are deleted. |
| **Runbook linked** | Every alert links to a runbook. |
| **Alerts as code** | Alert rules versioned and reviewed in the repo. |
| **Tested** | Alert rules are unit-tested against synthetic data where tooling allows. |

## 8. Runbooks

Every service has `docs/runbooks/` with one entry per alert plus:

| Section | Contents |
|---|---|
| **Overview** | What the service does, owners, dependencies, dashboards. |
| **Per-alert entry** | Meaning, impact, diagnosis steps (with queries), mitigation, escalation. |
| **Common operations** | Rollback, scale, drain, toggle feature flag, replay queue. |
| **Debug tooling** | How to enable debug logs, capture profiles, find a trace by ID. |

## 9. Developer-side production readiness checklist

Before a new service, endpoint, or major feature ships:

- [ ] RED metrics for every new endpoint and dependency call.
- [ ] Business-event metrics for key domain outcomes.
- [ ] Structured logs with required fields and stable event names.
- [ ] Trace context propagated across all new boundaries.
- [ ] Timeouts, bounded retries, and error classification on every outbound call.
- [ ] Liveness, readiness, and graceful shutdown implemented.
- [ ] SLOs defined; dashboard and alerts committed as code.
- [ ] Runbook entry for every new alert.
- [ ] Rollback path verified (see [[release-discipline|Release Discipline]] §10).
- [ ] Load tested at expected peak × 2 (see [[testing-philosophy|Testing Philosophy]] §5).
- [ ] No sensitive data in logs, metrics labels, or span attributes.

## 10. Incidents and postmortems

| Rule | Pass condition |
|---|---|
| **Blameless** | Postmortems focus on systems and processes, not individuals. |
| **Template** | Summary, impact, timeline, root cause(s), contributing factors, what went well, action items. |
| **Detection review** | Records how the incident was detected and how it *should* have been — missing signals become instrumentation tasks. |
| **Action items owned** | Every action item has an owner, issue, and due date. |
| **Regression test** | Every incident root cause becomes a permanent regression test ([[testing-philosophy\|Testing Philosophy]] principle). |
| **Published** | Postmortems are stored in the repo or a shared archive and are searchable. |

## 11. Enforcement

| Mechanism | Enforces |
|---|---|
| **Lint** | No unstructured logging; no `print`/`console.log`; required log fields via logging wrapper. |
| **Static checks** | Outbound clients must be constructed with timeouts; metric names match conventions. |
| **Cardinality check** | CI rejects metric labels from a banned-label list (user IDs, emails, raw paths). |
| **Integration tests** | Assert that key metrics, log events, and spans are emitted for core flows. |
| **PR template** | "Observability: metrics / logs / traces / alerts added or N/A: <reason>". |
| **Release gate** | New services cannot ship without the §9 checklist complete. |

---

**Guiding principle:**

> Instrument as you code. Measure what users feel. Make every request traceable and every log queryable. Alert on symptoms, with a runbook. Turn every incident into a signal, a test, and a fix.
