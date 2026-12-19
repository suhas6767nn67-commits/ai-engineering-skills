---
name: data-pipelines
description: >-
  Builds ingestion, layout-aware document parsing, OCR, cleaning, chunking,
  deduplication, and metadata enrichment pipelines for unstructured AI data
  (PDFs, Office docs, HTML, images) before indexing. Use when designing or
  debugging LLM data ingestion/ETL pipelines (Docling, Unstructured, Ray Data).
  Do NOT use for vector index tuning (use vector-databases), online hybrid
  search/reranking (use retrieval-engineering), or PII/lineage policies (use
  data-governance).
license: MIT
---

# Data Pipelines

## When to Use
- Parsing complex PDFs, multi-column layouts, tables, formulas, HTML, or Office documents into structured representations.
- Designing chunking strategies that preserve headings, tables, reading order, and document provenance.
- Scaling document ingestion, embedding generation, and incremental syncs across large file corpora (e.g., Ray Data).
- Fixing garbage-in/garbage-out failures caused by broken OCR, duplicated files, or stale deleted records.

## When NOT to Use
- Tuning HNSW/IVF/quantization or choosing a vector store — use `vector-databases` instead.
- Implementing query-time BM25 + dense fusion or cross-encoder reranking — use `retrieval-engineering` instead.
- Defining PII redaction, retention schedules, or OpenLineage audit contracts — use `data-governance` instead.

## Required Inputs
- Source formats, connectors, corpus volume, and update cadence (batch vs. incremental CDC/webhook).
- Structural complexity (plain Markdown vs. scanned PDFs, embedded tables, figures, formulas).
- Required chunk metadata (`doc_id`, `source_uri`, `section_path`, `page_num`, `updated_at`, `acl_groups`, `content_hash`).
- Compute envelope (CPU-only lightweight parsing vs. GPU OCR/VLM layout models).

## Step-by-Step Workflow
1. **Parse Layout Before Chunking:** Convert raw binary files into a lossless structured intermediate representation (e.g., Docling `DoclingDocument` or Unstructured semantic elements: `Title`, `NarrativeText`, `Table`, `Image`). Never run blind fixed-character slicing across raw PDF text dumps.
2. **Normalize, Clean & Deduplicate:** Strip boilerplate headers/footers/nav chrome, normalize Unicode and whitespace, keep tables intact (Markdown/HTML representation with caption + column headers), and deduplicate by canonical `content_hash` (exact) and near-duplicate hashing.
3. **Chunk Along Semantic Boundaries:** Split by document hierarchy (`H1/H2/H3`), keeping section titles prepended to every child chunk. Tune chunk size/overlap to match downstream embedding context limits and query granularity.
4. **Enrich Mandatory Metadata & ACLs:** Attach immutable `doc_id`, deterministic `chunk_id` (hash of `doc_id` + version/offset), `updated_at`, source URL, and **access-control tags** (`tenant_id`, `acl_groups`) at ingestion time—never retrofit ACLs after indexing.
5. **Make Ingestion Idempotent & Handle Deletions:** Upsert by deterministic `chunk_id`, skip unchanged documents via `content_hash`, and propagate deletes/tombstones cleanly so revoked or deleted documents vanish from the index.
6. **Distribute Heavy Batches Explicitly:** For large corpora, decouple parsing (CPU/GPU workers, e.g., Ray Data `map_batches`) from embedding calls with bounded concurrency and dead-letter queues for corrupt files.

## Quality Checks
- [ ] Parsed tables retain headers and row-column integrity (spot-checked on real multi-page PDFs).
- [ ] Every chunk carries `doc_id`, `chunk_id`, `source_uri`, `section_path`, `updated_at`, and `acl_groups`.
- [ ] Re-running ingestion on unchanged inputs produces zero duplicate chunks.
- [ ] Deleting a source document removes all corresponding chunks from the target store.
- [ ] Corrupt or password-protected files land in a dead-letter queue instead of crashing the batch.

## Failure Guardrails
- **Blind Fixed-Width Chunking:** Splitting mid-table or mid-code-block destroys semantic retrieval—preserve atomic units or emit parent-child links.
- **Ghost / Stale Chunks:** Upserting new document versions without deleting orphaned chunks from shorter revisions leaves conflicting stale facts forever.
- **Missing ACL Propagation:** Indexing documents without source permissions leaks restricted data during multi-tenant retrieval.
- **Unbounded Memory / OOM on Huge PDFs:** Process documents lazily/streamed with per-file timeouts and memory caps; separate Remote lightweight parsing from Local heavy GPU/OCR paths.

## Executable Verification
```bash
# Run pipeline unit/fixture tests covering table extraction, dedup, and deletion sync
pytest tests/test_ingestion_pipeline.py -v
```
- **Pass criteria:** Fixture corpus parses with intact table headers, second run creates `0` duplicate chunk IDs, deleted fixture yields `0` remaining chunks, and malformed PDF routes cleanly to dead-letter log.

## References
- [Document Parsing, Chunking & Sync Checklist](./references/ingestion-checklist.md)
