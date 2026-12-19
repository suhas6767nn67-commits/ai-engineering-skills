# Cascading Failure Prevention, Jitter & Retry-Owner Matrix

## Full Jitter Formula (AWS Builders' Library)
```text
sleep = random(0, min(cap, base * 2^attempt))
```
- Always check `Retry-After` header first (respecting request deadline ceiling).
- Stop retrying immediately if remaining deadline < expected `sleep + min_call_time`.

## Single Retry-Owner Rule
| Topology | Who Owns Retries | Everyone Else |
| :--- | :--- | :--- |
| Direct app → LLM API | Application client (`tenacity` / `resilience4j`) | Set SDK `max_retries=0` |
| App → AI Gateway (LiteLLM / Agent Router) → LLM API | AI Gateway (single point for circuit breaker + failover) | App does `0` retries on LLM errors (1 short connect retry max) |
| Durable Workflow (Temporal) | Activity retry policy | Inner SDK `max_retries=0` |

## Circuit Breaker States
- **Closed:** Normal traffic; track rolling error/timeout ratio over sliding window.
- **Open:** Fast-fail immediately to fallback (protects upstream & preserves local threads/connections).
- **Half-Open:** Allow a small capped probe batch; close on sustained success, re-open immediately on failure.

## Note on Upstream Naming
- `envoyproxy/ai-gateway` transitioned to **Agent Router** (`theagentrouter/agent-router`) — verify current CRDs/docs when configuring Kubernetes edge AI gateways.
