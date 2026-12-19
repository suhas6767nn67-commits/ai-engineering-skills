# Durable Orchestration, A2A vs. MCP & Multi-Agent Checklist

## Protocol Boundary: MCP vs. A2A vs. Durable Engine
| Layer | Responsibility |
| :--- | :--- |
| **MCP** | Agent ↔ external **tools & data sources** (standardized JSON-RPC tool/resource contracts) |
| **A2A (Agent2Agent)** | Agent ↔ opaque **peer agent** across service/framework boundaries (Agent Cards, task states, artifacts) |
| **Temporal / Durable Engine** | Macro-workflow **state durability, replay safety, retries, timers, signals, cancellation** |

## High-Signal Multi-Agent Patterns (Keep Minimal)
- **Orchestrator-Workers:** Root planner decomposes query into parallel independent sub-tasks, gathers structured results, synthesizes once.
- **Evaluator-Optimizer:** Generator emits artifact; separate constrained critic checks explicit rubric; bounded retry loop (max 2–3 iterations).
- **Privilege-Split Pipeline:** Untrusted-content reader agent has zero write tools; privileged executor agent only accepts validated structured plans (defends against indirect prompt injection).

## Temporal Replay-Safety Checklist
- [ ] Workflow code is deterministic (no direct LLM API calls, randomness, filesystem I/O, or wall-clock reads).
- [ ] All side effects carry idempotency keys inside Activities.
- [ ] Worker heartbeats and activity timeouts (`StartToClose`, `ScheduleToClose`) are explicitly configured.
