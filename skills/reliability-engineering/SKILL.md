---
name: reliability-engineering
description: >-
  Implements fault-tolerance patterns for probabilistic and rate-limited AI
  dependencies—bounded timeouts, capped exponential backoff with jitter,
  circuit breakers, bulkheads, retry budgets, load shedding, and graceful
  fallbacks (e.g., Tenacity, Resilience4j, Envoy / Agent Router). Use when
  hardening AI services against outages and cascading failures. Do NOT use for
  capability/tier routing (use model-routing) or K8s deployment manifests (use
  ai-infrastructure).
license: MIT
---

# Reliability Engineering for AI

## When to Use
- Hardening LLM APIs, vector DBs, rerankers, and external tool calls against `429`, `503`, `529`, hangs, and partial outages.
- Preventing **retry storms** and cascading failures (Google SRE / AWS Builders' Library patterns).
- Configuring network-level resilience (`Envoy` / **Agent Router** — formerly Envoy AI Gateway) or library-level retries (`tenacity`, `resilience4j`).
- Designing graceful degradation modes when every upstream LLM provider is unavailable.

## When NOT to Use
- Deciding strong vs. cheap model tiers by query difficulty — use `model-routing` instead.
- Instrumenting OpenTelemetry tracing schemas — use `observability` instead.
- Designing Kubernetes GPU node scheduling or Helm charts — use `ai-infrastructure` instead.

## Required Inputs
- Dependency map with failure modes (`timeout`, `429` rate limit, `5xx`/`529` overload, `400` deterministic error).
- End-to-end deadline budget per user request (outer timeout MUST exceed inner retries only up to deadline).
- Idempotency classification of each call (`safe to retry` vs. `non-idempotent write`).
- Fallback hierarchy (secondary provider → smaller model → cached/static/non-AI degraded mode).

## Step-by-Step Workflow
1. **Set Explicit Timeouts at Every Hop (Propagate Deadlines):** Never rely on infinite SDK default timeouts. Use distinct `connect_timeout`, `read/TTFT_timeout`, and `total_request_deadline`, propagating remaining time budget downstream so retries never exceed caller patience.
2. **Retry Only Transient Failures — With Backoff + Full Jitter:** Retry `429`, `408`, `500`, `502`, `503`, `504`, `529`, and safe connection errors. **Never retry** `400`, `401`, `403`, schema errors, or context-overflow errors blindly. Respect `Retry-After` headers when present and apply capped exponential backoff with **full jitter** (e.g., `tenacity`).
3. **Eliminate Amplified Nested Retries & Add Retry Budgets:** If gateway retries `3×` AND app SDK retries `3×`, one outage triggers `9×` load! Pick **one** retry owner per hop and enforce a global retry budget (e.g., retries ≤ 10–20% of normal traffic) to prevent retry storms.
4. **Add Circuit Breakers & Bulkheads:** Isolate failing providers quickly with a circuit breaker (`closed -> open -> half-open`) so threads don't pile up on a dead vendor. Use **bulkheads** (separate concurrency pools/queues) so a slow heavy agent job cannot starve interactive chat endpoints.
5. **Define Explicit Graceful Degradation Fallbacks:** When retries exhaust or breakers open, step down cleanly: approved fallback provider → smaller cached-prefix model → read-only search/FAQ response → queued async job with honest user messaging.
6. **Test Under Fault Injection:** Simulate high latency, `429` bursts, mid-stream disconnects, and total primary outage in staging to prove the system fails fast, sheds excess load, and recovers cleanly.

## Quality Checks
- [ ] Every external call sets explicit connect, read/TTFT, and total deadline timeouts.
- [ ] Backoff uses **capped exponential + jitter** and honors `Retry-After`.
- [ ] Non-retryable errors (`400`, `401`, `403`, `ContextOverflow`) fail immediately with zero retries.
- [ ] Exactly one layer owns retries (no multiplicative SDK × gateway × queue retry storm).
- [ ] Circuit breaker + bulkhead isolation + graceful fallback path are verified under injected failure.

## Failure Guardrails
- **Retry Storm Multiplication:** Layering default retries inside HTTP client + LLM SDK + Temporal + Envoy turns a 10% blip into a 100% self-inflicted DDoS.
- **Unjittered Synchronous Backoff:** Retrying at exact `1s, 2s, 4s` intervals synchronizes thousands of callers into thundering-herd spikes against recovering endpoints.
- **Retrying Non-Idempotent Mutations:** Automatically retrying a timed-out `POST /send-email` or tool write executes duplicate real-world side effects without an idempotency key.
- **Missing Load Shedding:** Accepting unbounded queued LLM requests during a slowdown exhausts memory and drives p99 latency to infinity—shed excess traffic cleanly with `429`/`503`.

## Executable Verification
```bash
# Run fault-injection tests (timeouts, 429 Retry-After, non-retryable 400, breaker trip & half-open recovery)
pytest tests/test_resilience.py -v
# If using tenacity repo conventions:
uv run poe check
```
- **Pass criteria:** `400`/`401` execute **exactly 1 attempt**; `429` retries respect `Retry-After` + jitter within deadline; sustained `5xx` trips circuit breaker open and fast-fails to fallback; recovery probe closes breaker automatically.

## References
- [Cascading Failure Prevention, Jitter & Retry-Owner Matrix](./references/reliability-checklist.md)
