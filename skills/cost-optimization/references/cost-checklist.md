# Unit Economics, Caching Safety & Budget Checklist

## Optimization Hierarchy (Lowest Risk → Highest Effort)
1. **Hard caps & loop hygiene:** `max_output_tokens`, `max_steps`, retry caps, remove unused tool schemas.
2. **Async Batch APIs:** Move evals, backfills, and non-realtime summaries off interactive endpoints.
3. **Exact + Prompt/KV Caching:** Deterministic hash keys + provider prefix caching / `LMCache` (track `cache_write` vs. `cache_read` breakeven).
4. **Right-sizing & cascades:** Route/distill verified simple slices to smaller models (`FrugalGPT` pattern).
5. **Semantic caching (`GPTCache`):** Strictly last, strictly non-personalized/read-only FAQs, calibrated threshold + negation tests.

## Semantic Cache Danger Tests (Must Return `MISS`)
- Entity swap: `"pricing for plan A"` vs. `"pricing for plan B"`
- Negation swap: `"is SSO enabled"` vs. `"is SSO not enabled"`
- Temporal swap: `"revenue in 2024"` vs. `"revenue in 2025"`
- Tenant swap: identical query text across `tenant_a` and `tenant_b`

## Cost Accounting Formula
```text
cost_per_success = sum(
  input_tokens * p_in
  + cache_read_tokens * p_cache_read
  + cache_write_tokens * p_cache_write
  + (output_tokens + reasoning_tokens) * p_out
  + retry_and_failed_call_cost
  + eval_judge_or_rerank_cost
) / count(successful_completed_tasks)
```
