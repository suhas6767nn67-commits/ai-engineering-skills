---
name: cicd-for-ai
description: >-
  Wires automated CI/CD evaluation gates, PR regression diffs, flake-tolerant
  repeated runs, prompt/dataset/model versioning, and staged promotion into
  pipelines (e.g., GitHub Actions, promptfoo-action, DVC, CML). Use when
  automating AI tests on pull requests or building reproducible ML/AI release
  pipelines. Do NOT use for designing eval metrics/datasets (use
  model-evaluation) or live prod drift monitoring (use production-monitoring).
license: MIT
---

# CI/CD for AI

## When to Use
- Adding PR-triggered prompt/agent/RAG regression checks (e.g., `promptfoo/promptfoo-action` on `node24`).
- Handling non-deterministic LLM eval flakiness in CI via repeated trials and pass thresholds (`repeat` + `repeat-min-pass`).
- Versioning large eval datasets, corpora, and model artifacts alongside Git commits (e.g., DVC + CML).
- Designing staged promotion gates (`PR smoke -> staging full eval -> canary -> prod`) with instant rollback.

## When NOT to Use
- Designing rubrics, golden datasets, or calibrating LLM judges — use `model-evaluation` instead.
- Instrumenting runtime OTel traces — use `observability` instead.
- Monitoring live production drift/incidents after deploy — use `production-monitoring` instead.

## Required Inputs
- CI platform (GitHub Actions, GitLab CI, etc.) and repo paths triggering AI evals (`prompts/**`, `skills/**`, `retrieval/**`, `schemas/**`).
- Fast PR smoke suite vs. heavier nightly/pre-release suite (API spend cap per PR).
- Secret-management policy (API keys, least-privilege `GITHUB_TOKEN`, untrusted fork PR isolation).
- Minimum promotion thresholds (`fail-on-threshold`, latency p95, cost delta cap).

## Step-by-Step Workflow
1. **Separate Fast PR Gates from Full Nightly Suites:** Run deterministic schema/unit checks + a cheap targeted eval subset on every PR touching prompts/tools/retrieval configs; run full multi-model or red-team matrices nightly/pre-release to control CI cost and runtime.
2. **Pin Versions & Scope Secrets Safely:** Pin Action SHAs, `promptfoo-version`, model snapshot IDs, and dataset hashes. Never expose production LLM API keys to untrusted external fork PRs (`pull_request` vs. `pull_request_target` trap!).
3. **Configure Flake-Tolerant & Privacy-Safe Action Inputs:** On `promptfoo-action` (or equivalent), set:
   - `prompts:` glob scoping to avoid wasteful runs on unrelated CSS/docs PRs
   - `fail-on-threshold:` hard percentage gate breaking CI on regression
   - `repeat:` (≥ 2) + `repeat-min-pass:` for noisy stochastic assertions
   - `no-share: 'true'` so proprietary prompts/fixtures never upload to public share links
   - `max-concurrency:` to avoid tripping CI rate limits (`429`)
   - `workflow-base:` explicitly on manual `workflow_dispatch` comparisons
4. **Post Diffed PR Scorecards:** Compare candidate vs. base ref (`before` vs. `after`), surfacing exact quality delta, token/cost delta, latency delta, and newly failing test IDs directly on the PR.
5. **Version Data & Artifacts Outside Raw Git:** Track large datasets, embeddings manifests, and evaluation snapshots with `DVC` (or content-addressed object storage + checksum manifests) so any deployed commit is 100% reproducible.
6. **Gate Promotion & Keep Instant Rollback:** Record `(git_sha, prompt_version, model_id, retrieval_index_version, eval_score)` as a release artifact so rolling back reverts all coupled AI knobs together.

## Quality Checks
- [ ] Unrelated non-AI PRs do not trigger paid LLM eval jobs.
- [ ] Proprietary prompts/data cannot leak via external sharing flags (`no-share: 'true'`) or fork PR secrets.
- [ ] Flaky stochastic tests use bounded `repeat` + `repeat-min-pass` instead of blind retries or ignored failures.
- [ ] CI hard-fails when evaluation score drops below threshold or cost/latency jumps past budget.
- [ ] Exact model/prompt/dataset/index versions are pinned and recorded per release artifact.

## Failure Guardrails
- **Secret Leak on Fork PRs:** Never run privileged `pull_request_target` workflows on untrusted PR code with live API keys attached.
- **Unbounded CI Spend Loop:** Missing `max-concurrency`, missing path filters, or running 1,000-case matrices on every commit drains budgets fast.
- **Shared Cache Masking Regressions:** Reusing stale CI eval cache across changed model parameters or prompt partials hides real regressions—key cache on full `(prompt + model + params + dataset)` hash or pass `no-cache` for release gates.
- **Rolling Back Code Without Prompt/Index:** Code rollback without matching prompt/index version leaves broken behavior in prod—version them as a coupled bundle.

## Executable Verification
```bash
# Validate workflow YAML syntax + test promptfoo eval dry-run locally before pushing CI change
promptfoo eval --config promptfooconfig.yaml --no-share --no-cache --repeat 3 --output reports/ci_check.json
# Verify DVC pipeline reproducibility if datasets/pipelines are tracked
dvc status
```
- **Pass criteria:** Workflow passes linter/schema check, PR triggers only on configured path globs, intentional regression causes non-zero exit code below `fail-on-threshold`, and zero prompts leak externally.

## References
- [GitHub Actions AI Gate Config & Release Bundle Checklist](./references/cicd-checklist.md)
- [Hardened Promptfoo PR Gate Template](./assets/validate-prompts.yml)
