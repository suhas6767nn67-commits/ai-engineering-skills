# LLM API Contract & Error Normalization Checklist

## Canonical Error Taxonomy
| Internal Class | Typical HTTP / Provider Signal | Caller Behavior |
| :--- | :--- | :--- |
| `InvalidRequest` | `400`, bad schema, unsupported parameter | Do NOT retry; fix payload and alert developer |
| `AuthError` | `401`, `403`, invalid/expired key | Do NOT retry; fail fast and alert ops |
| `RateLimit` | `429`, `Retry-After` header | Delegate to `reliability-engineering` backoff/jitter or route failover |
| `ContextOverflow` | `400`/`413` token limit exceeded | Compact/truncate context (`context-engineering`) before retry |
| `ContentFiltered` | `refusal` / `content_filter` stop reason | Surface safe fallback UX; never blindly loop |
| `Timeout` / `Provider5xx` | `408`, `500`, `502`, `503`, `504`, `529` | Eligible for bounded retry or provider fallback |

## Usage Accounting Fields to Normalize
- `input_tokens` (prompt tokens billed at base rate)
- `output_tokens` (completion tokens excluding or noting reasoning overlap per provider)
- `cache_read_input_tokens` (discounted prefix cache hits)
- `cache_write_input_tokens` (cache creation writes)
- `reasoning_output_tokens` (hidden thinking/reasoning tokens billed as output)
- `provider_request_id` (required for vendor support escalation & log correlation)

## Streaming Edge Cases
- Client closes socket mid-generation → propagate abort signal immediately to stop paying for orphaned decode tokens.
- Empty chunk or keep-alive comment (`: keep-alive`) → skip safely without breaking parser.
- Final chunk carries `usage` only (`choices: []`) → capture usage before closing stream iterator.
- Provider emits error payload *after* HTTP `200` headers are sent → translate to explicit typed stream error event, never silently end as complete.
