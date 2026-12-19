---
name: calling-llm-apis
description: >-
  Implements vendor-neutral HTTP and SDK clients, streaming handlers,
  authentication, and normalized error/usage extraction for LLM provider APIs.
  Use when integrating OpenAI-compatible, Anthropic, Gemini, or gateway API
  endpoints into application code. Do NOT use for dynamic multi-model routing
  policies (use model-routing), retry/circuit-breaker topologies (use
  reliability-engineering), or chat UI rendering (use building-chatbots).
license: MIT
---

# Calling LLM APIs

## When to Use
- Adding or refactoring an LLM provider client wrapper or OpenAI-compatible gateway SDK.
- Implementing SSE/token streaming, tool-call delta assembly, or cancellation (`AbortSignal`).
- Configuring API authentication (API keys, workload identity federation, secret managers).
- Normalizing request/response shapes and token usage fields across multiple providers.

## When NOT to Use
- Deciding *which* model or provider to route a request to based on cost/difficulty/SLA — use `model-routing` instead.
- Designing circuit breakers, bulkheads, backoff formulas, or failover graphs — use `reliability-engineering` instead.
- Building frontend chat components or thread state machines — use `building-chatbots` instead.

## Required Inputs
- Target runtime/language and provider endpoint(s) (direct SDK vs. OpenAI-compatible gateway proxy).
- Required modalities and features (text, vision, streaming, reasoning tokens, tool calls, structured JSON).
- Authentication method (environment variables, IAM/workload identity, proxy virtual key).
- Per-request timeout and token-limit (`max_output_tokens`) constraints.

## Step-by-Step Workflow
1. **Isolate Behind an Internal Adapter:** Wrap vendor SDKs behind a thin domain interface (`generate`, `stream`) so business logic never imports vendor-specific response classes directly.
2. **Pin Contracts & Versions:** Align payloads to the canonical OpenAPI 3.1 / API resource spec (e.g., Responses API vs. Chat Completions vs. Messages API). Pin explicit model snapshot IDs rather than floating aliases in production.
3. **Wire Secure Auth:** Read credentials strictly from environment variables or workload identity / secret stores—never hardcode keys, never log Authorization headers, and keep server-side keys out of browser bundles.
4. **Set Explicit Bounds on Every Call:** Always set `timeout`, `max_tokens`/`max_output_tokens`, and optional `user`/tenant metadata. Support cancellation propagation when downstream callers disconnect.
5. **Handle Streaming & Partial Events Safely:** Parse SSE frames strictly, reassemble streamed tool-call JSON fragments before executing tools, handle mid-stream error events explicitly, and flush final usage stats if emitted in trailing chunks.
6. **Normalize Usage & Errors:** Map provider-specific errors to typed internal categories (`RateLimit`, `Timeout`, `ContextOverflow`, `ContentFiltered`, `InvalidRequest`, `Provider5xx`). Capture `input_tokens`, `output_tokens`, `cache_read_tokens`, `cache_write_tokens`, and `reasoning_tokens` separately.

## Quality Checks
- [ ] Business logic depends on an internal adapter/gateway interface, not raw vendor payloads.
- [ ] Every API call sets explicit timeout and max output token caps.
- [ ] Zero API keys or credentials exist in source control, logs, or client-side code.
- [ ] Streaming handlers cleanly propagate aborts and surface mid-stream errors.
- [ ] Cached and reasoning tokens are parsed separately from standard input/output tokens.

## Failure Guardrails
- **Unbounded Output / Cost Spike:** Never omit `max_tokens`/`max_output_tokens` on production calls.
- **Floating Model Alias Drift:** Never rely on unpinned aliases (`latest`) where evaluation parity matters.
- **Silent Truncation:** Always inspect `finish_reason` / `stop_reason` (`length` / `max_tokens`, `content_filter`, `refusal`) before trusting output completeness.
- **Cross-Provider Semantic Drift:** Never assume `system` role placement, `temperature`, or tool-choice flags behave identically across OpenAI, Anthropic, and compatible proxies—verify each adapter path.

## Executable Verification
```bash
# Smoke-test gateway or adapter endpoint (key read from environment)
curl -fsS -X POST "${LLM_BASE_URL:-http://localhost:4000}/v1/chat/completions" \
  -H "Authorization: Bearer ${LLM_API_KEY}" \
  -H "Content-Type: application/json" \
  -d '{"model":"<pinned-model-id>","max_tokens":32,"messages":[{"role":"user","content":"Reply with OK"}]}'
```
- **Pass criteria:** HTTP `200`, valid JSON response containing `choices`/`content`, `finish_reason`, and non-zero usage token counts; zero secrets printed to logs.

## References
- [Provider Wire-Format & Error Normalization Checklist](./references/api-contract-checklist.md)
