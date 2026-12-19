# Hybrid Search, RRF & Reranking Tuning Rubric

## Reciprocal Rank Fusion (RRF — Cormack et al.)
$$\text{RRF}(d) = \sum_{m \in M} \frac{w_m}{k + r_m(d)}$$
- `k = 60` is a strong default smoothing constant; tune `w_m` only after measuring labeled queries.
- Benefits: scale-invariant across unbounded BM25, SPLADE/sparse, and cosine/inner-product dense legs; zero training data required.

## Stage Sizing Guide (Interactive RAG, ~200–500 ms Budget)
| Stage | Typical Candidate Count | Purpose |
| :--- | :---: | :--- |
| Lexical (`BM25`/sparse) | Top 50–100 | Exact identifiers, error codes, legal terms, proper nouns |
| Dense (bi-encoder) | Top 50–100 | Paraphrases, conceptual similarity, multilingual queries |
| RRF Fusion + Dedup | Top 30–50 | Scale-free merge, remove overlapping chunk duplicates |
| Cross-Encoder Rerank | Top 5–10 | Deep joint `(query, passage)` precision ordering |

## OTel GenAI Retrieval Telemetry Envelope
Align emitted trace payload with `gen-ai-retrieval-documents.json`:
- Array of `RetrievalDocument` objects carrying `id` (string) and `score` (number) — keep full chunk text optional/redacted for PII-sensitive workloads.

## Common Query-Rewrite Triggers
- Anaphora/pronouns in multi-turn chat (`"what about the second one?"`)
- Multi-entity comparisons (`"compare plan A and plan B limits"`) → decompose into parallel sub-queries
- Acronyms or internal jargon → expand via curated domain glossary before embedding
