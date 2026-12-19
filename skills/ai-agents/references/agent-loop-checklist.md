# Single-Agent Loop & Stop-Condition Checklist

## Workflow vs. Agent Decision Rule (Anthropic Pattern)
- **Deterministic code / prompt chaining:** Known fixed sequence of subtasks.
- **Router:** Clear mutually exclusive intents dispatching to specialized prompts/models.
- **Parallelization:** Independent subtasks (map/reduce, voting/checks) that benefit from concurrency.
- **Autonomous agent loop:** Open-ended tasks where the number and order of tool calls depend on runtime feedback (e.g., debugging code, multi-step research).

## Mandatory Loop Guard Constants
```text
max_steps                # e.g., 8–20 for interactive tasks
max_consecutive_errors   # e.g., 2–3 before stop/escalate
max_identical_calls      # e.g., 2 identical (tool, args_hash) tuples
max_total_tokens         # hard input + output + reasoning cap
max_wall_seconds         # hard request/job deadline
```

## Trajectory Eval Signals (Beyond Final Answer)
- Task completion status accuracy (did it stop honestly when blocked?)
- Tool selection precision & redundant-call ratio
- Policy / permission boundary violations (must be `0`)
- Median & p95 cost/tokens per *successful* completion
