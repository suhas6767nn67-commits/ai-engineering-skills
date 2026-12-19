---
name: retrieval-engineering
description: >-
  Upgrades search and RAG retrieval quality using hybrid lexical+dense search,
  Reciprocal Rank Fusion (RRF), ACL and metadata pre-filtering, query
  rewriting/expansion, multi-stage cross-encoder reranking, and retrieval
  telemetry. Use when optimizing recall, MRR, NDCG, or exact-match/semantic
  trade-offs. Do NOT use for raw doc parsing (use data-pipelines), vector DB
  ops/sizing (use vector-databases), or first-pass MVP RAG (use rag-basics).
license: MIT
---

# Retrieval Engineering

## When to Use
- Dense-only RAG misses exact product IDs, error codes, legal clauses, acronyms, or names.
- Designing multi-stage retrieval pipelines (recall → fuse → filter → rerank → diversify/dedup).
- Implementing hybrid search (`BM25`/sparse + dense vectors) fused via RRF or learned weights.
- Adding query rewriting, decomposition, multi-vector/HyDE strategies, or cross-encoder reranking (e.g., BGE reranker, Vespa multi-phase ranking).

## When NOT to Use
- Parsing PDFs, OCR, or batch document ETL — use `data-pipelines` instead.
- Provisioning or migrating HNSW/IVF storage clusters — use `vector-databases` instead.
- Setting up an initial naive baseline RAG app — use `rag-basics` instead.
- Building full end-to-end eval frameworks — use `model-evaluation` instead.

## Required Inputs
- Golden query evaluation set (ideally ≥ 50 real queries with labeled relevant `doc_id`s, including exact-term, conceptual, and filtered queries).
- Available retrieval legs (lexical `BM25`/sparse index, dense vector index, structured SQL/graph fields).
- Mandatory security filters (`tenant_id`, `acl_groups`, freshness window) and online latency budget (p95 ms).

## Step-by-Step Workflow
1. **Benchmark Single-Leg Baselines First:** Measure `recall@20`, `MRR@10`, and `NDCG@10` separately for lexical-only (`BM25`/sparse) and dense-only on your golden query set so every added stage proves lift.
2. **Apply Hard Security & Metadata Pre-Filters:** Enforce `tenant_id`, `acl_groups`, and required temporal/status filters inside *every* retrieval leg *before* fusion or reranking—never filter out unauthorized docs post-rerank.
3. **Run Parallel Hybrid Recall + Rank Fusion:** Query lexical and dense legs concurrently for broader candidate pools (e.g., top `30–100` each). Fuse incompatible score scales with **Reciprocal Rank Fusion (RRF)**: $\sum 1 / (k + r_i)$ (default $k = 60$) instead of naively summing raw BM25 and cosine scores.
4. **Add Cross-Encoder Reranking on Top Candidates:** Pass top `25–100` fused candidates through a cross-encoder reranker (e.g., BGE reranker / Vespa second-phase ranker) to jointly score `(query, chunk)` pairs and keep top `5–10`. Deduplicate near-identical overlapping chunks from the same document.
5. **Apply Query Transforms Selectively:** Use lightweight query rewriting for conversational follow-ups ("what about its pricing?") or decomposition for multi-hop questions. Measure added TTFT cost—skip HyDE/LLM expansion on latency-critical simple lookups.
6. **Instrument Retrieval Telemetry & Score Thresholds:** Emit normalized `RetrievalDocument` telemetry (`id`, `score`) matching OTel GenAI conventions (`gen-ai-retrieval-documents.json`) and calibrate a minimum rerank score cutoff to support clean abstention.

## Quality Checks
- [ ] Hybrid + rerank pipeline measurably beats both lexical-only and dense-only baselines on the golden set.
- [ ] Hard ACL/tenant pre-filters are enforced on *every* recall leg prior to fusion.
- [ ] Score fusion uses rank-based (RRF) or calibrated normalization—never raw `BM25 + cosine`.
- [ ] Near-duplicate/adjacent chunks are deduplicated or collapsed to parent context before hitting the LLM.
- [ ] Per-stage latency (`lexical`, `dense`, `fusion`, `rerank`) is measured and stays inside p95 budget.

## Failure Guardrails
- **Naive Score Summation:** Adding unbounded BM25 scores to `[0,1]` cosine scores lets lexical outliers dominate silently.
- **Post-Rerank ACL Filtering:** Filtering unauthorized docs after `top_k` leaks count/timing signals and starves authorized results.
- **Reranking Without Latency Budget:** Running large cross-encoders over 500 candidates kills TTFT—cap candidate count (`25–100`) and batch on GPU/ONNX.
- **Stale Conversational Queries:** Passing bare follow-up pronouns ("does *it* support SSO?") directly to search ruins recall—rewrite using minimal conversation context first.

## Executable Verification
```bash
# Run offline retrieval ablation comparing dense-only vs lexical-only vs hybrid+RRF+rerank
python scripts/eval_retrieval.py --queries data/golden_queries.jsonl --modes dense,lexical,hybrid_rrf,hybrid_rerank
```
- **Pass criteria:** Hybrid+RRF beats single-leg baselines on `recall@20`; reranker improves `MRR@10`/`NDCG@10` while keeping total retrieval p95 inside budget; unauthorized tenant docs return `0` hits across all modes.

## References
- [Hybrid Search, RRF & Reranking Tuning Rubric](./references/retrieval-rubric.md)
- [Offline Retrieval Evaluator (stdlib)](./scripts/eval_retrieval.py)
