# MCP 2025-11-25 & OTel Tool Contract Checklist

## Protocol Rules (MCP Tools Specification `2025-11-25`)
- **Capability declaration:** Servers exposing tools MUST declare `capabilities.tools` (and `listChanged: true` if emitting `notifications/tools/list_changed`).
- **Naming:** `1–128` characters, case-sensitive, allowed characters `[A-Za-z0-9_.-]` only, no spaces or commas.
- **Schema dialect:** Defaults to JSON Schema `2020-12` when `$schema` is omitted; `inputSchema` MUST be a valid JSON Schema object (never `null`).
- **Zero-arg tool schema:** Use `{"type": "object", "additionalProperties": false}` (preferred over bare `{"type": "object"}`).
- **Annotations trust rule:** Clients MUST treat tool `annotations` (`readOnlyHint`, `destructiveHint`, etc.) as **untrusted** unless coming from trusted servers.
- **Long-running execution:** `execution.taskSupport` accepts `"forbidden"` (default), `"optional"`, or `"required"`.

## OTel GenAI Telemetry Alignment
- `gen-ai-tool-definitions.json` models `FunctionToolDefinition` (`type: "function"`), `GenericToolDefinition`, and `OtherToolDefinition` (`type: "_OTHER"` + `type_original`).
- Note: `FunctionToolDefinition.parameters` references **`http://json-schema.org/draft-07/schema#`** — avoid `2020-12`-only keywords (`prefixItems`, `$dynamicRef`) if strict OTel schema validation is enabled.
- Emit sanitized `ToolCallArguments` and `ToolCallResult` (mask secrets/PII before export).

## Pre-Release Security Check
- [ ] Parameterized queries / typed SDK calls only (no string-concatenated SQL/shell/URL SSRF).
- [ ] Explicit allowlist for domains/paths/tables accessible by the tool.
- [ ] Rate limit and payload cap enforced per tenant and per tool.
