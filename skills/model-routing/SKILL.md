---
name: model-routing
description: >-
  Designs and configures dynamic model and provider routing—separating
  capability-tier selection (strong vs. fast/cheap models, RouteLLM, semantic
  routers) from endpoint/provider routing (latency, SLA, cache warmth, cost,
  failover via LiteLLM/OpenRouter/Portkey). Use when routing requests across
  multiple LLMs or providers. Do NOT use for single-provider SDK integration
  (use calling-llm-apis) or general cost/caching budgets (use cost-optimization).
license: MIT
---

# Model Routing

## When to Use
- Splitting traffic between fast/cheap small models and frontier reasoning models by task difficulty.
- Decoupling **model choice** from **provider/region choice** (e.g., direct API vs. Bedrock/Vertex vs. self-hosted).
- Configuring AI gateway routing policies (`LiteLLM` Router, `OpenRouter`, `Portkey`, `vllm-project/semantic-router`, `RouteLLM`).
- Preserving prompt-cache affinity while failing over across healthy providers.

## When NOT to Use
- Writing a basic single-provider HTTP/SDK client — use `calling-llm-apis` instead.
- Designing retry backoff/circuit-breaker mechanics globally — use `reliability-engineering` instead.
- Cutting token bloat, configuring batch APIs, or adding semantic response caches — use `cost-optimization` instead.

## Required Inputs
- Candidate model pool with capability profile, context window, privacy/data-residency approval, and unit pricing.
- Routing signal options (explicit task type, heuristic complexity, trained preference router like `RouteLLM`, confidence cascade).
- Constraints: allowed data-egress regions/providers, latency p95 SLO, and quality-floor metric from `model-evaluation`.

## Step-by-Step Workflow
1. **Separate the Two Routing Decisions:**
   - *Capability routing:* **Which model tier** should solve this task? (e.g., extract/classify → small fast model; ambiguous reasoning → frontier model).
   - *Provider routing:* **Which host/region** serves that model? (based on uptime, TTFT, throughput, ZDR/compliance, price, and **prompt-cache warmth**).
2. **Start Deterministic Before ML-Based Routing:** Route explicit endpoints/workflows deterministically first (e.g., `/summarize` → small tier, `/plan` → frontier tier). Add learned/semantic routers (e.g., `RouteLLM`, `semantic-router`) only when a single mixed endpoint shows wide task-difficulty variance *and* you have labeled eval data.
3. **Verify Privacy & Feature Parity on Every Fallback Route:** Only put models/providers in the fallback list that match required **data-residency/ZDR terms**, context-window size, tool-calling fidelity, and structured-output support.
4. **Preserve Prompt-Cache Affinity:** Sticky-route repeated sessions/tenants to the same provider/replica whenever cache warmth is active—switching providers blindly on every request destroys prefix-cache discounts and increases TTFT.
5. **Add Confidence / Eval-Backed Escalation (Optional Cascade):** When cascading cheap → strong, define a deterministic escalation trigger (validation failure, low confidence, explicit `"escalate"` classification) and cap total attempts at 1 escalation.
6. **Log Exact Route Decisions & Shadow-Test Changes:** Record `requested_alias`, `selected_model`, `selected_provider`, `router_reason`, `fallback_triggered`, and outcome quality. Shadow-test new router weights before shifting live traffic.

## Quality Checks
- [ ] Capability routing and provider routing are configured as separate, inspectable policies.
- [ ] Every fallback target meets identical privacy/ZDR, context-length, and tool/schema contracts.
- [ ] Sticky affinity preserves prompt-cache hit rates across multi-turn sessions.
- [ ] Router logs exact decision metadata (`selected_model`, `selected_provider`, `reason`, `fallback_used`).
- [ ] Quality floor is verified offline on the mixed-query eval set before shipping dynamic routing.

## Failure Guardrails
- **Incompatible Silent Fallback:** Falling back from a strict-schema/tool-capable model to a weaker model breaks JSON parsers and agent loops—test every fallback path in CI.
- **Compliance Leak via Multi-Provider Router:** Sending regulated EU/HIPAA prompts to a cheaper unapproved cloud host violates `data-governance`—enforce provider allowlists strictly.
- **Router Latency Overhead:** Running a heavy LLM just to choose which LLM to call wipes out latency/cost gains—keep the router sub-50 ms (heuristic, embedding/classifier, or static rule).
- **Thrashing Cache Warmth:** Load-balancing randomly across 5 hosts serving the same long system prompt eliminates prefix cache reuse.

## Executable Verification
```bash
# Run routing policy tests: verify tier selection, ZDR allowlist, and simulated 429/5xx failover
pytest tests/test_model_routing.py -v
```
- **Pass criteria:** Simple/complex fixtures route to expected tiers, disallowed providers are never selected, simulated primary `429` fails over cleanly to an approved compatible fallback, and route metadata is emitted in traces.

## References
- [Capability vs. Provider Routing & Fallback Matrix](./references/routing-checklist.md)
