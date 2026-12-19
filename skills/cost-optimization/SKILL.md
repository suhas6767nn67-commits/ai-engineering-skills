---
name: cost-optimization
description: >-
  Reduces AI unit economics measured as cost per successful completed task—using
  token budgets, prompt/KV caching (LMCache, provider prompt caching), semantic
  response caching (GPTCache), asynchronous batch APIs, and smaller-model
  cascades. Use when optimizing LLM spend or token budgets. Do NOT use for
  latency-only profiling (use latency-optimization) or dynamic routing rules
  (use model-routing).
license: MIT
---

# Cost Optimization

## When to Use
- Diagnosing runaway LLM bills and computing **cost per successful completed task** (not raw $/1M tokens).
- Designing hard per-tenant/per-session token and dollar budgets with alerts/caps.
- Implementing provider prompt caching, KV-cache offloading (`LMCache`), semantic caching (`GPTCache`), or async Batch APIs.
- Applying FrugalGPT-style cascades and prompt/context compression without sacrificing task quality.

## When NOT to Use
- Profiling TTFT/TPOT/FlashAttention/speculative decoding for real-time speed — use `latency-optimization` instead.
- Configuring live multi-provider routing policies — use `model-routing` instead.
- Tuning retrieval recall/reranking accuracy — use `retrieval-engineering` instead.

## Required Inputs
- Current spend breakdown by endpoint, model, tenant, and token type (`input`, `cache_read`, `cache_write`, `output`, `reasoning`).
- Quality floor metric (from `model-evaluation`) that cost optimizations must not violate.
- Workload profile: real-time interactive vs. offline/async-tolerant (24-hour batch SLA).
- Privacy/tenant boundaries governing caching and shared KV reuse.

## Step-by-Step Workflow
1. **Switch the North-Star Metric to Cost per Successful Task:** Compute `(total tokens + retries + reasoning + judge + failed calls + cache writes) / successful_tasks`. A cheap model that retries 3× and fails often costs *more* than a stronger model finishing cleanly once.
2. **Audit the Biggest Spend Slices First (Pareto 80/20):** Pull token-type breakdown from `observability`. Look for bloated tool schemas, repeated system/doc prefixes, verbose outputs, runaway reasoning tokens, and un-capped retry loops.
3. **Exploit Asynchronous Batch APIs for Offline Work:** Move non-interactive jobs (evals, nightly enrichment, summaries, embeddings, classification backfills) to provider Batch APIs (often ~50% discount) instead of burning real-time interactive quota.
4. **Layer Safe Caching in Order:**
   - *Exact / Prefix / KV caching:* First check deterministic exact hash cache and provider prompt caching / `LMCache` (near-zero semantic risk, huge input-token discount). Note cache-write premiums vs. minimum reuse frequency!
   - *Semantic caching (e.g., `GPTCache`):* Apply **only** to repeatable, non-personalized, tenant-scoped queries with a strictly calibrated similarity threshold (measure false-hit rate on paraphrased *negated* or entity-changed queries!).
5. **Trim Context & Right-Size Models:** Remove unused tool definitions, compact verbose tool JSON, prune stale history (`context-engineering`), and cascade/downgrade verified easy slices to smaller models (`model-routing`) or fine-tuned specialists.
6. **Enforce Hard Budgets & Anomaly Breakers:** Attach per-request `max_output_tokens`, per-session step/dollar caps, and per-tenant daily/monthly budgets with automated alerts at 50%/80%/100%.

## Quality Checks
- [ ] Unit-cost dashboard reports cost per *successful* task with separate `cache_read`, `cache_write`, and `reasoning` slices.
- [ ] Cache-write cost is confirmed net-positive given real prefix reuse frequency and TTL.
- [ ] Semantic cache (if enabled) is strictly tenant-scoped and tested against false-positive near-miss queries.
- [ ] Offline/bulk workloads use Batch APIs where latency allows.
- [ ] Hard per-tenant and per-session budget caps stop runaway loops before bill shock.

## Failure Guardrails
- **Semantic Cache Wrong-Answer Hazard:** `"Cancel order 123"` and `"Cancel order 124"` have >0.95 embedding similarity—semantic caching personalized/entity-bearing or action queries causes catastrophic cross-entity errors!
- **Hidden Reasoning-Token Bill Shock:** Reasoning models bill internal thinking tokens at output rates—always track `reasoning_output_tokens` and cap `max_output_tokens`/reasoning effort.
- **Unprofitable Prompt-Cache Writes:** Enabling cache writes on unique single-use prompts *increases* spend due to cache-write premiums—only mark genuinely reused prefixes.
- **Penny-Wise Cheap Model Loop:** Downgrading an agent loop to a weak model that spins for 15 retries increases total cost AND ruins user trust.

## Executable Verification
```bash
# Compute cost-per-successful-task delta and check cache/budget guardrails on trace replay
python scripts/calc_unit_cost.py --traces reports/traces.jsonl --compare baseline.json
# Verify tenant-scoped cache rejects near-miss entity mismatch & enforces budget cap
pytest tests/test_cost_controls.py -v
```
- **Pass criteria:** Cost per successful task drops without violating the eval quality floor; semantic cache returns `MISS` on entity/negation swaps and cross-tenant keys; budget cap cleanly halts over-budget test session.

## References
- [Unit Economics, Caching Safety & Batch API Checklist](./references/cost-checklist.md)
- [Unit Cost Calculator (stdlib)](./scripts/calc_unit_cost.py)
