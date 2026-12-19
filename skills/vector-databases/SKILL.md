---
name: vector-databases
description: >-
  Selects, provisions, schemas, indexes (HNSW, IVF, quantization), migrates, and
  tunes vector databases such as pgvector and Qdrant. Use when choosing a
  vector store, tuning ANN parameters (M, ef_construction, ef_search), sizing
  memory/disk, or designing zero-downtime embedding migrations. Do NOT use for
  document parsing/chunking (use data-pipelines) or hybrid search ranking logic
  (use retrieval-engineering).
license: MIT
---

# Vector Databases

## When to Use
- Choosing between relational vector extensions (`pgvector`) and dedicated ANN engines (e.g., Qdrant, Vespa, Weaviate).
- Designing collection/table schemas, payload indexes, distance metrics, and multi-tenant partitioning.
- Tuning HNSW/IVF/quantization parameters to balance recall@k, p95 latency, and RAM footprint.
- Planning zero-downtime migrations when switching embedding models or dimensions.

## When NOT to Use
- Parsing, cleaning, or chunking raw documents — use `data-pipelines` instead.
- Implementing query-time hybrid BM25 + dense fusion or cross-encoder reranking — use `retrieval-engineering` instead.
- Building a first minimal RAG loop end-to-end — use `rag-basics` instead.

## Required Inputs
- Vector count (current + 12-month projection), embedding dimension, and distance metric (`cosine`, `dot`, `L2`).
- Filtering selectivity (`tenant_id`, `acl_groups`, `updated_at`, category enums) and QPS / p95 latency SLO.
- Write pattern (batch backfill vs. continuous streaming upserts/deletes) and transactional consistency needs.
- Infrastructure constraints (existing Postgres cluster vs. standalone Rust/distributed cluster).

## Step-by-Step Workflow
1. **Default Simple Before Specialized:** Start with Postgres + `pgvector` when you already run Postgres and need ACID joins with users/ACLs/business tables. Move to a dedicated ANN engine (e.g., Qdrant) when filtered throughput, sparse+dense native storage, or cluster sharding exceeds single-node Postgres comfort.
2. **Lock Distance Metric & Normalization:** Match index operator/metric exactly to the embedding model's training objective (e.g., cosine `<=>` or inner product `<#>` for unit-normalized vectors). Never mix vectors from two different models in one index.
3. **Index Filter Columns Explicitly:** Create B-tree/payload keyword indexes on every field used in `WHERE`/filter predicates (`tenant_id`, `acl_groups`, `doc_type`, `updated_at`) so selective pre-filtering stays fast and doesn't collapse recall.
4. **Tune HNSW Deliberately:** Set `M` (graph degree), `ef_construction` (build quality), and query-time `ef_search`/`ef` empirically against a ground-truth exact-KNN baseline—not guessed defaults. Consider scalar/binary quantization (`int8`/`halfvec`/PQ) when RAM becomes the cost driver.
5. **Design Safe Multi-Tenancy:** Use logical tenant filtering with dedicated payload indexes for thousands of small tenants; isolate massive noisy-neighbor tenants into dedicated shards/collections/partitions.
6. **Plan Zero-Downtime Embedding Migrations:** Version collections/columns by embedding model + dimension (e.g., `chunks_v2_bge_m3`), dual-write or backfill asynchronously, run side-by-side recall evals, then atomically swap the alias/view before dropping the old index.

## Quality Checks
- [ ] Embedding model ID + version + dimension are recorded explicitly on the collection/table metadata.
- [ ] All filter columns (`tenant_id`, `acl_groups`, timestamps) have explicit scalar/payload indexes.
- [ ] Recall@10 vs. exact brute-force baseline is measured under realistic selective filters.
- [ ] Memory footprint (vectors + HNSW graph + quantization + headroom) is sized with ≥ 30% safety margin.
- [ ] Backup/snapshot restore and embedding-model migration procedures are documented and tested.

## Failure Guardrails
- **Silent Model Mixing:** Upserting vectors from a newly upgraded embedding model into an old index silently destroys retrieval relevance—always version collections by model ID.
- **Post-Filter Recall Collapse:** Filtering *after* ANN top-k returns fewer than `k` (or zero) results on selective tenant queries—use filter-aware HNSW traversal / pre-filtering with indexed payloads.
- **HNSW Build/RAM Blow-Up:** Uncompressed float32 vectors + high `M` quickly OOM nodes; test `halfvec`/scalar quantization + oversampling/rescoring before scaling hardware vertically.
- **Missing VACUUM/Compaction:** Heavy update/delete churn degrades search latency and recall in both `pgvector` and dedicated engines if compaction/maintenance is ignored.

## Executable Verification
```sql
-- pgvector example: confirm index usage and filtered query plan (no sequential scan surprise)
EXPLAIN ANALYZE
SELECT id FROM chunks
WHERE tenant_id = 'tenant_a'
ORDER BY embedding <=> '[0.01, ...]'::vector
LIMIT 10;
```
- **Pass criteria:** Query plan uses expected HNSW/payload index, filtered recall@10 meets target (typically ≥ 0.90–0.95 vs. exact KNN), and p95 latency stays inside SLO under concurrent load.

## References
- [HNSW Tuning, Quantization & Migration Checklist](./references/vector-db-checklist.md)
