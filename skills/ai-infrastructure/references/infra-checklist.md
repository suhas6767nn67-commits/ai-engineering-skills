# Kubernetes LLM Serving Sizing, Routing & Probes Checklist

## Control-Plane Selection Guide
| Need | Strong Default |
| :--- | :--- |
| Fast multi-node vLLM cluster with Helm + router + observability | `vllm-project/production-stack` |
| Standard Kubernetes-native KV/queue-aware inference routing | `kubernetes-sigs/gateway-api-inference-extension` |
| Unified predictive + generative CRDs, scale-to-zero | `kserve/kserve` |
| Distributed Python data/training + Ray Serve zero-downtime rollouts | `kuberay-project/kuberay` |
| Multi-framework GPU serving (TensorRT, PyTorch, ONNX, Python) | `triton-inference-server/server` |

## VRAM Sizing Quick Rule
- Always reserve memory for **weights + CUDA/activation workspace + KV cache headroom** (long contexts scale KV cache linearly with concurrency × sequence length).
- Test exact `max_model_len` + target peak concurrent requests in staging—OOMs happen under simultaneous long prompts, not empty startup.

## Probe & Scaling Separation
- **`startupProbe`:** Long timeout covering weight load + compile/CUDA graph capture.
- **`readinessProbe`:** Lightweight `/health` or `/ready` removing overloaded/initializing pods from routing.
- **`livenessProbe`:** Generous failure threshold—never kill a slow-prefill GPU pod just because it's busy!
- **HPA / KEDA signal:** Queue depth (`requests_waiting`), KV-cache saturation %, or `TTFT p95`—never bare CPU.
