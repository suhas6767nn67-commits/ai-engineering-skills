# Fine-Tuning (LoRA / QLoRA / SFT) Readiness Checklist

## Decision Gate: Prompt vs. RAG vs. Fine-Tune
| Goal | Best First Move |
| :--- | :--- |
| Add new or changing facts | RAG (`retrieval-engineering`) |
| Fix task clarity / edge cases quickly | Prompt + few-shot (`prompt-engineering`) |
| Enforce strict output schema | Constrained decoding (`structured-outputs`) |
| Compress huge 2K-token instructions into cheap small model | SFT/LoRA distillation (`fine-tuning-models`) |
| Match nuanced domain style / preference | SFT followed by DPO (`fine-tuning-models`) |

## Dataset Format Checks (TRL `SFTTrainer` / Axolotl)
- Verify whether dataset uses **standard language modeling** (`text`) or **conversational format** (`messages`: `[{"role":"user","content":...},{"role":"assistant","content":...}]`).
- Check token-length distribution (`p50`, `p95`, `p99`, `max`): truncating examples silently cuts off the assistant's closing JSON brace or EOS token.
- Balance class/intent distribution; log exact counts per category.

## Common Adapter Pitfalls
- **Targeting wrong modules:** Inspect model layer names instead of blindly hardcoding `["q_proj","v_proj"]` across differing architectures.
- **Forgetting `merge_and_unload()`** when benchmarking merged latency (or forgetting adapter ID routing when serving multi-LoRA on vLLM).
- **Skipping refusal/safety checks:** SFT on narrow datasets frequently weakens base-model refusal behavior—always re-run a safety subset post-training.
