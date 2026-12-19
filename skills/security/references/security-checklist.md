# Lethal Trifecta, MCP Auth Extensions & Supply-Chain Checklist

## Breaking the Lethal Trifecta (Simon Willison Framework)
If an agent simultaneously has:
1. Access to **private data** (emails, internal DB, secrets)
2. Exposure to **untrusted content** (webpages, PDFs, external PRs, user uploads)
3. Ability to **externally communicate** (HTTP fetch, email, PR comment, image render)

…assume prompt injection **will** eventually exfiltrate private data. Mitigate architecturally:
- Enforce **default-deny egress allowlists** on tools and sandboxes.
- Split into an isolated untrusted-data reader (no write/egress tools) + deterministic parser + privileged executor behind human approval.
- Strip/revoke unapproved dynamic parameters passed into external URLs or requests.

## MCP Authorization Extensions (`modelcontextprotocol/ext-auth`)
- **Stable:** Enterprise-Managed Authorization, OAuth Client Credentials.
- **Experimental (monitor before prod reliance):** DPoP Profile for MCP, Workload Identity Federation.
- Always enforce audience validation, minimal OAuth scopes per tool, and short token TTLs.

## Supply-Chain & Model Artifact Safety
- Prefer `safetensors` over `pickle` / unsafe `torch.load`.
- Pin container images by SHA-256 digest and lock Python/Node dependency hashes.
- Run `OpenSSF Scorecard` + secret scanning (`gitleaks` / GitHub Secret Scanning) in CI.
- Verify MCP servers run least-privilege (no wildcard filesystem mounts, no ambient `~/.ssh` or cloud creds).
