# HITL Risk Tiers, Payload Contract & Audit Checklist

## Action Risk Matrix
| Tier | Examples | Required Gate | Timeout Default |
| :--- | :--- | :--- | :--- |
| Read-only / reversible | Search docs, draft text, read ticket | Auto-execute (logged) | N/A |
| Low-impact reversible write | Create draft PR, tag internal note | Auto with undo OR async notify | N/A |
| High-impact / irreversible | Prod deploy, send external email, delete data, refund/payment | Mandatory `approve`/`edit`/`reject` gate | **Fail closed** (cancel/escalate) |

## Minimal `RequestHumanInput` Contract (12-Factor Agents Factor 7)
- `thread_id`: durable execution identifier
- `action_hash`: SHA-256 of canonical pending tool name + exact arguments
- `urgency`: `"low" | "medium" | "high"`
- `format`: `"yes_no" | "multiple_choice" | "free_text" | "edit_args"`
- `question` + `blast_radius_summary`: concise, unambiguous human-readable context
- `expires_at`: ISO-8601 expiry timestamp

## Audit Record Written on Resume
`approver_id`, `role`, `decision`, `original_args_hash`, `final_args_hash`, `reason`, `timestamp`, `source_channel` (Slack/Web/Webhook).
