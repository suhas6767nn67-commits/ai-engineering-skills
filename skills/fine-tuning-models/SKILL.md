---
name: fine-tuning-models
description: >-
  Guides dataset curation, SFT/DPO formatting, and parameter-efficient
  fine-tuning (LoRA/QLoRA) using PEFT, TRL, or Axolotl when prompting and
  retrieval fall short on format, style, or latency. Use when planning,
  configuring, or validating model fine-tuning runs. Do NOT use for knowledge
  injection of frequently changing facts (use rag-basics or
  retrieval-engineering) or prompt optimization (use prompt-engineering).
license: MIT
---

# Fine-Tuning Models

## When to Use
- Enforcing domain-specific tone, terse structured formats, or specialized reasoning style across high volume.
- Distilling a frontier model's behavior into a smaller, cheaper, lower-latency open-weight model.
- Setting up LoRA/QLoRA supervised fine-tuning (SFT) or preference optimization (DPO) jobs.
- Auditing training datasets, chat templates, and adapter merge/serving pipelines.

## When NOT to Use
- Teaching volatile, frequently updated facts (pricing, policies, internal docs) — use `rag-basics` / `retrieval-engineering` instead.
- Iterating on instructions or few-shot examples before establishing a baseline — use `prompt-engineering` instead.
- Designing the benchmark rubric itself — use `model-evaluation` instead.

## Required Inputs
- Base model ID, license terms, and serving VRAM/latency budget.
- Proof that prompt engineering + retrieval hit a measured ceiling (baseline eval score).
- Dataset format (standard LM vs. conversational messages), sample count, train/val/test split, and PII/licensing sign-off.
- Training compute constraints (single GPU QLoRA vs. multi-GPU FSDP/DeepSpeed).

## Step-by-Step Workflow
1. **Run the Should-You-Fine-Tune Gate:** Confirm a strong baseline score exists with prompting + few-shots (and RAG if knowledge-dependent). Only fine-tune when gains justify training, eval, and serving maintenance.
2. **Curate & Audit the Dataset:** Deduplicate examples, remove PII/boilerplate, verify zero train/test leakage, and enforce exact chat-template formatting matching inference (special tokens, assistant-only loss masking, EOS token).
3. **Start with Parameter-Efficient Adapters (LoRA/QLoRA):** Configure `LoraConfig` (`r`, `lora_alpha`, `target_modules` on linear attention/MLP layers, `lora_dropout`) before attempting full fine-tuning.
4. **Configure Trainer & Reproducibility:** Use declarative configs (e.g., TRL `SFTTrainer` or Axolotl YAML). Pin seed, base model revision SHA, dataset hash, learning rate, cosine schedule, gradient checkpointing, and eval interval.
5. **Run Adapter Healthcheck & Regression Eval:** Confirm loss converges cleanly without overfitting, verify adapter weights actually updated and merge cleanly, and evaluate on both **target task** AND **general capability/refusal holdout** sets.
6. **Package & Benchmark Inference:** Compare merged model vs. dynamic LoRA serving throughput/VRAM before production cutover.

## Quality Checks
- [ ] Baseline (prompted base model) score is logged on the exact held-out test set.
- [ ] Dataset uses exact inference chat template with EOS termination and zero test leakage.
- [ ] Assistant-only loss masking (completion-only loss) is verified so the model isn't wasting capacity predicting prompts.
- [ ] Adapter healthcheck passes (non-zero delta, clean load/merge, zero NaN/Inf weights).
- [ ] Safety/refusal holdout set shows no catastrophic forgetting or regression.

## Failure Guardrails
- **Fine-Tuning for Fact Storage:** Models hallucinate updated facts faster than RAG retrieves them; keep factual truth in retrieval layers.
- **Chat Template / EOS Mismatch:** Training with a different template or missing EOS token causes infinite rambling at inference time.
- **Silent Overfitting on Small Sets:** High-rank LoRA or too many epochs memorizes boilerplate and degrades generalization—watch validation loss and test on unseen phrasings.
- **Unlicensed / Unclean Data:** Never mix unredacted PII, competitor ToS-violating outputs, or noisy synthetic traces into production weights.

## Executable Verification
```bash
# Validate dataset schema, token lengths, and train/val overlap before GPU spend
python scripts/validate_dataset.py --train data/train.jsonl --val data/val.jsonl
# Post-training smoke check: verify PEFT adapter loads & generates EOS-terminated output
python -c "from peft import PeftModel; print('Adapter import OK')"
```
- **Pass criteria:** Zero duplicate/leaked IDs between train and val, token lengths fit `max_seq_length` without unexpected truncation, and fine-tuned model beats baseline on held-out eval with acceptable latency/VRAM.

## References
- [LoRA / QLoRA & Dataset Readiness Checklist](./references/finetuning-checklist.md)
- [JSONL Dataset Validator (stdlib)](./scripts/validate_dataset.py)
