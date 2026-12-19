# Vector DB Tuning, Quantization & Migration Checklist

## Selection Heuristics
| Condition | Best Default |
| :--- | :--- |
| Already on Postgres, need ACID ACL joins, moderate scale | `pgvector` (`halfvec`/HNSW, v1.0+ features) |
| High-QPS filtered ANN, native sparse+dense hybrid, Rust efficiency | Qdrant |
| Massive multi-phase ML ranking & lexical+dense fusion platform | Vespa (`retrieval-engineering`) |

## HNSW Baseline Tuning Rules
- **`M` (edges per node):** Start `16` (typical range `8–64`). Higher `M` improves recall at higher RAM/build cost.
- **`ef_construction`:** Start `100–200` (build-time only; higher improves graph quality without hurting query RAM).
- **`ef_search` (query-time):** Tune dynamically per endpoint until `recall@k` vs. exact brute-force hits target while respecting p95 latency.
- **Quantization:** Evaluate `float16`/`halfvec` or `int8` scalar quantization with optional full-precision rescoring on top candidates before adding RAM.

## Zero-Downtime Embedding Model Migration
1. Create `index_v2` with new model ID & dimension.
2. Backfill from source-of-truth corpus (never re-embed old chunk text without checking freshness).
3. Dual-write live updates to both `index_v1` and `index_v2`.
4. Run offline retrieval eval comparing `recall@k` / `MRR` on golden queries.
5. Flip read alias atomically; keep `index_v1` warm for instant rollback during soak window; then decommission.
