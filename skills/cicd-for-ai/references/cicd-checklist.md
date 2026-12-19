# GitHub Actions AI Gate Config & Release Bundle Checklist

## Verified `promptfoo-action` (`node24`) Hardening Inputs
| Input | Recommended Value | Why |
| :--- | :--- | :--- |
| `no-share` | `'true'` | Prevents accidental upload of private prompts/fixtures |
| `fail-on-threshold` | `'85'`–`'95'` (project-calibrated) | Turns scorecard into a real merge gate |
| `repeat` / `repeat-min-pass` | e.g., `3` / `2` | Handles stochastic LLM variance cleanly |
| `max-concurrency` | `'4'` (tune to quota) | Prevents `429` rate-limit storms in CI |
| `no-cache` | `'true'` on release gates | Guarantees fresh evaluation against live target |
| `workflow-base` | `'main'` or `'HEAD~1'` | Single ref only for `workflow_dispatch` comparisons (no `main..HEAD` range) |
| `prompts` | e.g., `prompts/**/*.yaml` | Avoids running paid evals on unrelated PRs |

## Coupled AI Release Bundle (Tag Together)
- Git commit SHA (code + prompt templates + schemas + guardrail rules)
- Pinned model snapshot IDs (generation + embedding + reranker + judge)
- Dataset / retrieval index version tag or `DVC` hash
- CI eval scorecard artifact + rollback target tag
