---
name: latency-optimization
description: >-
  Reduces LLM inference and application latency by optimizing prefill (TTFT)
  and decode (TPOT) separately—using automatic prefix caching (with safe
  sha256_cbor hashing and cache_salt isolation), FlashAttention, PagedAttention,
  speculative decoding, streaming, and parallel execution. Use when profiling
  or accelerating slow AI endpoints. Do NOT use for cost-only token budgets (use
  cost-optimization) or Kubernetes cluster autoscaling (use ai-infrastructure).
license: MIT
---

# Latency Optimization

## When to Use
- Diagnosing slow p50/p95/p99 responses by splitting **TTFT (prefill)**, **TPOT (decode)**, **queue time**, and **non-LLM tool/RAG overhead**.
- Enabling and hardening prefix caching (provider prompt caching, vLLM APC, SGLang RadixAttention).
- Evaluating continuous batching, quantization, FlashAttention, speculative decoding, or parallel fan-out.
- Tuning output length, streaming UX, and concurrent independent sub-calls.

## When NOT to Use
- Reducing spend via batch APIs, semantic caching, or model cascades — use `cost-optimization` instead.
- Deploying Helm stacks, GPU node autoscaling, or K8s inference gateways — use `ai-infrastructure` instead.
- Debugging HTTP retry/timeout cascading storms — use `reliability-engineering` instead.

## Required Inputs
- Measured stage breakdown: `auth/rails`, `retrieval/tools`, `queue_wait`, `TTFT` (prefill), `TPOT × output_tokens` (decode).
- Target SLO (`TTFT p95`, `TPOT p95`, end-to-end `p95` at expected concurrency).
- Serving stack (hosted API vs. self-hosted vLLM/SGLang/Triton) and multi-tenancy isolation rules.

## Step-by-Step Workflow
1. **Profile Every Stage Before Tuning:** Never optimize blindly. Decompose total latency into non-LLM hops (retrieval, rerank, DB, guardrails), queue delay, prefill (`TTFT`), and decode (`TPOT × tokens`). Fix the dominant bottleneck first.
2. **Eliminate Redundant Prefill via Safe Prefix Caching:**
   - Place static system instructions, tool schemas, and shared documents byte-identically at the front of the prompt (never put timestamps/UUIDs before shared blocks).
   - On **vLLM APC**, prefer `--prefix-caching-hash-algo sha256_cbor` for deterministic cross-environment hashes (avoid non-cryptographic `xxhash` or fragile `pickle` in multi-tenant environments).
   - Pass per-tenant/per-trust-group **`cache_salt`** to block cross-tenant timing side-channel leaks.
3. **Shrink Decode Cost (Often the Largest Real-Time Delay):** Cut verbose boilerplate output, avoid unnecessary chain-of-thought on simple tasks, stream tokens immediately to cut *perceived* latency, and switch simple subtasks to smaller models or distilled weights.
4. **Parallelize Independent Work:** Execute independent RAG legs (lexical + dense), independent tool reads, and independent guardrails concurrently—never serialize them inside sequential awaits.
5. **Apply Engine-Level Accelerators (Self-Hosted):** Enable PagedAttention / continuous batching, FlashAttention kernels, FP8/INT8 quantization (validated on evals!), and **speculative decoding** when decode is memory-bandwidth bound with low-to-moderate batch concurrency.
6. **Re-Benchmark Under Realistic Concurrency:** Load-test at target QPS + prompt-length distribution (not single sequential curls!). Watch tail latency (`p95`/`p99`) and KV-cache eviction/hit rate—not just averages.

## Quality Checks
- [ ] Baseline and post-change `TTFT`, `TPOT`, `queue_time`, and end-to-end `p95` are measured under realistic concurrency.
- [ ] Static prompt prefixes stay byte-identical across turns to maximize prefix cache hit rate.
- [ ] Multi-tenant self-hosted prefix caching uses `sha256_cbor` (or cryptographic hash) and `cache_salt` isolation.
- [ ] Independent retrieval/tool/guardrail calls run in parallel with bounded timeouts.
- [ ] Quality eval suite confirms quantization/speculative/model-size changes caused no unacceptable regression.

## Failure Guardrails
- **Cross-Tenant Timing Side-Channel:** Sharing unsalted prefix KV blocks across untrusted tenants lets attackers probe whether another tenant cached sensitive content via latency differences—always isolate with `cache_salt`.
- **Single-Request Benchmark Lie:** Measuring `TTFT` with concurrency=1 hides batching queue explosions that destroy `p95` under production load.
- **Unreproducible Pickle Cache Keys:** Using default Python pickle hashing breaks cache determinism across Python/vLLM upgrades—prefer `sha256_cbor`.
- **Blindly Turning On Speculative Decoding at High Batch Size:** Speculative decoding accelerates *low-concurrency decode* but can hurt throughput when GPUs are already compute-saturated.

## Executable Verification
```bash
# Benchmark serving latency breakdown (TTFT, TPOT, p95, throughput) under realistic load
# Example using vLLM benchmark client or project load script:
python scripts/bench_latency.py --concurrency 16 --requests 200 --warm-prefix
```
- **Pass criteria:** Warm-prefix run measurably reduces `TTFT p95` vs. cold baseline, `cache_salt` A vs. B shows isolation, and end-to-end `p95` meets SLO at target concurrency without elevated error/timeout rate.

## References
- [TTFT vs. TPOT Diagnostic & vLLM Prefix Caching Security Checklist](./references/latency-checklist.md)
- [Concurrent Latency Benchmark (stdlib)](./scripts/bench_latency.py)
