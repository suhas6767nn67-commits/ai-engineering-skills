---
name: context-engineering
description: >-
  Curates, serializes, budgets, orders, compacts, and retrieves runtime
  context—conversation history, tool traces, retrieved snippets, and persistent
  memory—inside an LLM's finite attention window on every turn. Use when fixing
  context rot, lost-in-the-middle errors, token bloat, or designing agent
  memory layers. Do NOT use for static prompt wording (use prompt-engineering)
  or document search ranking (use retrieval-engineering).
license: MIT
---

# Context Engineering

## When to Use
- Designing runtime context builders that serialize events, tool outputs, docs, and memory into each model call.
- Mitigating "lost in the middle" degradation, context rot, or ballooning multi-turn token bills.
- Implementing compaction/summarization, sliding windows, error pruning, or scratchpad/note memory.
- Integrating long-term memory stores (e.g., Mem0) with strict tenant isolation and TTL hygiene.

## When NOT to Use
- Refactoring static task instructions or few-shot examples — use `prompt-engineering` instead.
- Tuning BM25/dense hybrid retrieval or rerankers — use `retrieval-engineering` instead.
- Optimizing serving-engine KV cache sharing across requests — use `latency-optimization` instead.

## Required Inputs
- Model effective context window and target per-turn **attention budget** (much smaller than advertised max window).
- Breakdown of context sources: system prefix, tool definitions, retrieved docs, event/tool history, long-term memory.
- Safety/privacy rules (fields that must be stripped/redacted before entering the window).
- Multi-turn horizon (single-shot vs. 20–200 step agent session).

## Step-by-Step Workflow
1. **Own Your Context Format Explicitly:** Treat context assembly as a pure serializer (`thread_to_prompt(state) -> messages`) rather than blindly accumulating raw SDK message arrays. Compact XML/YAML event tags (12-Factor Agents Factor 3) often carry higher signal-to-token density than verbose JSON tool logs.
2. **Enforce a Token Budget Per Slot:** Assign explicit caps per section (`system + tools`, `memory`, `retrieved_evidence`, `recent_events`, `compacted_summary`). Measure tokens deterministically with a tokenizer before sending—never guess by character count alone.
3. **Place Critical Signal Using Primacy & Recency:** Put invariant instructions/schemas at the start (prefix-cache safe) and the most critical current task, constraints, and latest observations at the end—avoid burying key facts deep in the middle of large retrieved dumps.
4. **Compact, Prune & Hide Stale Noise:**
   - Truncate or summarize bulky raw tool outputs immediately after extracting needed fields.
   - Retain structured summaries of resolved sub-tasks and consider dropping verbose failed-attempt stack traces once recovered (while keeping active error context concise).
   - Offload long-running artifacts to external files/state and load them **just-in-time** by reference.
5. **Separate Memory Scopes & Emit Telemetry:** Isolate episodic/semantic memory strictly by `(tenant_id, user_id, agent_id)` with expiration and provenance metadata. When tracing memory lookups, align records to OTel GenAI `MemoryRecord` (`id`, `content`, `metadata`, `score`).
6. **Sanitize Before Serialization:** Strip PII/secrets and mark all retrieved/memory/external content as untrusted data so poisoned memories cannot hijack future turns.

## Quality Checks
- [ ] Every context slot has an explicit hard token cap and graceful overflow policy.
- [ ] Exact wire context sent to the LLM can be printed and inspected in unit tests.
- [ ] Verbose tool payloads are projected/truncated before persisting into conversation history.
- [ ] Memory reads/writes enforce strict tenant/user scoping and carry timestamps/provenance.
- [ ] Dynamic timestamps/IDs are kept *after* the static system/tool prefix to preserve cache hits.

## Failure Guardrails
- **Context Rot ("Dump Everything"):** Passing 100K+ tokens of unpruned logs/files lowers accuracy and increases hallucination even when the API accepts it.
- **Poisoned Persistent Memory:** Saving raw unvalidated tool output or attacker text into long-term memory turns a one-time indirect injection into a persistent cross-session compromise.
- **Lossy Compaction Amnesia:** Summarizing past turns without preserving exact IDs, constraints, numbers, and user approvals causes agents to repeat actions or violate earlier rules—keep structured state separate from prose summaries.
- **Tool Schema Bloat:** Loading 50+ verbose tool schemas on every turn consumes thousands of attention tokens—expose only relevant tool subsets per state.

## Executable Verification
```bash
# Test context builder token budgets, slot order, error pruning, and tenant isolation
pytest tests/test_context_builder.py -v
```
- **Pass criteria:** Oversized history/tool outputs trigger deterministic compaction staying below configured token budget; exact active IDs/constraints survive compaction; cross-tenant memory lookup returns `0` records.

## References
- [Context Budgeting, Event Serialization & Compaction Rules](./references/context-rubric.md)
