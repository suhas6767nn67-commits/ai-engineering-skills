---
name: system-design
description: >-
  Architects end-to-end scalable AI products and platforms—deciding
  deterministic vs. LLM vs. agent boundaries, buy-vs-build, defensive UX,
  feedback flywheels, SLA/latency/cost budgets, failure domains, and rollout
  strategy. Use for high-level AI architecture reviews, RFCs, and system design
  trade-offs. Do NOT use for low-level tuning of one narrow subsystem (delegate
  to retrieval-engineering, model-routing, ai-infrastructure, etc.).
license: MIT
---

# AI System Design

## When to Use
- Authoring or ruthlessly reviewing an AI architecture RFC, design doc, or greenfield system plan.
- Deciding between deterministic code, single LLM call, RAG, fine-tuning, workflow, or autonomous agent.
- Defining end-to-end unit economics (cost per successful task), latency budgets, SLAs, and blast-radius limits.
- Designing product feedback flywheels, graceful degradation, and phased rollout plans.

## When NOT to Use
- Implementing a single low-level component in depth (e.g., HNSW tuning → `vector-databases`; K8s Helm charts → `ai-infrastructure`; Rego policies → `data-governance`).

## Required Inputs
- Business objective, user workflow, and measurable **task success metric** (not vanity AI demos).
- Non-functional constraints: traffic volume (QPS/burst), latency p50/p95 SLO, unit-cost ceiling per task, privacy/compliance tier, acceptable failure/error rate.
- Existing infrastructure, team strengths, and vendor/hosting constraints.

## Step-by-Step Workflow
1. **Start Deterministic, Add AI Only Where Earned:** Map the user workflow as a deterministic DAG first. Insert LLM calls only on genuinely ambiguous/unstructured steps—resist jumping straight to multi-agent swarms when structured code + 1 classifier achieves higher reliability at 1/10th cost.
2. **Choose the Simplest Sufficient Paradigm:** Apply the escalation ladder: `rules/regex -> classifier/small model -> single prompt + structured output -> RAG/hybrid retrieval -> fine-tuned specialist -> deterministic workflow -> bounded agent -> multi-agent`.
3. **Budget Latency, Cost & Accuracy End-to-End:** Allocate explicit per-stage budgets (ingestion freshness, auth/policy check, retrieval, prefill TTFT, decode TPOT, guardrails, retries) and calculate **cost per successful completed task** including retry/eval overhead.
4. **Design for Failure & Defensive UX (Assume Probabilistic Output):** Specify explicit fallbacks for provider outages (`429`/`5xx`), retrieval misses, refusals, and hallucinations—citations, confidence cues, easy edit/undo, human escalation (`human-in-the-loop`), and graceful non-AI fallback mode.
5. **Wire the Data & Evaluation Flywheel from Day 1:** Connect `observability` traces + explicit/implicit user signals (edits, accepts, retries, thumbs) → error analysis (`model-evaluation`) → regression gate (`cicd-for-ai`) → iterative retrieval/prompt/model upgrades.
6. **Stress-Test Security, Governance & Scaling Seams:** Check the *lethal trifecta* (`security`), PII/retention/erasure (`data-governance`), cache isolation (`latency-optimization`), and vendor portability (gateway boundary) before greenlighting build.

## Quality Checks
- [ ] Written task-success metric, latency p95 SLO, and unit-cost ceiling exist before coding begins.
- [ ] Architecture justifies *why* a simpler deterministic/RAG approach wasn't sufficient.
- [ ] Every external dependency and model endpoint has an explicit timeout, fallback, and blast-radius cap.
- [ ] Defensive UX exists for low confidence, citation verification, timeout, and refusal states.
- [ ] End-to-end eval + observability + user-feedback flywheel is wired into the rollout plan.

## Failure Guardrails
- **Resume-Driven Architecture:** Deploying Kubernetes + multi-agent swarms + fine-tuned models for a 50-request/day internal FAQ burns months of engineering on unnecessary complexity.
- **No Vendor Exit Seam:** Hardcoding proprietary SDK primitives across 40 microservices makes model migrations and outage failovers impossible.
- **Demo-Driven Scaling:** Testing only 5 cherry-picked prompts hides tail latency, rate-limit contention, edge-case refusals, and runaway cost at real traffic.
- **Ignoring Hidden Technical Debt:** Treating the LLM prompt as "the system" while neglecting ingestion, evals, monitoring, governance, and fallbacks guarantees silent production rot.

## Executable Verification
```bash
# Run an architecture readiness checklist review against the RFC/design doc
# Confirm every subsystem row in references/system-design-checklist.md has an owner, metric & fallback
test -f docs/architecture/rfc.md && grep -E "SLO|Fallback|Cost|Security|Eval" docs/architecture/rfc.md
```
- **Pass criteria:** Design doc explicitly answers all 10 readiness gates (paradigm justification, latency/cost budgets, eval metric, vendor fallback, lethal-trifecta check, PII/erasure map, monitoring alerts, rollback plan, defensive UX, flywheel signal).

## References
- [AI Architecture RFC Review & Pattern Matrix](./references/system-design-checklist.md)
