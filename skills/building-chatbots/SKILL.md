---
name: building-chatbots
description: >-
  Designs and implements conversational web/app interfaces, thread and message
  state machines, token streaming rendering, cancellation/retry UX, and rich
  tool-call displays. Use when building chat frontends (e.g., React/assistant-ui,
  Vercel AI SDK UI hooks, Chainlit) or chat session persistence APIs. Do NOT
  use for backend agent loops (use ai-agents) or API client wrappers (use
  calling-llm-apis).
license: MIT
---

# Building Chatbots

## When to Use
- Building a streaming chat UI with thread history, message branching, editing, or regeneration.
- Rendering structured assistant parts (markdown, code blocks, citations, tool invocations, pending approvals).
- Connecting frontend chat hooks (`useChat` / headless UI primitives) to a streaming backend endpoint.
- Designing defensive chat UX for slow generation, errors, partial streams, and user cancellation.

## When NOT to Use
- Designing autonomous reasoning/tool loops or stopping policies — use `ai-agents` instead.
- Implementing raw provider HTTP/SDK clients or auth — use `calling-llm-apis` instead.
- Designing multi-step approval workflows/webhooks outside chat — use `human-in-the-loop` instead.

## Required Inputs
- Target UI stack (TypeScript/React headless primitives like `assistant-ui` + AI SDK, Python UI like Chainlit, or mobile/custom).
- Message persistence store and multi-tenant authorization rules (`thread_id` scoped to authenticated user).
- Required interactive capabilities (file uploads, inline citations, tool-call indicators, feedback buttons, regenerate/edit).

## Step-by-Step Workflow
1. **Model Structured Message Parts:** Store messages as typed ordered parts (`text`, `reasoning`, `tool_call`, `tool_result`, `file`, `citation`, `error`) rather than flat markdown strings—enabling safe rendering and clean replay.
2. **Decouple Transport from UI Components:** Use headless chat primitives and a dedicated streaming protocol adapter so UI components stay independent of the backend agent framework or LLM SDK.
3. **Implement Complete Stream Lifecycle States:** Explicitly design and render `idle`, `submitting`, `streaming`, `tool_pending`, `awaiting_approval`, `cancelled`, and `error` states. Provide a working **Stop/Cancel** button wired to `AbortController`.
4. **Harden Untrusted Markdown & HTML Rendering:** Sanitize all rendered model output (`DOMPurify` / safe markdown AST without raw HTML execution), neutralize suspicious image/link exfiltration vectors, and force `rel="noopener noreferrer"` on external links.
5. **Persist & Scope Threads Server-Side:** Authorize every thread read/write against the authenticated user/tenant ID on the server. Support idempotent message submission (client message ID) to prevent duplicate turns on retry/refresh.
6. **Build Defensive UX & Feedback Loops:** Display source citations with deep links, show visible tool-execution indicators, let users copy/edit/retry failed turns cleanly, and wire thumbs-up/down + edit diffs into evaluation logging.

## Quality Checks
- [ ] Messages use typed part arrays, not raw concatenated strings.
- [ ] Stop/Cancel immediately aborts client rendering AND upstream server generation.
- [ ] Raw HTML/JS emitted by the model cannot execute (XSS-safe markdown pipeline).
- [ ] Thread endpoints verify user ownership (`403`/`404` on cross-tenant `thread_id`).
- [ ] Reloading the page restores persisted history cleanly without duplicate messages.

## Failure Guardrails
- **Markdown XSS & Image Exfiltration:** Never render unsanitized HTML or auto-load arbitrary external image URLs emitted by an LLM (classic indirect prompt injection exfiltration channel).
- **Double-Send on Slow Networks:** Disable or deduplicate sends by idempotency key while a submission is in flight.
- **Silent Mid-Stream Failure:** Never show a truncated response as completed; render an explicit retryable error state when a stream ends abnormally.
- **State Desync on Refresh:** Persist finalized assistant turns atomically on completion (and partial state clearly marked if aborted).

## Executable Verification
```bash
# Typecheck / lint / build chat UI (adapt to project runner)
npm run build && npm test -- --run
# Or for Python/Chainlit apps:
pytest tests/test_chat_handlers.py -v
```
- **Pass criteria:** Build passes cleanly; manual/E2E smoke check confirms streaming token render, Stop button aborts stream, XSS payload `<img src=x onerror=alert(1)>` renders inertly as text, and page reload restores exact thread state.

## References
- [Chat UX State Machine & Rendering Safety Checklist](./references/chat-ux-checklist.md)
