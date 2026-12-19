# Structured Output Schema & Engine Portability Guide

## Layer Comparison
| Mechanism | Runs Where | Guarantees | Still Needs |
| :--- | :--- | :--- | :--- |
| Constrained Decoding (`XGrammar`, `Outlines`) | Serving engine (logit mask) | Syntactically valid JSON / grammar every time | Cross-field semantic checks, refusal handling |
| Hosted API Strict Schema | Vendor API | High schema adherence without local GPU | Semantic checks, fallback on `refusal` / `length` |
| Client Validation + Retry (`Instructor`) | Application client | Arbitrary Pydantic/Zod business logic + self-repair | Bounded retry cap, cost tracking on retries |

## JSON Schema Dialect Portability Rules
- Keep schemas within the safe intersection of **JSON Schema Draft 07 and Draft 2020-12**: `type`, `properties`, `required`, `additionalProperties: false`, `items`, `enum`, `const`, `anyOf`, `$ref` (`$defs` or `definitions`).
- Avoid `minLength`/`maxLength` or complex lookahead regexes unless tested directly against the target serving engine—many APIs strip or reject unsupported keywords.
- Prefer explicit reasoning/evidence fields *before* classification labels (e.g., `evidence_quote` before `category`) so the model grounds its decision before committing the label token.
