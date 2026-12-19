# OTel GenAI vs. OpenInference Mapping & Masking Checklist

## Key Differences (Verify Before Instrumenting)
| Aspect | OTel GenAI (`semantic-conventions-genai`) | OpenInference |
| :--- | :--- | :--- |
| Format / Schema | `file_format: definition/2` YAML + `model/gen-ai/*.json` | OTLP spans + Weaver registry |
| List Encoding | Structured JSON fields (`gen_ai.*.messages`, etc.) | Flattened zero-indexed keys (`llm.input_messages.0.message.role`) |
| Span Classification | Operation names (`inference`, `execute tool`, `invoke agent`, `retrieval`, `memory`, `workflow`) | `openinference.span.kind` (`LLM`, `AGENT`, `TOOL`, `RETRIEVER`) |
| Token Breakdown | Explicit `input_tokens`, `output_tokens`, `cache_read.input_tokens`, `cache_write.input_tokens`, `reasoning.output_tokens` | `llm.token_count.prompt` / `.completion` / `.total` + details |
| Evolution Rule | Only `type` discriminators required; never add required field to existing type | Versioned registry; supports experimental `gen_ai.*` dual-export |

## Safe Production Defaults
- BatchSpanProcessor with bounded queue + timeout + clean shutdown flush.
- Mask secrets/headers unconditionally; toggle raw prompt/output capture explicitly via environment (`prod` default = redacted/off unless approved).
- Keep high-cardinality values (`session_id`, `request_id`, `user_id`) strictly on **traces/events**, never as metric labels.
