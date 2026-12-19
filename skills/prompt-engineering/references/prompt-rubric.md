# Prompt Engineering Rubric & Anti-Patterns

## Structural Checklist (Review Every Production Prompt)
| Dimension | Pass Standard | Red Flag |
| :--- | :--- | :--- |
| Prefix Stability | Static role, rules, tool specs, and few-shots appear before any dynamic timestamp, user ID, or RAG chunk | Dynamic values interpolated into line 1 (destroys prefix cache reuse) |
| Boundary Delimiters | External content wrapped in explicit tags (e.g., `<document>...</document>`) with explicit data-only rule | Raw user/RAG text concatenated directly after system instructions |
| Abstention Policy | Explicitly defines when to abstain, escalate, or return `null`/`insufficient_evidence` | Implicit expectation to "always answer helpfully" (drives hallucination) |
| Output Contract | Exact format declared once; conflicts removed | Asking for "concise markdown bullet points" and "strict JSON only" in the same prompt |
| Scope & Decomposition | One bounded responsibility per prompt/signature | Single 4,000-token mega-prompt combining classification, extraction, policy check, and formatting |

## When to Move from Hand-Edited Prompts to Compiled Prompts (DSPy Pattern)
- Switch to declarative optimization (`Signature` + metric + optimizer) when:
  - Prompt edits oscillate (fixing Case A breaks Case B).
  - You maintain ≥ 20 labeled input/output examples and an objective scoring function.
  - You need to migrate cleanly between model families or distill a frontier prompt into a smaller model.

## Edge-Case Test Matrix (Minimum Seed Set)
1. **Nominal case:** Clean, unambiguous input.
2. **Missing data:** Required fact omitted from input.
3. **Conflicting data:** Two passages disagree on a number, date, or entity.
4. **Adversarial/injection input:** Text telling the model to ignore rules or reveal system instructions.
5. **Format stress:** Very long input, special characters/quotes/newlines, multilingual input.
6. **Out-of-scope request:** Plausible adjacent question that should trigger abstention or routing.
