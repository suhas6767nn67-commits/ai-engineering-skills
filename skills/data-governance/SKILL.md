---
name: data-governance
description: >-
  Enforces PII detection and redaction, data retention/deletion, source-to-prompt
  lineage (OpenLineage), policy-as-code authorization (OPA/Rego), and audit
  trails across AI pipelines and RAG stores. Use when designing privacy,
  compliance, data classification, or auditability controls for AI systems. Do
  NOT use for document OCR/chunking ETL (use data-pipelines) or application
  auth/sandbox/supply-chain hardening (use security).
license: MIT
---

# Data Governance

## When to Use
- Detecting, redacting, or pseudonymizing PII/sensitive fields before external LLM API egress or indexing (e.g., Presidio).
- Defining data retention TTLs, right-to-erasure propagation across vector stores, caches, and traces.
- Instrumenting dataset/job/run lineage events using the canonical `OpenLineage` JSON schema.
- Writing policy-as-code authorization checks (e.g., `OPA`/Rego) controlling which tenants, regions, or models may access classified data.

## When NOT to Use
- Building PDF parsing, chunking, or connector sync logic — use `data-pipelines` instead.
- Implementing OAuth 2.1, micro-VM sandboxes, secret rotation, or supply-chain scans — use `security` instead.
- Configuring generic observability spans/token dashboards — use `observability` instead.

## Required Inputs
- Data classification tiers (e.g., `public`, `internal`, `confidential`, `restricted/PII`) and jurisdictional rules (GDPR/HIPAA/SOC 2/EU AI Act applicability).
- Every persistence hop: raw store, parsed chunks, vector index, semantic/prefix cache, traces/logs, eval datasets, fine-tuning corpora.
- Vendor data-processing agreements (zero-data-retention / no-training flags) per model provider.

## Step-by-Step Workflow
1. **Map the Complete AI Data Map:** Inventory every hop where user or document text lands—don't forget LLM trace logs, error dumps, eval fixtures, and semantic caches, which routinely leak PII even when the vector DB is clean.
2. **Classify & Gate Model Egress with Policy-as-Code:** Encode access rules declaratively (e.g., `OPA`/Rego) evaluating `(subject, tenant, data_class, destination_model, region, purpose)` before every retrieval read, tool call, and external LLM request.
3. **Redact / Anonymize Before External Egress:** Run deterministic + NER-based PII detection (e.g., Presidio under `data-privacy-stack/presidio`) prior to embedding, sending to third-party APIs, or exporting telemetry. Use reversible tokenization only inside trusted boundaries when the workflow truly requires re-identification.
4. **Emit Immutable Lineage Events:** Publish `OpenLineage` `RunEvent`, `DatasetEvent`, and `JobEvent` records linking source document versions → pipeline transforms → vector index version → prompt/model run IDs so every answer is auditable.
5. **Implement Cascading Retention & Right-to-Erasure:** Attach TTLs and deletion tags to raw docs, chunks, embeddings, memories, caches, and logs. Test a single deletion request end-to-end across *every* store.
6. **Maintain Tamper-Evident Audit Logs:** Log *who* accessed *what* document/model, policy decision (`allow`/`deny`), policy version, and timestamp—storing redacted hashes rather than raw secrets/PII.

## Quality Checks
- [ ] All AI data hops (including traces, caches, eval sets, fine-tune logs) are inventoried and classified.
- [ ] PII detection/redaction runs *before* external API egress and telemetry export.
- [ ] Policy-as-code (`OPA`/Rego) gates deny cross-tenant or disallowed-region/model egress by default.
- [ ] Lineage events validate cleanly against `OpenLineage.json` (`RunEvent`/`DatasetEvent`/`JobEvent`).
- [ ] End-to-end deletion removes a test user's records from vector DB, memory store, and cache.

## Failure Guardrails
- **Unredacted Trace & Eval Leaks:** Sending clean prompts to prod while logging raw unredacted SSNs/emails in observability dashboards or copying prod tickets into Git eval fixtures.
- **Orphaned Vector / Cache Copies:** Deleting a row in Postgres while leaving its embedding in Qdrant and its cached reply in Redis/GPTCache violates erasure obligations.
- **Blind Third-Party Training Opt-In:** Verify contractual zero-retention/no-training guarantees before routing confidential data to any external endpoint.
- **Regex-Only PII False Negatives:** Regex misses contextual names/addresses/medical terms; combine pattern recognizers with NER + policy deny defaults—and note automated PII redaction reduces risk rather than guaranteeing 100% perfection.

## Executable Verification
```bash
# Validate OPA/Rego policies and unit tests
opa test policies/ -v
# Validate emitted lineage JSON against OpenLineage spec + run PII redaction fixture test
pytest tests/test_data_governance.py -v
```
- **Pass criteria:** `opa test` passes all allow/deny policy cases (including cross-tenant & restricted-class deny); seeded PII fixture is redacted prior to mock vendor egress; lineage JSON validates against `OpenLineage.json`.

## References
- [AI Data Map, OpenLineage & PII Governance Checklist](./references/governance-checklist.md)
- [Default-Deny OPA/Rego AI Egress Policy](./assets/egress_policy.rego)
