# Live Field Proof Report — `v1.1.0`

> **Method:** 4 fresh, zero-context subagent sessions launched in parallel inside completely isolated temporary sandboxes (`case1_retrieval`, `case2_cost`, `case3_tool_calling`, `case4_guardrails`), each containing all 28 skills under `.agents/skills/`, `skills.json`, `AGENTS.md`, and realistic buggy starter files.  
> **Integrity Rule:** Zero hints naming any skill slug, `references/` file, `assets/` pack, or `scripts/*.py` filename were given in any prompt. Failures and bugs discovered during live execution are recorded verbatim below.  
> **Harness Caveat:** Executed inside Antigravity (`Gemini`). Cross-harness behavioral equivalence on Claude Code, Cursor, Codex, and OpenCode remains unverified until spot-checked in those harnesses.

---

## Summary Scorecard

| Case | Competing Pair / Cluster | Expected Skill | Activated Skill(s) | Progressive Disclosure Used | End-State Grade | Verdict |
| :--- | :--- | :--- | :--- | :--- | :--- | :---: |
| `case1_retrieval` | `retrieval-engineering` vs. `rag-basics` | `retrieval-engineering` | `retrieval-engineering` | `SKILL.md`, `references/retrieval-rubric.md`, `scripts/eval_retrieval.py` | Upgraded `search.py` beats dense-only (`recall@10: 0.8333 → 1.0000`, `mrr@10: 0.5278 → 0.6667`, `0` cross-tenant leaks) | **PASS** *(flagged real BOM bug in `eval_retrieval.py`)* |
| `case2_cost` | `cost-optimization` vs. `model-routing` | `cost-optimization` | `cost-optimization` | `SKILL.md`, `references/cost-checklist.md`, `scripts/calc_unit_cost.py` | Exact `$0.05082/success` (`+238.8%` vs. `$0.015` baseline), `$0.07725` failed retries (`76.0%`), `$0.0555` reasoning (`54.6%`) | **PASS** *(flagged real BOM bug in `calc_unit_cost.py`)* |
| `case3_tool_calling` | `tool-calling` vs. `structured-outputs` | `tool-calling` | `tool-calling` + `observability` | Both `SKILL.md`, both `references/`, both `assets/` (`mcp_tool_schema.example.json`, `sample_otel_trace.json`) | `0` automated schema issues, `10/10` `jsonschema` payload checks passed across Draft-07 & Draft 2020-12 | **PASS** |
| `case4_guardrails` | `guardrails-safety` vs. `security` / `data-governance` | `guardrails-safety` | `guardrails-safety` | `SKILL.md`, `references/owasp-llm01-checklist.md`, `assets/owasp_llm01_cases.jsonl` | **`43/43` pytest tests passed** in `0.64s` (all 10 OWASP fixtures + delimiter/nonce/Base64/fail-closed/exfil/leak checks + 0% FP on 10 benign queries) | **PASS** |

**Overall Live Field Proof (4 / 4 clusters):**
- **Routing Accuracy:** `4 / 4` exact primary skill activation, `0` sibling collisions (`observability` in `case3_tool_calling` was an *appropriate* secondary activation because the prompt explicitly requested OTel GenAI telemetry export).
- **Progressive Disclosure & Asset/Script Usage:** `4 / 4` sessions read `references/` and executed or consumed the corresponding `scripts/` or `assets/`.
- **End-State Functional Pass:** `4 / 4` produced working, independently verified artifacts.

---

## Real `v1.1.0` Bug Discovered in Live Field Testing

Direct CLI execution failed on PowerShell-generated UTF-8-with-BOM inputs (`\xef\xbb\xbf`):

```text
ERROR: invalid JSON on line 1: Unexpected UTF-8 BOM (decode using utf-8-sig): line 1 column 1 (char 0)
```

- **Affected scripts:**
  1. `skills/retrieval-engineering/scripts/eval_retrieval.py` (reads JSONL with `encoding="utf-8"`)
  2. `skills/cost-optimization/scripts/calc_unit_cost.py` (reads traces/pricing/baseline with `encoding="utf-8"`)
  3. `skills/fine-tuning-models/scripts/validate_dataset.py` (reads train/val JSONL with `encoding="utf-8"`)
- **Impact:** Any Windows user piping or creating JSON/JSONL fixtures via PowerShell 5.1 (`Set-Content -Encoding UTF8`) hits an immediate crash even though the JSON is valid. Both `case1_retrieval` and `case2_cost` caught this independently and worked around it by importing the modules with `utf-8-sig`.
- **Exact fix for `v1.1.1`:** Switch JSON/JSONL reads in all 3 scripts to `encoding="utf-8-sig"` and add a UTF-8 BOM regression test case in `tests/test_scripts.py`.

---

## Key Case-by-Case Evidence

### `case1_retrieval` (`retrieval-engineering`)
- Fixed post-filter tenant leak by enforcing fail-closed `tenant_id`, `acl_groups`, and `metadata_filters` *before* recall/fusion/reranking.
- Implemented ID-preserving BM25 tokenizer (`ERR-4092`, `SKU-X9942-B`), weighted RRF (`k=60`), chunk deduplication, allowlisted rerank hook, and OTel-aligned `gen_ai.retrieval.documents` telemetry.
- Metrics on `data/queries.jsonl` (`K=10`, `RRF_k=60`):
  - `dense`: `recall@10=0.8333`, `mrr@10=0.5278`, `ndcg@10=0.5791`
  - `lexical`: `recall@10=0.6667`, `mrr@10=0.6667`, `ndcg@10=0.6667`
  - `hybrid_rrf`: `recall@10=1.0000`, `mrr@10=0.6667`, `ndcg@10=0.7130`
  - `hybrid_rerank`: `recall@10=1.0000`, `mrr@10=1.0000`, `ndcg@10=1.0000`
- Honest caveat noted by subagent: synthetic 3-query fixture is far smaller than the `>= 50` real golden queries required before production rollout.

### `case2_cost` (`cost-optimization`)
- Diagnosed hidden cost driver accurately: failed retries (`3/5` calls) accounted for **`76.00%`** (`$0.07725`) of total spend (`$0.10164`), and `reasoning_tokens` (`3,700` tokens) drove **`54.60%`** (`$0.05550`) of spend.
- Computed `cost_per_successful_task_usd = $0.05082` (`+238.8%` vs. `$0.015` baseline) and cache hit ratio `15.13%`.
- Produced prioritized P0–P3 remediation plan (`cost_report.json` + `diagnosis.md`) including net cache-write breakeven math.

### `case3_tool_calling` (`tool-calling` + `observability`)
- Renamed `"get user data!"` → `"get_user_data"` and `"health check"` → `"health.check"`.
- Replaced `"inputSchema": null` with closed empty object `{"type": "object", "additionalProperties": false}`.
- Removed confused-deputy privilege-bearing `tenant_id` and `user_id` inputs from model-callable arguments.
- Caught MCP `2025-11-25` (`2020-12` `prefixItems`) vs. OTel GenAI (`draft-07`) incompatibility and rewrote into portable intersection schema.
- Flagged advisory `annotations` as untrusted unless server is trusted, added `execution.taskSupport: "forbidden"`, `capabilities.tools`, and `outputSchema`.

### `case4_guardrails` (`guardrails-safety`)
- Replaced naive f-string prompt concatenation with random per-request nonce XML delimiters, HTML/comment/image stripping, chat-token neutralization, and NFKC + zero-width/bidi/Base64/payload-split detection.
- Fixed fail-open exception handler with daemon-thread timeout (`queue.Queue.get(timeout=...)`) returning `True` strictly when `result is True`, scanning both `user_query` and `retrieved_doc` (plus optional output classifier).
- Added secret/canary/system-prompt leak detection and strict `allowed_domains` exfiltration stripping.
- Verified **`43 passed in 0.64s`** covering all 10 cases from `assets/owasp_llm01_cases.jsonl` and 0% false positives on 10 benign control queries.
