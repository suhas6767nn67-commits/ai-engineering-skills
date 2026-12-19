---
name: ai-agents
description: >-
  Designs and implements a single bounded autonomous agent loop—reasoning,
  tool selection, observation handling, explicit stopping conditions, token/cost
  caps, and MCP integration. Use when building a standalone tool-using agent
  without multi-agent or cross-service workflow orchestration. Do NOT use for
  durable multi-agent/A2A/Temporal workflows (use agent-orchestration) or tool
  RPC schema design (use tool-calling).
license: MIT
---

# AI Agents

## When to Use
- Designing a focused, single-purpose autonomous agent loop (ReAct / structured tool-step loop).
- Integrating an agent client with MCP servers (`tools/list`, `tools/call`) cleanly.
- Setting hard loop caps (`max_steps`, `max_tokens`, `max_wall_time`, duplicate-call detection) and exit criteria.
- Replacing bloated agent frameworks with a minimal, debuggable stateless-reducer loop.

## When NOT to Use
- Coordinating multiple specialist agents, cross-service A2A handoffs, or crash-recoverable multi-hour workflows — use `agent-orchestration` instead.
- Authoring MCP tool schemas, permissions, and idempotency envelopes — use `tool-calling` instead.
- Curating slot-by-slot context compaction and persistent memory — use `context-engineering` instead.

## Required Inputs
- Single narrow goal the agent owns and explicit definition of `"done"`.
- Allowed tool list (read vs. write vs. human-escalation) with hard blast-radius limits.
- Budgets: `max_steps`, `max_tokens`, `max_cost_usd`, and `max_wall_seconds`.
- Fallback behavior when the agent gets stuck, loops, or hits budget exhaustion.

## Step-by-Step Workflow
1. **Prove an Agent Is Actually Needed:** If the steps are predictable, build a deterministic workflow instead (chain/router/parallel) — reach for an open-ended agent loop only when the path depends dynamically on intermediate environment feedback.
2. **Keep the Loop Small, Explicit & Stateless (12-Factor Reducer Pattern):** Implement the core loop directly (`state -> context -> LLM next_step -> execute tool -> append observation -> repeat`) rather than burying control flow inside opaque black-box abstractions.
3. **Define Strict Termination & Loop-Break Guards:** Enforce `max_steps`, `max_tokens`, `max_wall_seconds`, and repeated-identical-tool-call detection. Return an explicit `status: "completed" | "needs_human" | "budget_exhausted" | "failed"` — never silently claim success on cap hit.
4. **Compact Tool Errors & Validate Observations:** Return actionable, bounded error messages so the model can self-correct once or twice; cap consecutive failures before escalating or stopping.
5. **Surface Tool Visibility & Confirmations:** Expose which MCP/local tools are active, emit structured trace events on every step, and pause irreversible writes through `human-in-the-loop`.
6. **Evaluate End-to-End Task Trajectories:** Grade both final output AND intermediate trajectory (unnecessary steps, wrong tool calls, policy violations, cost per completed task).

## Quality Checks
- [ ] Hard limits exist for `max_steps`, `max_tokens`, `max_cost_usd`, and wall-clock time.
- [ ] Identical failing tool-call loops break deterministically (no infinite retry spin).
- [ ] Every exit path emits an explicit terminal status (`completed`, `needs_human`, `budget_exhausted`, `failed`).
- [ ] Agent only receives the minimal tool set required for its narrow role.
- [ ] Full trajectory (thought/action/observation/tokens) is logged for replay and debugging.

## Failure Guardrails
- **Unbounded "Bag of Tools" Agent:** Giving one agent 40 tools and no step cap produces erratic routing, runaway spend, and un-debuggable failures—split into small focused capabilities.
- **Silent Failure Masked as Success:** Reaching `max_steps` and passing the half-finished trace to a final summarizer produces confident fabricated completions—return explicit partial/failed status.
- **Untrusted Tool Annotations:** Treat MCP `annotations` from unverified servers as untrusted hints; enforce confirmation and permission policies locally.
- **Framework Lock-In Before 80% Quality:** Do not adopt heavy agent abstractions until you can inspect every wire prompt and replay every single step cleanly.

## Executable Verification
```bash
# Run trajectory tests covering happy path, tool failure recovery, and loop/budget stop
pytest tests/test_agent_loop.py -v
```
- **Pass criteria:** Nominal task reaches `completed` within step/cost caps; injected repeated tool failure triggers loop breaker cleanly; budget exhaustion exits with `budget_exhausted` (never `completed`).

## References
- [Single-Agent Loop Architecture & Stop-Condition Checklist](./references/agent-loop-checklist.md)
