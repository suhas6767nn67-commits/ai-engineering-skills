---
name: tool-calling
description: >-
  Designs and validates external tool RPC contracts—including MCP tools,
  strict input/output schemas, permissions, idempotency, bounded retries, and
  structured error envelopes—exposed to an LLM or agent. Use when authoring or
  hardening tool definitions or MCP servers. Do NOT use for general JSON output
  extraction (use structured-outputs) or multi-agent workflow orchestration (use
  agent-orchestration).
license: MIT
---

# Tool Calling

## When to Use
- Designing new tool definitions, function-calling schemas, or MCP server endpoints (`tools/list`, `tools/call`).
- Hardening existing tools against bad LLM arguments, prompt injection, duplicate execution, or privilege creep.
- Standardizing tool error payloads so agents can self-recover without hallucinating success.
- Verifying compatibility across MCP `2025-11-25` and OTel GenAI tool telemetry conventions.

## When NOT to Use
- Enforcing JSON schema purely on model responses without external side effects — use `structured-outputs` instead.
- Designing the agent reasoning loop or multi-turn stopping policy — use `ai-agents` instead.
- Building full OAuth/DPoP/micro-VM security infrastructure — use `security` instead.

## Required Inputs
- External capability/API being exposed, side-effect classification (`read-only`, `idempotent-write`, `irreversible-write`).
- Required caller/tenant identity and least-privilege authorization scopes.
- Protocol target (MCP stdio / Streamable HTTP, OpenAI/Anthropic native tool definitions).
- Latency budget, timeout, and rate-limit constraints of the downstream API.

## Step-by-Step Workflow
1. **Design Minimal, Unambiguous Tool Surfaces:** Name tools `1–128` chars using `[A-Za-z0-9_.-]` only (unique per server). Give each tool one crisp responsibility—avoid mega-tools with dozens of optional mode flags.
2. **Author Strict Input & Output Schemas:**
   - Default MCP `inputSchema`/`outputSchema` to JSON Schema `2020-12`. For zero-arg tools, use `{"type": "object", "additionalProperties": false}`.
   - If exporting telemetry to OTel GenAI `FunctionToolDefinition.parameters`, keep parameter schemas compatible with **`draft-07`** (avoid `2020-12`-only keywords like `prefixItems`).
3. **Keep Tokens Lean & Errors Actionable:** Return compact, structured results (truncate huge lists with pagination cursors). On failure, return `isError: true` with an actionable error message and recovery hint—never swallow exceptions or leak raw stack traces/secrets.
4. **Enforce Authorization & Trust Boundaries in Code:** Inject authenticated `user_id`/`tenant_id` from server context—never accept privilege-bearing IDs blindly from LLM arguments. Clients **must** treat server-supplied tool `annotations` as untrusted unless the server is trusted.
5. **Add Idempotency & Risk Gates:** Require idempotency keys on mutating tools, cap timeouts/retries, and route irreversible operations through `human-in-the-loop` confirmation prompts before execution.
6. **Support Task Execution Metadata Explicitly:** In MCP `2025-11-25`, declare `execution.taskSupport` (`"forbidden"`, `"optional"`, or `"required"`) appropriately for long-running operations.

## Quality Checks
- [ ] Tool name matches `[A-Za-z0-9_.-]`, length `1–128`, unique within server.
- [ ] Zero-parameter tools use `{"type": "object", "additionalProperties": false}`.
- [ ] Auth/tenant scoping enforced in server code—not trusted from model arguments.
- [ ] Large outputs are paginated/bounded to avoid blowing up agent context windows.
- [ ] Failures return structured `isError: true` envelopes with actionable hints and zero secret leakage.

## Failure Guardrails
- **Confused Deputy Privilege Escalation:** Never let the model pass `account_id`, `role`, or arbitrary SQL/shell strings with service-account privileges.
- **Unbounded Tool Output Bomb:** Returning a 200 KB API dump crashes context budgets and degrades attention—project only fields needed for the task.
- **Silent Duplicate Mutations:** Retrying a non-idempotent `create_order` or `send_email` tool without an idempotency key double-executes side effects.
- **Draft-07 vs. 2020-12 Mismatch:** Exporting `2020-12`-only schema keywords breaks OTel GenAI `draft-07` validators—stay in the compatible subset unless strictly scoped.

## Executable Verification
```bash
# Inspect and interactively validate MCP server tools/list and tools/call
uv run mcp dev server.py
# Or test Streamable HTTP transport + automated schema tests
pytest tests/test_tool_contracts.py -v
```
- **Pass criteria:** `tools/list` returns valid JSON Schemas passing validation, valid `tools/call` succeeds with expected structured result, invalid args and unauthorized tenant IDs are rejected with `isError: true` and zero unhandled tracebacks.

## References
- [MCP 2025-11-25 & OTel Tool Contract Checklist](./references/tool-contract-checklist.md)
- [Portable MCP Tool Schema Example](./assets/mcp_tool_schema.example.json)
