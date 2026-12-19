---
name: agent-orchestration
description: >-
  Coordinates durable multi-step workflows, specialist sub-agents, cross-service
  agent handoffs (A2A protocol), persistent execution state, and crash recovery
  (e.g., Temporal, durable graph runners). Use when orchestrating multi-agent
  systems or long-running reliable AI workflows. Do NOT use for a single small
  tool loop (use ai-agents) or generic LangGraph API questions (use
  using-langchain).
license: MIT
---

# Agent Orchestration

## When to Use
- Designing orchestrator-worker, supervisor, or peer-to-peer multi-agent architectures.
- Wrapping non-deterministic LLM/tool calls inside durable execution engines (e.g., Temporal workflows + activities).
- Exposing or consuming remote, opaque agents across service/org boundaries via the **Agent2Agent (A2A)** protocol.
- Handling crash recovery, partial-progress resumption, dead-lettering, and state isolation between sub-agents.

## When NOT to Use
- Building one self-contained tool-calling loop — use `ai-agents` instead.
- Designing standalone human approval webhooks — use `human-in-the-loop` instead.
- Configuring generic LangChain/LangGraph state APIs — use `using-langchain` instead.

## Required Inputs
- Macro-workflow decomposition (which steps are deterministic code vs. LLM reasoning vs. remote peer agents).
- Expected run duration (seconds vs. hours/days), concurrency limits, and failure/SLA requirements.
- State persistence backend and idempotency guarantees for external side effects.
- Inter-agent communication contract (in-process typed objects vs. A2A Agent Cards & task lifecycle).

## Step-by-Step Workflow
1. **Default to Single Agent Until Context/Tool Isolation Demands Split:** Only introduce multi-agent orchestration when tasks exceed one context window, need distinct security permissions, or parallelize cleanly (orchestrator-worker / evaluator-optimizer).
2. **Separate Deterministic Control Flow from Non-Deterministic Steps:** Run branching, timeouts, retries, and state transitions inside deterministic workflow code (e.g., Temporal Workflows). Push LLM calls, tool RPCs, and remote A2A calls into retryable, side-effect-isolated **Activities**.
3. **Define Strict Handoff Contracts:** Pass explicit typed payloads (goal, scoped context summary, constraints, output schema, deadline, correlation ID) between orchestrator and workers—never dump raw parent transcripts blindly into child agents.
4. **Use Open Interop Protocols Across Boundaries:** Use **MCP** for agent-to-tool/data connections and **A2A** (Agent Cards, task states, artifact streaming) for agent-to-agent delegation across independent services/stacks without leaking internal prompts or memory.
5. **Enforce Global Budgets & Cancellation Propagation:** Propagate a shared parent `trace_id`, deadline, token/cost budget, and cancellation signal down every sub-agent branch so aborting the parent stops all child work immediately.
6. **Design Failure Isolation & Partial Recovery:** Check-point completed sub-tasks durably so a worker crash retries *only* the failed activity—not already-succeeded mutations.

## Quality Checks
- [ ] Every multi-agent split has a clear justification (parallelism, context isolation, or privilege separation).
- [ ] Non-deterministic LLM/tool calls execute strictly inside durable, retryable activities/steps (replay-safe).
- [ ] Child handoffs pass scoped structured inputs and enforce explicit output contracts.
- [ ] Shared `trace_id`, deadline, budget, and cancellation propagate to all child agents.
- [ ] Killing a worker mid-workflow resumes from last checkpoint without duplicating completed writes.

## Failure Guardrails
- **Multi-Agent "Telephone Game":** Passing vague prose between 5 chained agents compounds errors and hides blame—use structured artifacts and deterministic verification gates between hops.
- **Non-Deterministic Replay Crash:** Calling `datetime.now()`, random UUIDs, or raw HTTP/LLM SDKs directly inside a Temporal workflow body breaks deterministic replay—always wrap them in Activities.
- **Runaway Fan-Out Cost Bomb:** An orchestrator spawning unbounded parallel sub-agents multiplies spend exponentially—enforce explicit concurrency and total-budget caps at the root workflow.
- **Shared Mutable Memory Corruption:** Letting parallel sub-agents overwrite the same state keys causes race conditions—give each worker isolated scratch state and merge deterministically.

## Executable Verification
```bash
# Run workflow orchestration tests including replay determinism & mid-run crash recovery
pytest tests/test_orchestration_workflow.py -v
```
- **Pass criteria:** Parallel workers complete within global budget, simulated worker kill/restart resumes cleanly from checkpoint without re-running completed mutating activities, and parent cancel halts child branches.

## References
- [Durable Orchestration, A2A vs. MCP & Multi-Agent Patterns](./references/orchestration-checklist.md)
