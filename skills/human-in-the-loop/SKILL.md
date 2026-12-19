---
name: human-in-the-loop
description: >-
  Designs asynchronous human approval gates, edit/reject interrupts, escalation
  queues, durable pause-and-resume webhooks, and human review/annotation
  workflows for AI agents. Use when protecting irreversible side effects or
  collecting structured human judgments (12-Factor Agents Factor 7, LangGraph
  interrupts, HumanLayer, Label Studio). Do NOT use for general chat UI layout
  (use building-chatbots) or general agent loops (use ai-agents).
license: MIT
---

# Human-in-the-Loop

## When to Use
- Gating irreversible or high-blast-radius actions (money transfers, emails, production deploys, deletions, policy exceptions).
- Designing async `pause -> persist -> notify -> webhook resume` workflows so workers never block waiting on humans.
- Building edit-before-execute approval payloads (`approve`, `edit`, `reject`, `escalate`) with timeout/SLA handling.
- Standing up structured human review queues or preference-labeling workflows (e.g., Label Studio) feeding evals/fine-tuning.

## When NOT to Use
- Rendering a basic chat composer and streaming messages — use `building-chatbots` instead.
- Orchestrating autonomous multi-agent retries without human gates — use `agent-orchestration` instead.
- Writing static system prompt instructions — use `prompt-engineering` instead.

## Required Inputs
- Action risk matrix defining which tools require approval vs. auto-execute vs. hard deny.
- Delivery channel(s) for human review (web queue, Slack/Teams, email webhook) and response SLA / expiration policy.
- Authorized approver roles (RBAC) and audit fields (`approver_id`, `decision`, `edited_args`, `timestamp`, `reason`).

## Step-by-Step Workflow
1. **Classify Actions by Reversibility & Blast Radius:** Auto-allow low-risk read-only actions; require explicit human approval for irreversible writes, external communications, privilege changes, or low-confidence thresholds.
2. **Model Human Contact as a Typed Tool Call (Outer-Loop Pattern):** Emit a structured request (e.g., `RequestHumanInput` with `intent`, `question`, `context`, `options: {urgency, format, choices}`) containing the *exact* pending tool arguments and blast-radius summary—never ask humans to approve a vague summary hiding the real payload.
3. **Persist State & Release the Worker:** Save full execution state atomically (`thread_id` + pending action hash + expiry), dispatch the async notification, and **return/exit cleanly**. Never block HTTP/queue workers waiting on a human.
4. **Authenticate & Validate Resume Callbacks:** Verify webhook signature and approver RBAC before resuming. Bind approval cryptographically to the **exact pending action payload hash** so stale or tampered approvals cannot execute altered arguments.
5. **Handle All 4 Human Decisions + Timeout:** Support `approve`, `edit` (re-validate edited arguments against schema/policy!), `reject` (with feedback fed back into context), and `timeout/expire` (fail safe—never default to auto-approve on timeout!).
6. **Record Feedback Into the Improvement Loop:** Persist approval/edit/reject diffs with reviewer ID and reason for audit logs, golden eval fixtures, and optional preference training.

## Quality Checks
- [ ] Zero worker threads/HTTP connections block waiting for human input.
- [ ] Approval card displays the *exact* arguments and blast radius of the pending irreversible action.
- [ ] Resume endpoint verifies webhook/user auth AND matches the pending action payload hash.
- [ ] Timeout/expiry fails closed (cancels or escalates—never auto-approves).
- [ ] Side effects sit strictly *after* the interrupt gate (no duplicate execution on checkpoint replay).

## Failure Guardrails
- **Approve-on-Timeout Trap:** Auto-executing a production write because no human responded turns an outage/vacation into a breach—always fail closed.
- **Approval Fatigue:** Triggering approval popups for harmless read-only calls trains reviewers to rubber-stamp `"Approve"` blindly—gate strictly by risk.
- **TOCTOU Payload Swap:** Re-asking the LLM after approval without locking the approved argument hash allows prompt drift or injection to alter what actually executes.
- **Replay Side-Effect Bug:** Putting a non-idempotent API call before `interrupt()` inside the same node causes it to run twice on resume—isolate interrupts cleanly before side effects.

## Executable Verification
```bash
# Test pause -> serialize -> reject/edit/approve webhook -> expire fail-closed flow
pytest tests/test_hitl_workflow.py -v
```
- **Pass criteria:** Pending action pauses and exits worker; tampered/unauthorized resume returns `401`/`403`; mismatched payload hash rejects; timeout transitions to `expired` without executing side effect; valid `approve` executes action **exactly once**.

## References
- [HITL Risk Tiers, Payload Contract & Audit Checklist](./references/hitl-checklist.md)
