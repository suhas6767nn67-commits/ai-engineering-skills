---
name: production-monitoring
description: >-
  Detects live post-deployment AI failures—input/embedding drift, retrieval hit
  degradation, refusal/error spikes, quality regressions via sampled online
  evaluations, feedback annotations, and SLO incident alerting (e.g., Evidently,
  Arize Phoenix). Use when monitoring production AI health and setting alerts.
  Do NOT use for initial tracing instrumentation (use observability) or offline
  pre-merge eval suites (use model-evaluation).
license: MIT
---

# Production Monitoring

## When to Use
- Designing production health dashboards, SLIs/SLOs, and actionable alerts beyond bare HTTP `200` uptime.
- Detecting input/data/embedding drift, empty-retrieval spikes, refusal/fallback surges, or silent quality drops (e.g., Evidently AI, Arize Phoenix).
- Wiring sampled **online evaluation** (async judges + deterministic checks) and attaching human/automated feedback annotations back to live traces.
- Investigating silent post-release regressions caused by upstream data or vendor model updates.

## When NOT to Use
- Wiring OTel/OpenInference SDK spans and collectors from scratch — use `observability` instead.
- Creating pre-merge benchmark datasets and PR gates — use `model-evaluation` / `cicd-for-ai` instead.
- Tuning retry backoff or circuit breakers — use `reliability-engineering` instead.

## Required Inputs
- Core production SLIs/SLOs (availability, `TTFT/TPOT p95`, cost/task, quality score floor, refusal rate band).
- Baseline reference distribution (recent healthy production window or golden validation set).
- Incident ownership, paging severity thresholds, and rollback runbook links.

## Step-by-Step Workflow
1. **Monitor Beyond HTTP `200` (Silent-Failure SLIs):** Track five core AI signal groups continuously:
   - *Operational:* Error rate (`429`/`5xx`/timeouts), `TTFT`/`TPOT` p95/p99, fallback rate, circuit-breaker trips.
   - *Economics:* Tokens/request, `cache_read` hit ratio, `reasoning` token share, cost/task anomaly spikes.
   - *Retrieval:* Empty-hit rate (`0` results), top-1 rerank score distribution drop, stale-index freshness lag.
   - *Behavioral:* Refusal/abstention rate spikes, JSON/schema validation failure rate, tool error rate, `budget_exhausted` loop exits.
   - *Quality:* Sampled online evals + real user signals (thumbs, edits, retries, regenerations, support escalations).
2. **Track Input & Embedding Drift Against a Healthy Baseline:** Compare live query length, language mix, topic/embedding clusters, and document ingestion stats against a reference baseline (e.g., Evidently drift tests) to spot shifts *before* users churn.
3. **Run Sampled Asynchronous Online Evals:** Sample a representative slice (plus 100% of error/low-confidence/flagged traces) for async evaluation—never run expensive LLM judges synchronously on every prod request.
4. **Attach Structured Feedback Annotations to Traces:** Link human ratings, user edits, and automated judge scores back to exact `trace_id`/`span_id` (e.g., OpenInference annotations / Phoenix / Langfuse) so incident triage jumps straight from alert → failing traces.
5. **Prevent Alert Fatigue with Actionable SLO Burn Rules:** Page humans **only** on high-signal sustained anomalies (SLO burn rate, breaker open, schema-fail surge, zero-retrieval spike, runaway cost). Send soft drift trends to daily/weekly Slack digests.
6. **Close the Incident Loop Into Regression Tests:** Every confirmed production incident must export a scrubbed/redacted reproduction case directly into the offline golden dataset (`model-evaluation` / `cicd-for-ai`).

## Quality Checks
- [ ] Dashboards monitor silent AI failures (retrieval scores, refusals, schema fails, fallback %, cache hit %, cost/task)—not just HTTP 5xx.
- [ ] Online eval sampling runs asynchronously and never adds latency to user requests.
- [ ] Every paging alert links directly to a trace filter and a concrete rollback/mitigation runbook.
- [ ] Redacted incident traces feed back into the offline CI regression test suite.
- [ ] Drift checks distinguish expected seasonal volume shifts from real quality-impacting distribution shifts.

## Failure Guardrails
- **"200 OK" Blindness:** A silently broken embedding model, expired RAG sync, or vendor regression returns HTTP `200` cleanly while feeding users garbage.
- **Noisy Mean-Only Metrics:** Average latency and average judge score hide terrible `p99` tails and broken minority segments (e.g., one language, one tenant, one tool).
- **Paging on Raw Drift Without Impact:** Statistical drift alone fires constantly on harmless traffic shifts—alert urgently on user-impacting SLO/quality/fallback breaches, review pure drift asynchronously.
- **Unredacted Incident Exports:** Copying raw customer traces into bug trackers or eval repos leaks PII—always sanitize first (`data-governance`).

## Executable Verification
```bash
# Run synthetic drift / quality-drop alert test against monitoring suite (e.g., Evidently / pytest)
pytest tests/test_monitoring_alerts.py -v
```
- **Pass criteria:** Injected spikes in empty retrievals, schema failures, refusal rates, and synthetic drift trigger the exact expected alert severity/digest rule; normal baseline window produces zero false pages.

## References
- [5-Layer AI Monitoring Dashboard & Alert Routing Checklist](./references/monitoring-checklist.md)
