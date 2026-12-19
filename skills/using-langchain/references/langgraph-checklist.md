# LangChain & LangGraph Refactoring Checklist

## When to Keep LangGraph vs. Drop to Plain Code
| Scenario | Recommendation |
| :--- | :--- |
| Linear 2-step prompt pipeline (extract → format) | Plain SDK code + typed validator (simpler, zero overhead) |
| Cyclic graph with checkpointing, `interrupt()`, and replay/time-travel | Keep LangGraph with durable checkpointer |
| Simple single-turn tool loop without durable pause/resume | Plain bounded `while` loop (`ai-agents`) |
| Multi-day enterprise workflow crossing microservices | Prefer durable workflow engine like Temporal (`agent-orchestration`) |

## Common State & Checkpoint Bugs
- **Overwrite bug:** Returning `{"items": [new_item]}` without an append reducer wipes prior items.
- **Thread collision:** Using raw user ID instead of `(tenant_id, conversation_id)` mixes histories across sessions.
- **Interrupt replay bug:** Putting non-idempotent side effects *before* `interrupt()` inside the same node re-executes the side effect when the node resumes from the top—always isolate `interrupt()` before the side effect or split into two nodes.
- **Version drift:** Pin exact minor versions of `langchain-core` and `langgraph`; check `docs.langchain.com/llms.txt` before copying older snippets.
