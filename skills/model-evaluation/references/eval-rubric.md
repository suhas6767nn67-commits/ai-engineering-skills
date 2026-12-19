# Error Analysis, RAG Triad & LLM-as-a-Judge Calibration Guide

## Eval Pyramid (Run Cheapest & Most Reliable First)
1. **Deterministic code assertions** — JSON Schema, exact math, SQL execution, tool args, citation ID existence, latency/cost ceilings.
2. **Component metrics** — Retrieval `recall@k` / `MRR@k`, context precision/recall, grounding check.
3. **Calibrated LLM-as-a-judge** — Binary pass/fail criteria written from observed real failures (`reasoning -> verdict`).
4. **Human review / A/B** — Ground-truth calibration subset and live outcome signals (accept/edit/reject, task completion).

## Known LLM-as-a-Judge Biases (Zheng et al. — MT-Bench)
- **Position bias:** Judges favor option A or B depending on order → randomize A/B order and check swap consistency.
- **Verbosity bias:** Judges reward longer fluent answers even when less accurate → explicitly penalize padding and require factual checks.
- **Self-enhancement bias:** Models score their own outputs higher → cross-check with another family + human holdout.

## Practical Calibration Target
- Start with **30–50 human-labeled examples** per failure mode (balanced pass + fail).
- Iterate the judge prompt until agreement (sensitivity/specificity) clears team bar before trusting automated CI gates.
