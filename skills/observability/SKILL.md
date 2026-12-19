---
name: observability
description: >-
  Instruments distributed traces, spans, token/cache/reasoning metrics, and
  structured events for AI apps using vendor-neutral OpenTelemetry GenAI
  semantic conventions (gen_ai.*) or OpenInference over OTLP (e.g., OpenLLMetry,
  Langfuse). Use when adding tracing, prompt/tool/token logging, or telemetry
  schemas. Do NOT use for live drift detection and incident alerting (use
  production-monitoring) or offline eval grading (use model-evaluation).
license: MIT
---

# AI Observability

## When to Use
- Setting up end-to-end OpenTelemetry (`OTLP`) tracing across LLM calls, embeddings, retrieval, memory, tool executions, and agent turns.
- Standardizing attribute names and metrics on **OTel GenAI Semantic Conventions** (`gen_ai.*`, `definition/2`) or **OpenInference**.
- Separating standard input/output tokens from `cache_read`, `cache_write`, and `reasoning` output tokens.
- Exporting traces cleanly to portable backends (Langfuse, Phoenix, Jaeger, Grafana, Datadog) without vendor SDK lock-in.

## When NOT to Use
- Configuring drift detection, quality-degradation alerts, or incident dashboards post-deploy — use `production-monitoring` instead.
- Authoring golden eval suites or LLM judges — use `model-evaluation` instead.
- Implementing PII redaction pipelines for regulatory erasure — use `data-governance` instead.

## Required Inputs
- Runtime stack (`python`/`ts`), auto-instrumentation libraries (`OpenLLMetry` / native OTel SDK), and target OTLP exporter endpoint.
- Chosen semantic convention profile (**OTel GenAI `gen_ai.*`** vs. **OpenInference**, or dual-emission).
- Content-capture privacy policy (full prompt/completion logging vs. opt-in masked/redacted content in prod).

## Step-by-Step Workflow
1. **Emit Vendor-Neutral OTLP from Day 1:** Configure standard OpenTelemetry SDK + OTLP exporter (`OTEL_EXPORTER_OTLP_ENDPOINT`) so switching observability backends requires only an env var change—not rewriting instrumentation.
2. **Pick & Honor One Canonical Convention:**
   - *OTel GenAI (`semantic-conventions-genai`):* Use established operation vocabulary (`inference`, `embeddings`, `execute tool`, `invoke agent`, `plan`, `memory`, `retrieval`, `workflow`). Follow its strict rule: **no attribute without a signal** (every attribute belongs to a span, metric, or event), and only discriminator `type` fields are required in JSON payload schemas.
   - *OpenInference:* Set `openinference.span.kind` (`LLM`, `AGENT`, `TOOL`, `RETRIEVER`, `EMBEDDING`), flatten message lists with zero-based indices (`llm.input_messages.0.message.role`), and propagate session/user/prompt metadata context attributes.
3. **Model Exact Token Breakdowns:** Record `input_tokens`, `output_tokens`, `cache_read.input_tokens`, `cache_write.input_tokens`, and `reasoning.output_tokens` distinctly—never lump cached/reasoning tokens into plain input/output counts.
4. **Propagate Correlation Context Across Every Hop:** Attach `trace_id`, `span_id`, `tenant_id` (hashed if sensitive), `session_id`/`thread_id`, `prompt_version`, `model_id`, `router_reason`, and `fallback_triggered` across async workers, tool calls, and sub-agents.
5. **Mask Sensitive Payloads Before Export:** Gate raw prompt/completion/tool-arg capture behind explicit env/config flags (e.g., OpenInference `TraceConfig` data masking). Never export API keys, Authorization headers, or unredacted PII by default in production.
6. **Keep Overhead Bounded & Non-Blocking:** Export spans asynchronously via batch processors with queue caps and graceful shutdown flushing so observability outages never slow down or crash user requests.

## Quality Checks
- [ ] Every trace forms a connected parent→child tree (`root agent turn -> retrieval / LLM / tool spans`).
- [ ] Telemetry emits standard OTLP using OTel GenAI `gen_ai.*` or OpenInference attributes (zero proprietary lock-in).
- [ ] Token metrics separate `input`, `output`, `cache_read`, `cache_write`, and `reasoning` counts.
- [ ] Raw prompts/PII/secrets are masked or disabled by default in production configs.
- [ ] Export failures drop telemetry gracefully without blocking or throwing on the request hot path.

## Failure Guardrails
- **Disconnected Orphan Spans:** Breaking context propagation across async queues/threads/sub-agents leaves flat disconnected LLM calls you cannot debug as one user turn.
- **High-Cardinality Metric Label Explosion:** Putting raw `user_id`, `prompt_text`, or `trace_id` onto Prometheus/OTel *metric* labels explodes storage and crashes collectors—keep high-cardinality IDs on *traces/logs*, not metrics.
- **Unmasked Secret / PII Export:** Auto-instrumentation happily captures raw auth tokens, SSNs, or private docs inside span attributes unless masking is explicitly configured.
- **Synchronous Blocking Export:** Sending spans synchronously per call adds tail latency and causes outages whenever the collector stalls.

## Executable Verification
```bash
# Capture & validate sample trace JSON against OTel GenAI conventions / schema checks
pytest tests/test_telemetry_spans.py -v
# If extending OTel GenAI semantic convention YAML/JSON models directly:
make test-json-schemas
```
- **Pass criteria:** Emitted trace contains connected parent→child spans with valid `gen_ai.*` / OpenInference attributes, separate cache/reasoning token fields, zero unmasked seeded secrets/PII, and non-blocking behavior when OTLP collector is unreachable.

## References
- [OTel GenAI vs. OpenInference Mapping & Masking Checklist](./references/observability-checklist.md)
- [Sample OTel GenAI Trace Fixture](./assets/sample_otel_trace.json)
