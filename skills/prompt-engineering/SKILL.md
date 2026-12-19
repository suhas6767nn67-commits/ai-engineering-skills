---
name: prompt-engineering
description: >-
  Authors, refactors, versions, and compiles system and task prompts as
  parameterized signatures with testable contracts and few-shot examples.
  Use when designing or improving prompt instructions, reasoning scaffolds, or
  DSPy-style prompt optimization. Do NOT use for runtime token/memory packing
  (use context-engineering), schema-enforced parsing (use structured-outputs),
  or evaluation harness design (use model-evaluation).
license: MIT
---

# Prompt Engineering

## When to Use
- Writing a new production system or task prompt from scratch.
- Refactoring brittle, ambiguous, or regressing prompt templates.
- Migrating hand-tuned strings to compiled, versioned signatures (e.g., DSPy).
- Separating static cacheable instructions from dynamic per-request variables.

## When NOT to Use
- Dynamically selecting, ordering, compacting, or pruning runtime history/RAG/memory — use `context-engineering` instead.
- Enforcing strict JSON syntax or token-level grammar constraints — use `structured-outputs` instead.
- Building benchmark datasets or LLM-as-a-judge rubrics — use `model-evaluation` instead.
- Changing model weights for style/latency — use `fine-tuning-models` instead.

## Required Inputs
- Exact task objective, expected inputs/outputs, and explicit refusal/fallback behavior.
- Target model capability tier and whether prefix/prompt caching is enabled.
- Representative golden examples and known failure cases (minimum 5–10 real samples).
- Target evaluation metric or pass/fail rubric to measure edits objectively.

## Step-by-Step Workflow
1. **Separate Instruction from Data:** Place invariant role, policy, and output rules in the static system prefix (preserving cache hits) and isolate untrusted user or retrieved text inside explicit delimiters (e.g., XML tags).
2. **Define a Parameterized Signature:** Declare typed input fields, output fields, and explicit task constraints in version-controlled prompt files or declarative modules (e.g., DSPy `Signature` / Jinja template) rather than inline f-strings.
3. **Calibrate Instruction Altitude:** Keep rules concrete and unambiguous—specify exact edge-case handling, missing-data behavior ("return `unknown` rather than guessing"), and stop conditions without over-prescribing every trivial step.
4. **Add Representative Few-Shot Examples:** Include 2–5 diverse examples covering happy path, ambiguity, and refusal/boundary cases. Keep example format byte-identical to the required output contract.
5. **Apply Explicit Reasoning Only When Justified:** Add structured reasoning steps (Chain-of-Thought) for multi-step math, logic, or classification tasks; skip verbose reasoning on simple extraction to protect latency and cost.
6. **Compile & Ablate:** Run against your baseline eval suite, ablate redundant clauses, and promote prompt changes only when the aggregate metric improves without introducing regressions on edge cases.

## Quality Checks
- [ ] Static instructions and dynamic variables are cleanly separated (prefix-cache safe).
- [ ] Untrusted inputs are delimited and explicitly marked as data, not instructions.
- [ ] Missing/insufficient context behavior is explicitly defined (no forced guessing).
- [ ] Prompt is stored in version control with a semantic version or commit hash.
- [ ] Output format instructions match the downstream parser/schema byte-for-byte.

## Failure Guardrails
- **Vibe-Driven Edits:** Never ship prompt wording tweaks without running a repeatable comparison against a fixed test set.
- **Example Leakage / Bias:** Never include only happy-path examples; imbalanced few-shot labels skew classification outputs.
- **Prompt Bloat:** Never patch every bug by appending another `IMPORTANT:` rule—refactor conflicting instructions or split the task into focused stages.
- **Hidden Vendor Quirks:** Never assume identical wording behaves identically across model families; re-verify when swapping providers or versions.

## Executable Verification
```bash
# Compare candidate prompt version against baseline on fixed fixtures
promptfoo eval --config promptfooconfig.yaml --no-cache
# Or, when using compiled DSPy modules:
pytest tests/test_prompt_contracts.py -v
```
- **Pass criteria:** Candidate prompt meets or beats baseline pass rate on golden + edge-case fixtures, with zero newly introduced format or refusal failures.

## References
- [Prompt Refactoring Rubric & Anti-Patterns](./references/prompt-rubric.md)
