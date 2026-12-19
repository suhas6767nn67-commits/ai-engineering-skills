---
name: structured-outputs
description: >-
  Enforces strict JSON Schema or grammar-constrained generation and client-side
  semantic validation on LLM outputs. Use when implementing reliable JSON
  extraction, Pydantic/Zod contracts, or constrained decoding engines (XGrammar,
  Outlines, Instructor). Do NOT use for designing external tool RPC interfaces
  and permissions (use tool-calling) or general prompt wording (use
  prompt-engineering).
license: MIT
---

# Structured Outputs

## When to Use
- Extracting typed records, classifications, or structured payloads from unstructured text.
- Configuring grammar-constrained decoding in self-hosted serving engines (`XGrammar`, `Outlines`, vLLM/SGLang).
- Wrapping hosted LLM APIs with Pydantic/Zod validation and bounded self-correction retries (`Instructor`).
- Hardening JSON Schema definitions for cross-provider structured output compatibility.

## When NOT to Use
- Defining external RPC tool contracts, permissions, or MCP server tools — use `tool-calling` instead.
- Authoring general non-structured instructions or DSPy reasoning chains — use `prompt-engineering` instead.

## Required Inputs
- Target output contract (Pydantic/Zod model or JSON Schema Draft 2020-12 document).
- Deployment mode (hosted API native structured outputs vs. self-hosted constrained decoding engine).
- Semantic business invariants that JSON Schema alone cannot express (cross-field sums, date order, DB FK existence).
- Fallback policy when validation fails or the model refuses.

## Step-by-Step Workflow
1. **Separate Syntax from Semantics:** Use grammar/JSON-Schema constrained decoding to guarantee *syntactic* validity at logit time; always run deterministic client-side validators for *semantic* invariants (e.g., `end_date > start_date`, valid enum lookup against DB).
2. **Keep Schemas Flat, Strict & Portable:** Set `additionalProperties: false`, avoid unsupported recursive/dynamic keywords on hosted APIs, prefer explicit `enum`/`const` discriminators, and keep field descriptions crisp and unambiguous.
3. **Include Explicit Escape Hatches:** Add explicit nullable fields or a discriminated `status: "ok" | "insufficient_evidence" | "refused"` union so the model isn't forced to fabricate values just to satisfy `required`.
4. **Choose the Right Enforcement Layer:**
   - *Self-hosted engines:* Compile JSON Schema to FSM/bitmask via `XGrammar` or `Outlines` and cache compiled grammars across requests.
   - *Hosted APIs:* Use native strict `response_format` / JSON mode plus client-side `Instructor`-style parsing with bounded retries feeding back the exact validation error.
5. **Handle Refusal & Truncation Explicitly:** Check stop reason (`length`, `refusal`) *before* calling `json.loads()`—a truncated valid prefix is still broken data.
6. **Version Schemas as Contracts:** Treat breaking schema changes like API breaks; keep field additions optional/defaulted for backwards compatibility with logged eval fixtures and downstream consumers.

## Quality Checks
- [ ] Every object schema declares explicit types, `required`, and `additionalProperties: false` where supported.
- [ ] Escape-hatch fields (`null` or `status` union) exist for missing/ambiguous inputs.
- [ ] Client-side validator verifies cross-field business invariants after decoding.
- [ ] Truncation (`max_tokens`) and refusal responses are handled before parsing.
- [ ] Retry count on validation failure is strictly capped (typically ≤ 2).

## Failure Guardrails
- **Forced Fabrication:** Rigid non-nullable `required` fields force the model to invent fake emails, dates, or IDs when source text omits them.
- **Over-Reliance on Constrained Decoding:** A syntactically valid JSON object can still contain hallucinated or logically contradictory values.
- **Schema Compilation Latency Spike:** Compiling massive regexes or nested `oneOf` schemas per request hurts TTFT—pre-compile/cache schemas when using `XGrammar`/`Outlines`.
- **Silent Dialect Mismatch:** Check whether the target provider/engine supports JSON Schema `2020-12` features (`prefixItems`, `$dynamicRef`) or only a `draft-07` subset before shipping.

## Executable Verification
```bash
# Validate emitted samples against canonical JSON Schema Draft 2020-12 + business rules
pytest tests/test_structured_outputs.py -v
```
- **Pass criteria:** 100% of nominal, missing-data, special-character, and truncated/refusal test fixtures either parse into a valid typed object matching all semantic invariants or route cleanly to the explicit fallback state.

## References
- [Constrained Decoding vs. Client Validation & Schema Portability](./references/schema-guide.md)
