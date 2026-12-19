# AI Architecture RFC Review & Pattern Matrix

## 7 Core Production LLM Patterns (Eugene Yan / Chip Huyen Synthesis)
1. **Evals:** Measure quality & prevent silent regressions before shipping.
2. **RAG:** Ground answers in fresh external/private knowledge instead of retraining weights.
3. **Fine-Tuning:** Optimize format, style, or latency *after* prompting/RAG plateau.
4. **Caching:** Cut latency & cost via prefix/KV/semantic caching where safe.
5. **Guardrails:** Bound unsafe inputs/outputs and validate contracts deterministically.
6. **Defensive UX:** Anticipate latency/errors/hallucinations with citations, undo, and graceful fallbacks.
7. **User Feedback Flywheel:** Capture explicit/implicit corrections to compound evals & product quality.

## 10-Point Architecture Readiness Gate
1. **Business & Task Metric:** What concrete outcome improves, and how is task success measured?
2. **Complexity Justification:** Why not simpler deterministic code / single prompt / RAG?
3. **Data & Freshness:** How do updates, deletes, and ACL changes propagate end-to-end?
4. **Latency Budget:** Stage-by-stage p50/p95 ms allocation (TTFT + TPOT + retrieval + rails).
5. **Unit Economics:** Projected cost per *successful* task (including retries & reasoning tokens).
6. **Reliability & Portability:** Gateway seam, timeouts, jittered retries, fallback model/provider.
7. **Safety & Security:** OWASP `LLM01` defenses, lethal-trifecta check, sandbox boundaries.
8. **Governance & Privacy:** Data map, PII redaction pre-egress, retention & erasure cascade.
9. **Observability & Alerts:** OTel `gen_ai.*` / OpenInference traces, drift/refusal/cost alerts.
10. **Rollout & Rollback:** Coupled release bundle (code + prompt + model + index), shadow/canary gate.
