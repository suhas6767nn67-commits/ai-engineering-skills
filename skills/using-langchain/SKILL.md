---
name: using-langchain
description: >-
  Guides safe, maintainable engineering inside LangChain and LangGraph
  codebases—choosing explicit state graphs, checkpointers, and typed state over
  opaque chains, and knowing when to replace framework wrappers with plain code.
  Use when modifying or reviewing existing LangChain/LangGraph apps or
  migrating legacy chains to LangGraph. Do NOT use for generic single-agent
  loops (use ai-agents) or framework-agnostic durable orchestration (use
  agent-orchestration).
license: MIT
---

# Using LangChain & LangGraph

## When to Use
- Building, debugging, or refactoring an existing LangChain or LangGraph codebase.
- Migrating deprecated legacy chains (`LLMChain`, `AgentExecutor`) to explicit LangGraph state graphs.
- Configuring LangGraph checkpointers, thread persistence, reducers, and streaming modes.
- Auditing whether a LangChain abstraction adds leverage or obscures control flow.

## When NOT to Use
- Designing framework-agnostic agents from scratch — use `ai-agents` instead.
- Orchestrating long-lived cross-service workflows with Temporal or A2A — use `agent-orchestration` instead.
- Implementing standalone human-approval UX/webhooks without LangGraph — use `human-in-the-loop` instead.

## Required Inputs
- Language (`python` vs. `js/ts`) and installed LangChain/LangGraph package versions.
- Current graph/chain topology, state schema, and persistence backend (in-memory vs. Postgres/Redis checkpointer).
- Specific pain point (debugging opacity, retry loop, state collision, migration, or latency).

## Step-by-Step Workflow
1. **Audit Necessity First:** Before adding a LangChain wrapper, check if 20 lines of plain typed SDK code is clearer. Reserve LangGraph for cyclic workflows needing checkpointing, branching, streaming, or durable interrupts.
2. **Model Explicit Typed State with Reducers:** Define a strict state schema (`TypedDict` / Pydantic / Zod) with explicit reducer semantics (e.g., append-only message reducer vs. overwrite scalar fields) so parallel node updates never silently clobber state.
3. **Keep Nodes Small & Side-Effect Clear:** Isolate LLM calls, deterministic transforms, and tool execution into single-responsibility nodes. Return partial state diffs—never mutate shared state objects in place.
4. **Use Production Checkpointers (Not MemorySaver):** Replace in-memory checkpointers with durable storage (e.g., Postgres checkpointer) in staging/production, keyed by tenant-scoped `thread_id`.
5. **Bound Loops & Configure Streaming Explicitly:** Always enforce `recursion_limit` and explicit conditional stop edges. Choose the minimal streaming mode (`values`, `updates`, `messages`, `custom`) required by callers.
6. **Eliminate Hidden Prompts & Deprecated APIs:** Pull prompts out of buried helper defaults into versioned repository files. Consult current official `docs.langchain.com/llms.txt` index to avoid deprecated v0.1/v0.2 APIs.

## Quality Checks
- [ ] State schema uses explicit types and reducers; zero accidental parallel-write overwrites.
- [ ] Every cycle has an explicit termination condition plus `recursion_limit`.
- [ ] Production environment uses a durable checkpointer with tenant-scoped `thread_id`.
- [ ] No opaque deprecated chain classes (`LLMChain`, `SequentialChain`) remain in modified paths.
- [ ] Tracing is wired cleanly so every node input/output and token count is inspectable.

## Failure Guardrails
- **Implicit Retry / Prompt Hiding:** Never rely on framework black-box defaults without inspecting the exact wire prompt sent to the model.
- **Unbounded Cyclic Graphs:** A routing node that always falls back to a worker node creates infinite token burn—cap retries inside state (`retry_count`) and enforce `recursion_limit`.
- **In-Memory Checkpointer in Prod:** Never deploy `MemorySaver` behind multi-replica API servers—state vanishes on restart and breaks horizontal scaling.
- **Non-Serializable State Values:** Never store open DB connections, clients, or lambdas inside graph state; pass runtime dependencies via config/context injection.

## Executable Verification
```bash
# Run graph unit/integration tests with recursion guard enabled
pytest tests/test_graph.py -v
# Inspect compiled graph topology (Python example)
python -c "from app.graph import graph; print(graph.get_graph().draw_mermaid())"
```
- **Pass criteria:** Mermaid topology matches intended edges/stop conditions, checkpoint save-and-resume test passes across process/thread boundary, and loop-termination test halts cleanly at cap.

## References
- [LangGraph Refactoring & Anti-Pattern Guide](./references/langgraph-checklist.md)
