---
name: rag-basics
description: >-
  Stands up a clean, grounded baseline Retrieval-Augmented Generation (RAG)
  pipeline—embed, store, retrieve, ground prompt, and emit verifiable
  citations—for initial document Q&A prototypes and MVPs. Use when building a
  first end-to-end RAG flow from scratch. Do NOT use for advanced hybrid
  search/RRF/reranking (use retrieval-engineering), document layout/OCR ETL
  (use data-pipelines), or RAG evaluation suites (use model-evaluation).
license: MIT
---

# RAG Basics

## When to Use
- Building an initial end-to-end document Q&A feature ("answer grounded in our docs with citations").
- Wiring together chunk retrieval, context assembly, grounded prompting, and citation formatting for the first time.
- Verifying whether retrieval (not model size) is the root cause of hallucinations on a doc corpus.

## When NOT to Use
- Fixing missed acronyms/exact IDs, tuning hybrid BM25+dense fusion, RRF, or cross-encoder reranking — use `retrieval-engineering` instead.
- Solving messy PDFs, tables, OCR, or large-scale incremental ETL — use `data-pipelines` instead.
- Measuring faithfulness, context precision, and recall systematically — use `model-evaluation` instead.
- Managing multi-turn memory and dynamic window compaction — use `context-engineering` instead.

## Required Inputs
- Target document corpus and clear ground-truth Q&A examples (minimum 15–20 real questions).
- Chosen embedding model, vector store, and generation LLM.
- Citation UX requirement (inline `[doc_id#section]` links, exact quotes, or source list).
- Abstention rule when no retrieved chunk supports an answer.

## Step-by-Step Workflow
1. **Build the Simplest Working Vertical Slice:** Ingest a clean small subset of real docs, embed with one pinned embedding model, store chunks with `doc_id` + `source_uri` + `section_path`, and retrieve `top_k` (start `k=5–10`).
2. **Isolate Retrieval from Generation:** Log and inspect the exact retrieved chunks for every test question *before* judging the LLM's final wording. If the answer isn't in `top_k`, fix chunking/retrieval—do not tweak generation prompts.
3. **Ground the Generation Prompt Strictly:** Wrap retrieved passages in numbered delimiters (e.g., `<source id="1" uri="...">...</source>`) marked as untrusted data. Instruct the model to answer *only* from supplied sources, cite source IDs verbatim, and explicitly return `"I don't have enough information in the provided sources"` when unsupported.
4. **Emit Verifiable Citations:** Map emitted citation IDs deterministically back to real `source_uri` metadata in application code—drop or flag fabricated citation IDs that don't exist in the retrieved set.
5. **Prepend Minimal Context (Contextual Retrieval Pattern):** When chunks lose meaning out of context (e.g., *"Revenue rose 3%"* without company/year), prepend document title + section breadcrumb (or a short contextual header) before embedding.
6. **Baseline & Hand Off to Production Layers:** Record baseline hit-rate on your 15–20 questions. Promote to `data-pipelines`, `retrieval-engineering`, and `model-evaluation` once real user traffic exposes failure modes.

## Quality Checks
- [ ] Every retrieved chunk carries traceable `doc_id`, `source_uri`, and `section_path`.
- [ ] Retrieved passages are delimited as untrusted data (blocks basic indirect prompt injection).
- [ ] Application code validates that every returned citation ID exists in the retrieved set.
- [ ] Out-of-corpus test questions trigger explicit abstention instead of fabricated answers.
- [ ] Retrieval hits (`top_k` chunks) are logged separately from the final LLM response for debugging.

## Failure Guardrails
- **Tuning Prompts to Fix Retrieval Failure:** If the right chunk wasn't retrieved, stronger prompt wording only produces more confident hallucinations.
- **Fabricated Citations:** Never render raw LLM-generated URLs or doc titles without verifying them against retrieved metadata IDs.
- **Dumping Entire Docs Unfiltered:** Over-stuffing `top_k=50` lowers accuracy via context distraction and drives token spend up—inspect whether the right chunk is already in top 5–10.
- **Skipping ACL Checks:** Even in an MVP, filter by user/tenant scope before returning retrieved chunks into the prompt.

## Executable Verification
```bash
# Run end-to-end RAG smoke test checking retrieval hit, valid citations, and abstention
pytest tests/test_rag_baseline.py -v
```
- **Pass criteria:** In-corpus questions return expected source ID in `top_k` and cite only retrieved IDs; out-of-corpus questions return the abstention response with zero fabricated URLs.

## References
- [Baseline RAG Debugging & Contextual Header Checklist](./references/rag-baseline-checklist.md)
