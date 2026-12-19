# TTFT vs. TPOT Diagnostic & Prefix Caching Checklist

## Bottleneck → Lever Map
| Dominant Latency Component | Primary Levers |
| :--- | :--- |
| High **non-LLM time** (retrieval/rerank/tools) | Parallelize lexical+dense+tools, cap rerank candidates, cache hot embeddings |
| High **queue time** | Autoscaling, concurrency admission control, separate interactive vs. batch queues |
| High **TTFT (prefill)** | Prefix/prompt caching, shorten system/tool/RAG tokens, prefix-aware routing, FlashAttention |
| High **TPOT / decode** | Cap/trim output tokens, smaller model, quantization (eval-verified), speculative decoding (low/mid concurrency) |

## vLLM Automatic Prefix Caching (APC) Production Settings
- **Hash algorithm:** `--prefix-caching-hash-algo sha256_cbor` (deterministic, cross-language CBOR, collision-resistant). Avoid `xxhash` in security-sensitive multi-tenant environments.
- **Tenant isolation:** Include `cache_salt` per trust boundary (injected into block 0 hash) to prevent cache-timing probes.
- **Full blocks only:** Only complete blocks enter the cache; keep shared prefixes aligned cleanly and free of dynamic leading headers.
- **Reverse-order free queue:** Leaf blocks evict before prefix blocks—keep hot shared instructions first for maximum reuse.
