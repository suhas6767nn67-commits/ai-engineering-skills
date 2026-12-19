# Release Notes

## v1.1.1 — UTF-8 BOM Fix & Live Field Proof Report

Patch release fixing a real cross-platform bug uncovered during live isolated field testing (see [`evals/field-proof-v1.1.0.md`](./evals/field-proof-v1.1.0.md), **4 / 4 un-hinted subagent sessions PASSED**).

### Fixed
- Switched JSON/JSONL file reads from `encoding="utf-8"` to `encoding="utf-8-sig"` across:
  - `skills/retrieval-engineering/scripts/eval_retrieval.py`
  - `skills/cost-optimization/scripts/calc_unit_cost.py` (`--traces`, `--pricing`, `--compare`)
  - `skills/fine-tuning-models/scripts/validate_dataset.py`
  - `scripts/validate_skills.py` (`skills.json`, `evals/trigger_cases.jsonl`)
  Prevents `Unexpected UTF-8 BOM` crashes on valid JSON/JSONL files written by PowerShell 5.1 / Windows tools.

### Added
- `evals/field-proof-v1.1.0.md` — full unvarnished report of 4 parallel zero-context sandbox field tests (`retrieval-engineering`, `cost-optimization`, `tool-calling` + `observability`, `guardrails-safety`).
- `test_utf8_bom_inputs_supported` regression test in `tests/test_scripts.py` covering `eval_retrieval.py`, `calc_unit_cost.py`, and `validate_dataset.py`.

---

## v1.1.0 — Executable Scripts, Asset Packs, Trigger Evals & Hardened CI

Upgrades `ai-engineering-skills` from pure checklists/references to **executable, tested agent skills** with zero external dependencies for every bundled helper script.

### Added in v1.1.0
- **4 pure-stdlib Python CLI scripts** (zero `pip install` requirements, cross-platform):
  - `skills/retrieval-engineering/scripts/eval_retrieval.py` — computes `recall@k`, `mrr@k`, `ndcg@k`, and RRF fusion across `dense`, `lexical`, `hybrid_rrf`, and `hybrid_rerank` JSONL fixtures.
  - `skills/cost-optimization/scripts/calc_unit_cost.py` — computes `cost_per_successful_task` including `input`, `cache_read`, `cache_write`, `output`, `reasoning`, failed/retry spend, cache-hit ratio, and `--compare` baseline delta.
  - `skills/fine-tuning-models/scripts/validate_dataset.py` — validates `messages`/`text` JSONL, roles, empty completions, EOS suffix, intra-split duplicates, train/val leakage, and length percentiles.
  - `skills/latency-optimization/scripts/bench_latency.py` — `ThreadPoolExecutor` + `urllib.request` SSE streaming benchmark measuring `TTFT p50/p95`, `TPOT p50/p95`, `TOTAL p50/p95`, throughput RPS, error rate, and `--warm-prefix`.
- **5 production `assets/` packs** linked directly from their respective `SKILL.md` files:
  - `skills/cicd-for-ai/assets/validate-prompts.yml` — hardened `promptfoo-action` PR gate workflow.
  - `skills/data-governance/assets/egress_policy.rego` — default-deny OPA/Rego AI data egress policy.
  - `skills/observability/assets/sample_otel_trace.json` — valid OTel GenAI trace fixture with cache & reasoning tokens.
  - `skills/tool-calling/assets/mcp_tool_schema.example.json` — portable MCP `2025-11-25` + `draft-07`-safe tool schema example.
  - `skills/guardrails-safety/assets/owasp_llm01_cases.jsonl` — OWASP `LLM01:2025` adversarial test fixture pack (all 9 categories + benign control).
- **Trigger evaluation fixture:** `evals/trigger_cases.jsonl` (`32` realistic competing-pair prompts spanning all 28 skills).
- **Real smoke-test suite:** `tests/test_scripts.py` (stdlib `unittest`) executing all 4 scripts via `subprocess.run` against temp fixtures and a live local `ThreadingHTTPServer` SSE mock.

### Hardened in v1.1.0
- `scripts/validate_skills.py` now also enforces:
  - Every `scripts/...` and `assets/...` reference inside any `SKILL.md` resolves to an existing non-empty file inside that skill folder (no broken promises or path traversal).
  - Every bundled `skills/**/scripts/*.py` passes `py_compile`.
  - Every row in `evals/trigger_cases.jsonl` contains valid JSON with non-empty `prompt` and valid `expected_skill` (and `rivals`) matching `skills/`.
- `.github/workflows/validate-skills.yml` now triggers on `evals/**` and `tests/**` and runs `python -m unittest discover -s tests -v`.

---

## v1.0.0 — 28 Portable AI Engineering Agent Skills (Multi-Harness Edition)

Initial public release of [`suhas6767nn67-commits/ai-engineering-skills`](https://github.com/suhas6767nn67-commits/ai-engineering-skills): **28 production-grade, vendor-neutral Agent Skills** packaged with thin zero-duplication manifests for **Antigravity, Gemini CLI, Claude Code, Cursor, Codex CLI, Copilot CLI, and OpenCode**, backed by automated GitHub Actions CI validation.

### The 4 Skill Pillars (28 Skills Total)
1. **LLM Interface, Contracts & Customization (7):** `prompt-engineering`, `calling-llm-apis`, `building-chatbots`, `using-langchain`, `fine-tuning-models`, `structured-outputs`, `tool-calling`
2. **Data, Retrieval, Context & Governance (7):** `data-pipelines`, `vector-databases`, `rag-basics`, `retrieval-engineering`, `context-engineering`, `data-governance`, `human-in-the-loop`
3. **Agents, Safety, Evaluation & Architecture (7):** `ai-agents`, `agent-orchestration`, `guardrails-safety`, `security`, `model-evaluation`, `cicd-for-ai`, `system-design`
4. **Routing, Performance, Reliability & Infrastructure (7):** `model-routing`, `latency-optimization`, `cost-optimization`, `reliability-engineering`, `observability`, `production-monitoring`, `ai-infrastructure`

Released under the [MIT License](./LICENSE).
