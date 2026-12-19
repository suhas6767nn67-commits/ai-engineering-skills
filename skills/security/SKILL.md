---
name: security
description: >-
  Hardens AI system infrastructure and execution boundaries—authentication and
  authorization (OAuth 2.1, MCP Enterprise-Managed Auth, DPoP, Workload
  Identity), secrets management, isolated micro-VM sandboxing (e.g., E2B),
  supply-chain checks (OpenSSF Scorecard), and threat modeling (MITRE ATLAS).
  Use when securing agent runtime boundaries, auth flows, code execution, or
  dependencies. Do NOT use for prompt-injection/content rails (use
  guardrails-safety) or PII redaction/lineage (use data-governance).
license: MIT
---

# AI Security

## When to Use
- Threat-modeling an AI/agent system for **data exfiltration** risks (especially the *lethal trifecta*: private data + untrusted content + external communication).
- Implementing MCP/agent authentication & authorization (`OAuth 2.1`, Client Credentials, Enterprise-Managed Auth, experimental DPoP/WIF).
- Sandboxing AI-generated code, shell execution, or untrusted browser/tool runs inside isolated micro-VMs (e.g., Firecracker/E2B).
- Hardening secrets handling, SSRF/egress controls, and open-source supply-chain posture (`OpenSSF Scorecard`).

## When NOT to Use
- Tuning prompt-injection classifiers, NeMo Guardrails, or jailbreak red-team suites — use `guardrails-safety` instead.
- Implementing PII anonymization, OpenLineage, or GDPR deletion cascades — use `data-governance` instead.
- Configuring Kubernetes inference routing/autoscaling — use `ai-infrastructure` instead.

## Required Inputs
- Full trust-boundary diagram (private data access, untrusted input sources, outbound network/tool capabilities).
- Execution needs (does the agent execute generated code, browse external sites, or call internal APIs?).
- Identity provider / secret manager constraints and dependency/container registry policies.

## Step-by-Step Workflow
1. **Audit for the Lethal Trifecta First:** Check whether any single agent holds **(a) access to private data**, **(b) exposure to untrusted external content**, and **(c) ability to communicate/exfiltrate externally**. Break at least one leg architecturally (e.g., split untrusted reader from privileged writer, or restrict egress).
2. **Isolate Code & Tool Execution in Ephemeral Sandboxes:** Run AI-generated code or shell commands strictly inside ephemeral micro-VM / hardened sandbox runtimes (e.g., E2B Firecracker micro-VMs)—never on the host OS, API container, or shared multi-tenant filesystem. Set CPU/RAM/time limits, read-only root where feasible, and explicit egress allowlists.
3. **Harden Service & MCP Authorization:** Use short-lived scoped tokens via OAuth 2.1 / Client Credentials / Workload Identity Federation (align with MCP `ext-auth` extensions). Bind tokens strictly to intended audience/resource—never pass ambient developer/admin tokens into agent runtimes.
4. **Eliminate Secret Exposure:** Inject secrets strictly inside server-side tool executors outside the LLM context window and sandbox env unless strictly scoped and ephemeral. Rotate keys, enable secret scanning in CI, and scrub headers/tokens from all traces.
5. **Map Controls to MITRE ATLAS:** Tag identified risks against canonical `MITRE ATLAS` (`v5.6.0`+) tactics/techniques (`AML.TA*`, `AML.T*`) to maintain auditable threat-model coverage beyond generic appsec checklists.
6. **Verify Supply Chain & Dependencies:** Run `OpenSSF Scorecard` and pin container digests/lockfiles for ML packages, custom model weights (check format safety—avoid untrusted `pickle`!), and MCP servers.

## Quality Checks
- [ ] No single agent combines unrestricted private data + untrusted content + arbitrary outbound egress.
- [ ] Untrusted/AI-generated code executes exclusively inside ephemeral isolated sandboxes with hard egress & resource caps.
- [ ] Zero ambient long-lived secrets or admin tokens live in LLM context, sandbox env, or repo files.
- [ ] Remote MCP servers enforce scoped OAuth 2.1 / short-lived auth (`ext-auth` compatible).
- [ ] Model weight loaders reject unsafe arbitrary `pickle` deserialization (prefer `safetensors`).

## Failure Guardrails
- **Docker Container != Hard Security Boundary for Untrusted AI Code:** Shared kernel containers expose escape/metadata-endpoint risks—prefer micro-VMs (Firecracker) and block cloud metadata IPs (`169.254.169.254`).
- **Untrusted MCP Server Supply Chain:** Installing unpinned `npx`/`uvx` third-party MCP servers executes arbitrary code with user privileges—pin versions, inspect source, and isolate permissions.
- **Unrestricted Outbound Egress:** Letting sandboxes or tools curl arbitrary domains turns any indirect injection into instant data exfiltration—use default-deny egress allowlists.
- **Arbitrary Pickle Loading:** Loading untrusted `.pt`/`.bin`/`.pkl` checkpoints executes arbitrary code on `torch.load()`—require `safetensors` or `weights_only=True`.

## Executable Verification
```bash
# Audit repository supply-chain security posture (set GITHUB_AUTH_TOKEN in env)
docker run --rm -e GITHUB_AUTH_TOKEN ghcr.io/ossf/scorecard --repo=github.com/<org>/<repo>
# Run sandbox isolation smoke tests (assert metadata IP blocked, egress denied, secret absent)
pytest tests/test_sandbox_security.py -v
```
- **Pass criteria:** Sandbox cannot reach `169.254.169.254` or non-allowlisted hosts, host filesystem/secrets are unreadable, resource caps kill runaway processes, and no high-severity Scorecard / secret-scan blockers remain.

## References
- [Lethal Trifecta, MCP Auth Extensions & MITRE ATLAS Checklist](./references/security-checklist.md)
