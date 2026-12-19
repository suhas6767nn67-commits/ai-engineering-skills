# Capability vs. Provider Routing & Fallback Matrix

## Two-Stage Routing Blueprint
1. **Stage A — Model Tier Selection:**
   - Static task-based map (preferred baseline; zero extra latency).
   - Learned/semantic router (`RouteLLM`, `vllm-project/semantic-router`) when mixed-intent single endpoint has ≥ 20% frontier spend on easy queries.
   - Cascade (cheap → strong) strictly on deterministic failure or calibrated confidence cutoff.
2. **Stage B — Provider / Replica Selection:**
   - Filter first by **hard constraints** (data residency, ZDR/no-training, context window, structured output/tool support).
   - Rank remaining eligible endpoints by **cache warmth**, live error rate, p95 latency, then unit cost.

## Fallback Compatibility Rules
- Never fall back silently to a model with a smaller context window than the incoming prompt.
- Never fall back to a model that drops tool-call IDs or strict JSON constraints.
- Emit `fallback_triggered=true` and alert if fallback share exceeds normal baseline (signals hidden primary degradation).
