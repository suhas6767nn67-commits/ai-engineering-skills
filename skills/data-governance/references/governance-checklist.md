# AI Data Map, OpenLineage & PII Governance Checklist

## Every Store to Cover in Retention & Erasure Tests
- [ ] Raw object storage / source connector snapshots
- [ ] Parsed/chunked staging tables & dead-letter queues
- [ ] Vector database collections + payload metadata
- [ ] Long-term agent memory store (e.g., Mem0)
- [ ] Exact / semantic response caches & prompt-cache salt scope
- [ ] Observability traces, logs, error payloads, and user-feedback tables
- [ ] Evaluation datasets & fine-tuning training/checkpoint artifacts

## OpenLineage Canonical Event Types (`OpenLineage.json`)
- `BaseEvent`, `RunEvent` (start/complete/fail with `Run` + `RunFacet`), `DatasetEvent`, `JobEvent` (`Job` + `JobFacet`).
- Track `content_hash`, transform/pipeline version, embedding model version, and ACL snapshot facet on every ingestion run.

## Policy-as-Code (`OPA`/Rego) Default-Deny Baseline
- Start with `default allow := false`.
- Require explicit match on: `tenant_id`, allowed `data_class` for destination endpoint, approved `region`, and valid `purpose`.
- Log `policy_version` and decision reason on every evaluation for auditability.
