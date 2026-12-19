# Context Budgeting, Event Serialization & Compaction Rules

## Recommended Slot Allocation (Example Budget: 16K Effective Signal)
| Slot | Typical Share | Ordering | Compaction Policy |
| :--- | :---: | :--- | :--- |
| Static System + Tool Specs | 15–25% | First (cached prefix) | Never mutate per turn; load only needed tools |
| Structured State / Active Constraints | 5–10% | Top or right before final ask | Deterministic JSON/YAML (never prose-summarized) |
| Retrieved Evidence / RAG | 25–35% | Middle-high with explicit `<source>` tags | Cap count, deduplicate, drop low-score chunks |
| Compacted Older History | 10–15% | Before recent turns | Preserve key IDs, decisions, approvals, unresolved issues |
| Recent Raw Events / Tool Calls | 20–30% | Last (recency zone) | Project huge tool outputs to essential fields immediately |

## 12-Factor Agents Factor 3 Serializer Pattern
```text
<event type="user_request">Deploy backend v1.2.3</event>
<event type="list_git_tags_result">tags: [v1.2.3, v1.2.2]</event>
<event type="error_summary">Timeout reaching deploy API (attempt 1); retried cleanly</event>
```
- **Rule:** Keep *what you store* (full audit log) distinct from *what you pass to the LLM* (dense, redacted, high-signal view).

## OTel GenAI Memory Telemetry Alignment
`gen-ai-memory-records.json` models `MemoryRecord` items with `id`, `content`, `metadata`, and `score`. Always mask sensitive content before telemetry export.
