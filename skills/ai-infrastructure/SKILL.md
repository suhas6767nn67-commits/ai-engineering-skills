---
name: ai-infrastructure
description: >-
  Designs, deploys, scales, and load-balances self-hosted AI and LLM model
  serving infrastructure on containers and Kubernetes—including vLLM Production
  Stack, Gateway API Inference Extension, KServe, KubeRay, and NVIDIA Triton.
  Use when deploying GPU workloads, Helm charts, prefix-aware routers, or
  autoscaling clusters. Do NOT use for single-node prompt/KV tuning (use
  latency-optimization) or cloud API client code (use calling-llm-apis).
license: MIT
---

# AI Infrastructure

## When to Use
- Deploying self-hosted LLMs/embeddings/rerankers on Docker/Kubernetes (`vllm-project/production-stack`, `KServe`, `KubeRay`, `Triton`).
- Replacing dumb round-robin Kubernetes Services with **model-aware, prefix-aware, KV-cache-aware** inference routing (e.g., `gateway-api-inference-extension`).
- Sizing GPU VRAM, tensor parallelism, startup probes, cold-start mitigation, and custom autoscaling metrics (queue depth, KV-cache utilization—not bare CPU!).
- Separating interactive low-latency replica pools from offline batch GPU pools.

## When NOT to Use
- Optimizing single-engine caching algorithms (`sha256_cbor`, `cache_salt`) or prompt length — use `latency-optimization` instead.
- Implementing app-level LLM API client wrappers — use `calling-llm-apis` instead.
- Hardening OAuth/micro-VM code sandboxes — use `security` instead.

## Required Inputs
- Model sizes (parameter count + precision FP16/FP8/INT4), max context length, and peak KV-cache VRAM needs.
- GPU hardware SKUs, interconnect (NVLink/PCIe), and target replicas / availability zones.
- Traffic profile (interactive p95 SLO vs. batch jobs), multi-model / LoRA requirements, and cluster stack (K8s version, Helm, Gateway API).

## Step-by-Step Workflow
1. **Verify Self-Hosting ROI First:** Confirm traffic volume, privacy/air-gap needs, or latency/customization justifies operating GPUs vs. managed APIs. Model total cost including idle GPU headroom, on-call ops, and upgrades.
2. **Choose the Right Serving Control Plane:**
   - *LLM cluster stack:* `vllm-project/production-stack` (Helm chart with prefix-aware router, optional LMCache, Prometheus/Grafana dashboards).
   - *K8s native inference routing:* `kubernetes-sigs/gateway-api-inference-extension` (model/KV/queue-aware Envoy routing).
   - *Standardized K8s CRDs / mixed ML + LLM:* `KServe` (`InferenceService` / LLM CRDs) or `KubeRay` (`RayCluster`, `RayJob`, `RayService`).
   - *Multi-framework / TensorRT-LLM GPU density:* `NVIDIA Triton Inference Server` (pin release tags, e.g., `r26.11`).
3. **Replace Round-Robin Routing with Prefix-Aware Routing:** Standard K8s ClusterIP round-robin sprays identical prefixes across replicas and destroys KV-cache hit rates. Route by model ID, session/prefix hash, live queue depth, and KV-cache occupancy.
4. **Configure GPU-Aware Probes, Storage & Autoscaling:**
   - Set generous `startupProbe` timeouts for multi-GB weight downloads/CUDA graph capture so K8s doesn't crash-loop healthy cold pods.
   - Cache model weights on fast local NVMe/regional object cache with pinned digests.
   - Autoscale on **request queue depth, KV-cache usage %, or TTFT SLO**—never GPU utilization `0%` / CPU % alone.
5. **Isolate Pools & Pin Supply Chain:** Separate interactive serving GPUs from batch/fine-tuning/eval jobs. Pin container tags/digests, verify read-only configs, and enforce network policies restricting pod egress.
6. **Expose Engine Metrics to Observability:** Scrape engine metrics (waiting/running requests, KV-cache usage %, prefix hit rate, TTFT/TPOT histograms) into Prometheus/Grafana dashboards with capacity alerts.

## Quality Checks
- [ ] Kubernetes routing is prefix/model/queue-aware (not naive round-robin across replicas).
- [ ] Autoscaler triggers on queue depth / KV-cache utilization / TTFT—not CPU %.
- [ ] `startupProbe` accommodates worst-case model load + CUDA graph warmup without CrashLoopBackOff.
- [ ] Container images and model weights are pinned by immutable tag/revision/digest.
- [ ] Engine metrics (`kv_cache_usage`, `requests_waiting`, `prefix_hit_rate`, `TTFT`, `TPOT`) are scraped and dashboarded.

## Failure Guardrails
- **Round-Robin KV-Cache Thrashing:** Random load balancing across $N$ replicas cuts prefix cache hit rates by ~$1/N$ and spikes TTFT + GPU memory churn.
- **CPU-Based HPA on GPUs:** GPU pods sit at low CPU while completely saturated on VRAM/compute—CPU autoscaling never fires until requests time out.
- **Liveness Probe Restart Loop:** Tight liveness probes kill pods during long prefills or model loads, triggering cascading capacity collapse.
- **Unbounded Weight Pulls on Scale-Out:** Pulling 140 GB weights from a public hub on every autoscaled pod stalls recovery for 15+ minutes—pre-stage weights locally/in-region and pin revisions.

## Executable Verification
```bash
# Validate Helm chart / K8s manifests before cluster apply
helm template vllm vllm/vllm-stack -f values.yaml --debug > /dev/null
kubectl apply --dry-run=server -f manifests/
```
- **Pass criteria:** Helm/Kustomize templates render with zero schema errors, resource requests/limits specify exact GPU counts + memory, probes separate startup vs. readiness vs. liveness, and load test confirms prefix-aware cache hits stay high across replicas.

## References
- [Kubernetes LLM Serving Sizing, Routing & Probes Checklist](./references/infra-checklist.md)
