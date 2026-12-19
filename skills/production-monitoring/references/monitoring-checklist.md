# 5-Layer AI Monitoring Dashboard & Alert Routing Checklist

## Signal Layers & Alert Severity
| Layer | Key Metric | Severity | Immediate Action |
| :--- | :--- | :--- | :--- |
| Operational | `5xx`/timeout surge, breaker open, `fallback_triggered` > baseline | **Page** | Check provider status, verify fallback health, consider rollback |
| Contract | Schema validation failure spike, tool `isError` surge | **Page** | Pin/rollback recent prompt, model alias, or tool deploy |
| Retrieval | Empty-hit rate jump, top-1 rerank score drop, index staleness > SLA | **Page / Warn** | Inspect ingestion pipeline, dead-letter queue, ACL filters |
| Economics | Cost/task or `reasoning` token burn > 2× baseline, cache hit collapse | **Warn / Page** | Check loop caps, prefix drift, runaway tenant/bot |
| Drift / Quality | Input/embedding drift, slow refusal trend, online judge dip | **Digest / Ticket** | Sample traces, run error analysis, add fixtures to `model-evaluation` |

## Hidden Technical Debt Reminders (Sculley et al.)
- Watch for **data dependencies & upstream schema changes** (silent staleness).
- Watch for **entanglement / CACE** (changing chunk size or reranker shifts prompt behavior unexpectedly).
- Watch for **hidden feedback loops** (model outputs polluting future retrieval or training corpora).
