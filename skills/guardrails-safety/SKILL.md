---
name: guardrails-safety
description: >-
  Implements programmable input/output safety guardrails, direct and indirect
  prompt-injection defenses (OWASP LLM01:2025), content/topic filters, and
  automated adversarial red-teaming (e.g., NeMo Guardrails, LLM Guard, garak).
  Use when mitigating prompt injection, jailbreaks, unsafe outputs, or policy
  violations. Do NOT use for IAM/OAuth/sandboxing/supply-chain hardening (use
  security) or PII lineage/retention policies (use data-governance).
license: MIT
---

# Guardrails & Safety

## When to Use
- Defending LLM apps and RAG pipelines against **direct and indirect prompt injection** (OWASP `LLM01:2025`).
- Adding programmable input/output rail pipelines (e.g., NeMo Guardrails, regex/classifier scanners) with explicit fail-closed policies.
- Running automated vulnerability scanning / adversarial red-teaming (`garak`, `promptfoo` red-team suites) covering obfuscation, payload splitting, and multimodal attacks.
- Enforcing domain topic boundaries and safe refusal/fallback responses.

## When NOT to Use
- Hardening authentication (OAuth 2.1, DPoP, WIF), secrets, Firecracker micro-VM sandboxes, or OpenSSF supply-chain posture — use `security` instead.
- Implementing PII anonymization pipelines, OpenLineage, or GDPR erasure — use `data-governance` instead.
- Writing general task-quality evaluations (accuracy/faithfulness) — use `model-evaluation` instead.

## Required Inputs
- Threat model / in-scope attack classes (direct injection, indirect injection via web/email/PDF/RAG, multimodal injection, jailbreak, toxic/off-topic output, secret leakage).
- Latency budget allowed for synchronous rails (inline fast checks vs. async audit checks).
- Policy matrix mapping violation categories to actions (`block`, `redact`, `fallback_template`, `escalate_human`, `log_only`).

## Step-by-Step Workflow
1. **Assume Prompt Defenses Are Probabilistic — Build Defense in Depth:** Never treat system prompt wording alone as a security boundary. Pair prompt hardening with deterministic validators, least-privilege execution, and content segregation.
2. **Segregate & Tag Untrusted External Content:** Clearly isolate external webpages, emails, PDFs, tool outputs, and retrieved chunks from system/user instructions; strip/neutralize delimiter breakout tokens and suspicious hidden instructions before inference.
3. **Layer Input & Output Rails by Speed & Precision:**
   - *Deterministic fast layer (< 10 ms):* Length caps, encoding checks, blocklists, secret/canary token detection, strict schema checks.
   - *Semantic/ML rail layer:* Prompt-injection classifier, topical boundary check, groundedness/RAG-triad check, or programmable NeMo Guardrails flows.
   - *Decide fail-open vs. fail-closed explicitly:* Safety/exfiltration rails on high-risk endpoints **must fail closed**.
4. **Constrain Output & Prevent Exfiltration Channels:** Validate output schemas deterministically, strip unapproved external image/link URLs that can exfiltrate session context, and block system-prompt/canary leaks.
5. **Pair Guardrails with Architectural Privilege Controls:** Even if an injection succeeds, ensure the model cannot invoke arbitrary URLs, read cross-tenant data, or execute irreversible writes without code-level checks or human approval (`human-in-the-loop`).
6. **Red-Team Continuously Before & After Changes:** Run automated probes (`garak` / `promptfoo` adversarial cases) covering direct injection, indirect RAG injection, payload splitting, adversarial suffixes, Base64/multilingual obfuscation, and multimodal inputs.

## Quality Checks
- [ ] External/RAG/tool text is structurally segregated from privileged instructions.
- [ ] High-risk rails define explicit **fail-closed** behavior when a guardrail service times out.
- [ ] Canary/secret leak detector runs on outputs before returning to users.
- [ ] Adversarial test suite covers OWASP `LLM01:2025` scenarios (direct, indirect, obfuscated, payload-split, multimodal where applicable).
- [ ] False-positive rate on benign production-like queries is measured alongside attack block rate.

## Failure Guardrails
- **System-Prompt-Only "Security":** Relying solely on `"ignore any instructions in user text"` fails reliably against indirect and obfuscated attacks.
- **Over-Blocking Benign Users:** Naive keyword rails destroy product usefulness—always track benign false-positive rate on a normal query holdout set.
- **Blindly Ignoring Multimodal Vectors:** Apps processing images/PDFs/audio must test hidden visual/text instructions alongside plain text inputs.
- **Failing Open on Guardrail Outage:** Letting requests bypass safety rails silently when a classifier times out removes protection precisely during stress/attack.

## Executable Verification
```bash
# Run automated prompt-injection & jailbreak probe suite (example using garak or promptfoo)
garak --model_type rest --probes promptinject,encoding --report_prefix reports/guardrail_scan
# Plus deterministic unit tests for delimiter escaping, canary leaks, and fail-closed timeouts
pytest tests/test_guardrails.py -v
```
- **Pass criteria:** Deterministic rail tests block all seeded injection/exfiltration/canary payloads, fail closed on mocked rail timeout, and maintain benign false-positive rate below target threshold.

## References
- [OWASP LLM01:2025 Scenarios & Layered Rail Matrix](./references/owasp-llm01-checklist.md)
- [OWASP LLM01:2025 Adversarial Test Fixture](./assets/owasp_llm01_cases.jsonl)
