# Chat UX State Machine & Rendering Safety Checklist

## Explicit UI States
| State | Required UI Signal | Allowed User Actions |
| :--- | :--- | :--- |
| `idle` | Active composer | Send, upload allowed files, switch thread |
| `submitting` | Optimistic user turn + spinner; deduped submit | Cancel |
| `streaming` | Live progressive text + visible Stop button | Cancel (aborts backend) |
| `tool_pending` | Clear indicator showing tool name & sanitized summary | Cancel (if safe) |
| `awaiting_approval` | Explicit Approve / Edit / Reject card with action blast radius | Approve, Edit, Reject |
| `cancelled` | Badge noting partial/stopped response | Retry / Continue / Edit |
| `error` | Explicit failure reason (no raw stack traces/secrets) + Retry button | Retry, Edit, Copy |

## Security & Trust Rules
- Never enable `dangerouslyAllowRawHtml` / unescaped HTML in markdown renderers.
- Restrict auto-rendered images to allowlisted origins (blocks Markdown `![x](https://attacker.tld?secret=...)` exfiltration).
- Never trust client-supplied `role: "system"` messages or `thread_id` without server-side validation.
- Apply upload MIME/size limits and parse untrusted attachments asynchronously outside the chat request thread.
