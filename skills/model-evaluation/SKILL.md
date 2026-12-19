---
name: model-evaluation
description: >-
  Designs offline and online evaluation suites—curated golden datasets,
  deterministic code assertions, component-level RAG metrics (faithfulness,
  context precision/recall), calibrated LLM-as-a-judge rubrics, and systematic
  error analysis (e.g., Promptfoo, Ragas, DeepEval, Inspect AI). Use when
  measuring AI quality, accuracy, relevance, or task success. Do NOT use for
  CI/CD PR gate wiring (use cicd-for-ai) or live drift alerting (use
  production-monitoring).
license: MIT
---

# Model Evaluation

## When to Use
- Designing an evaluation suite from scratch before shipping or comparing models/prompts/RAG configs.
- Performing systematic error analysis on real production traces (open coding → failure taxonomy → counts).
- Implementing component-level RAG metrics separating retrieval failure from generation failure.
- Building and calibrating an **LLM-as-a-judge** rubric against human-labeled ground truth.

## When NOT to Use
- Wiring GitHub Actions PR gates, caching, or DVC pipeline triggers — use `cicd-for-ai` instead.
- Detecting post-deployment drift, refusal spikes, or incident alerts on live traffic — use `production-monitoring` instead.
- Running adversarial security/jailbreak scanners — use `guardrails-safety` instead.

## Required Inputs
- Product task definition and real user failure modes (not just generic public benchmarks like MMLU).
- Golden evaluation dataset (representative inputs, edge cases, optional reference answers/doc IDs).
- Split between **deterministic checks** (regex, JSON Schema, SQL/code execution, citations) and **subjective checks** (tone, groundedness, helpfulness).
- Target harness (`promptfoo`, `ragas`, `deepeval`, `inspect_ai`, or custom pytest runner).

## Step-by-Step Workflow
1. **Inspect Real Data & Build a Failure Taxonomy First:** Sample real traces (minimum 50–100 where available), label failures concretely (e.g., `missed_retrieval`, `wrong_date`, `hallucinated_citation`, `bad_refusal`), and count frequencies before writing abstract 1–5 rubrics.
2. **Layer Deterministic Assertions Before LLM Judges:** Put fast, exact checks first—valid schema, required citations exist, forbidden strings absent, unit tests pass, numerical tolerance exact. Use LLM judges *only* where deterministic code cannot grade semantics.
3. **Separate Retrieval Metrics from Generation Metrics (RAG):** Score `context_precision` and `context_recall` independently from `faithfulness`/`groundedness` and `answer_relevancy` (e.g., Ragas / DeepEval) so blame lands on the right subsystem.
4. **Calibrate LLM-as-a-Judge Against Human Labels:** Prefer **binary pass/fail** or narrow pairwise/anchored rubrics with required brief critique *before* verdict. Measure agreement (Cohen's $\kappa$ / TPR / TNR) against a human-labeled holdout set—and check for **position bias**, **verbosity bias**, and **self-preference bias**.
5. **Account for Stochastic Variance:** Never declare a winner from a single run on borderline deltas—run repeated trials (`k >= 3`), report confidence/variance, and avoid comparing unpinned model aliases.
6. **Version Datasets & Guard Against Leakage:** Keep eval splits strictly separated from few-shot examples and fine-tuning data. Record exact dataset hash, prompt version, model ID, and judge model ID on every run.

## Quality Checks
- [ ] Eval set contains real user queries + hard edge cases + abstention/refusal cases (not only synthetic happy paths).
- [ ] Deterministic code assertions cover format, citations, bounds, and exact invariants.
- [ ] RAG pipelines report retrieval metrics separately from generation metrics.
- [ ] Every LLM-as-a-judge rubric is calibrated against human-labeled examples with bias checks.
- [ ] Each eval run pins system model ID, judge model ID, prompt version, and dataset hash.

## Failure Guardrails
- **Generic Benchmark Delusion:** High public benchmark scores correlate weakly with domain product success—always evaluate on your own task distribution.
- **Uncalibrated 1–5 Likert Judges:** Arbitrary `"rate helpfulness 1–5"` judges produce noisy middle-clustered scores nobody can ship against—use crisp binary pass/fail criteria with concrete examples.
- **Judge-Generator Self-Bias:** Using the exact same model family to grade its own outputs inflates scores—validate against a separate strong judge or human holdout.
- **Eval Set Contamination:** Tuning prompts directly on the sole test set overfits silently; maintain a locked holdout set.

## Executable Verification
```bash
# Run eval suite across matrix of prompts/models and output machine-readable scorecard
promptfoo eval --config promptfooconfig.yaml --output reports/eval.json
# Or pytest-native DeepEval / Ragas / Inspect AI suite:
pytest tests/evals/ -v
```
- **Pass criteria:** Intentional broken/hallucinated fixture **fails** the evaluator reliably, calibrated LLM judge meets agreed TPR/TNR vs. human labels, and baseline metrics are saved as a versioned artifact.

## References
- [Error Analysis, RAG Triad & LLM-as-a-Judge Calibration Guide](./references/eval-rubric.md)
