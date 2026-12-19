# AI Engineering Agent Skills (`suhas6767nn67-commits/ai-engineering-skills`)

A production-grade, vendor-neutral suite of **28 portable Agent Skills** (`SKILL.md` + `references/`) covering the complete AI Engineering lifecycle—from LLM APIs and RAG to context engineering, orchestration, evals, security, observability, and Kubernetes inference infrastructure.

Every skill follows a strict, non-overlapping contract ([`templates/SKILL.template.md`](./templates/SKILL.template.md)), validated in CI by [`scripts/validate_skills.py`](./scripts/validate_skills.py), and packaged with thin zero-duplication manifests for multi-harness installation.

---

## Repository Layout

```text
.
├── skills/                         # 28 self-contained Agent Skills
│   └── <skill-slug>/
│       ├── SKILL.md                # Trigger frontmatter + imperative workflow + verification
│       ├── references/             # Deep checklists, rubrics, schemas & edge-case rules
│       ├── scripts/                # Pure-stdlib executable CLI helpers (where deterministic code wins)
│       └── assets/                 # Production policy, schema, workflow & fixture templates
├── skills.json                     # Machine-readable catalog of all 28 skills (CI-verified)
├── evals/trigger_cases.jsonl       # 32 competing-pair trigger evaluation prompts
├── tests/test_scripts.py           # Stdlib unittest suite executing all bundled scripts
├── AGENTS.md                       # Root entry instructions for autonomous coding agents
├── GEMINI.md                       # Root entry instructions for Gemini / Antigravity
├── gemini-extension.json           # Gemini CLI extension manifest -> ./skills
├── .claude-plugin/plugin.json      # Claude Code plugin manifest -> ./skills
├── .cursor-plugin/plugin.json      # Cursor plugin manifest -> ./skills
├── templates/SKILL.template.md     # Master SKILL.md authoring contract
├── scripts/validate_skills.py      # Frontmatter, link, script/asset, eval & overlap validator
├── .github/workflows/
│   └── validate-skills.yml         # CI workflow running validator + unittest on every push & PR
├── RELEASE-NOTES.md                # Release history (v1.1.0)
├── LICENSE                         # MIT License
└── README.md                       # Catalog & multi-harness installation guide
```

---

## Multi-Harness Installation

### GitHub CLI (`gh skill`)
```bash
# Install a single skill (swap slug for any of the 28 skills)
gh skill install suhas6767nn67-commits/ai-engineering-skills retrieval-engineering

# Preview before installing
gh skill preview suhas6767nn67-commits/ai-engineering-skills tool-calling
```

### Skills CLI (`npx skills`)
```bash
npx skills add suhas6767nn67-commits/ai-engineering-skills
```

### Antigravity (Workspace or Global)
```bash
# Project-local discovery (.agents/skills/)
git clone https://github.com/suhas6767nn67-commits/ai-engineering-skills.git
mkdir -p .agents/skills
cp -r ai-engineering-skills/skills/* .agents/skills/

# Global machine-local install
mkdir -p ~/.gemini/config/skills
cp -r ai-engineering-skills/skills/* ~/.gemini/config/skills/
```

### Claude Code
```bash
# Native plugin install (reads .claude-plugin/plugin.json)
claude plugin install github:suhas6767nn67-commits/ai-engineering-skills

# Or copy individual skills manually into .claude/skills/
mkdir -p .claude/skills
cp -r ai-engineering-skills/skills/model-evaluation .claude/skills/
```

### Cursor
```bash
# Copy skills into Cursor rules/skills or load via .cursor-plugin/plugin.json
mkdir -p .cursor/skills
cp -r ai-engineering-skills/skills/* .cursor/skills/
```

### Gemini CLI
```bash
# Native extension install (reads gemini-extension.json)
gemini extensions install https://github.com/suhas6767nn67-commits/ai-engineering-skills
```

### Codex CLI
```bash
# Copy skills into your Codex skills directory
mkdir -p ~/.codex/skills
cp -r ai-engineering-skills/skills/* ~/.codex/skills/
```

### GitHub Copilot CLI
```bash
# Install via GitHub skill registry or copy into .github/skills/
gh skill install suhas6767nn67-commits/ai-engineering-skills context-engineering
```

### OpenCode
```bash
# Copy into .opencode/skills/ inside your project or ~/.config/opencode/skills/
mkdir -p .opencode/skills
cp -r ai-engineering-skills/skills/* .opencode/skills/
```

---

## 28-Skill Manifest (Conflict-Aware Trigger Matrix)

See [`skills.json`](./skills.json) for the machine-readable catalog. Every skill pair stays strictly below `0.30` Jaccard description similarity (CI-enforced).

### Pillar 1 — LLM Interface, Contracts & Customization (7 Skills)

| Slug | Category | Distinct Trigger Condition |
| :--- | :--- | :--- |
| [`prompt-engineering`](./skills/prompt-engineering/SKILL.md) | LLM Interface | Authoring, refactoring, or compiling system/task prompts as parameterized signatures with versioned examples. |
| [`calling-llm-apis`](./skills/calling-llm-apis/SKILL.md) | LLM Interface | Implementing HTTP/SDK clients, streaming, auth, and vendor-neutral API wrappers against LLM endpoints. |
| [`building-chatbots`](./skills/building-chatbots/SKILL.md) | LLM Interface | Designing conversational chat UIs, thread/message state, streaming rendering, abort/retry UX, and tool-call displays. |
| [`using-langchain`](./skills/using-langchain/SKILL.md) | LLM Interface | Working inside LangChain/LangGraph repos—explicit state graphs, checkpointers, and abstraction audits. |
| [`fine-tuning-models`](./skills/fine-tuning-models/SKILL.md) | Customization | Preparing SFT/DPO datasets and training LoRA/QLoRA adapters when prompting and retrieval plateau. |
| [`structured-outputs`](./skills/structured-outputs/SKILL.md) | Contracts | Enforcing strict JSON Schema / grammar-constrained decoding and client-side semantic validation. |
| [`tool-calling`](./skills/tool-calling/SKILL.md) | Contracts | Designing external tool RPC specs (MCP tools, schemas, permissions, idempotency, retries, error envelopes). |

### Pillar 2 — Data, Retrieval, Context & Governance (7 Skills)

| Slug | Category | Distinct Trigger Condition |
| :--- | :--- | :--- |
| [`data-pipelines`](./skills/data-pipelines/SKILL.md) | Data | Ingesting, layout-parsing, OCR-ing, cleaning, chunking, and enriching raw documents before indexing. |
| [`vector-databases`](./skills/vector-databases/SKILL.md) | Data | Selecting, provisioning, indexing (HNSW/IVF/quantization), migrating, and tuning vector stores. |
| [`rag-basics`](./skills/rag-basics/SKILL.md) | Retrieval | Standing up an initial end-to-end document Q&A / RAG pipeline with verified citations and abstention. |
| [`retrieval-engineering`](./skills/retrieval-engineering/SKILL.md) | Retrieval | Upgrading retrieval via hybrid lexical+dense search, RRF fusion, ACL pre-filtering, and reranking. |
| [`context-engineering`](./skills/context-engineering/SKILL.md) | Context | Curating, serializing, budgeting, compacting, and retrieving runtime memory/history inside the attention window. |
| [`data-governance`](./skills/data-governance/SKILL.md) | Governance | Enforcing PII detection/redaction, retention, lineage (`OpenLineage`), policy-as-code (`OPA`/Rego), and audit logs. |
| [`human-in-the-loop`](./skills/human-in-the-loop/SKILL.md) | Governance | Designing async human approvals, edit/reject interrupts, escalation queues, webhook resumes, and review workflows. |

### Pillar 3 — Agents, Safety, Evaluation & Architecture (7 Skills)

| Slug | Category | Distinct Trigger Condition |
| :--- | :--- | :--- |
| [`ai-agents`](./skills/ai-agents/SKILL.md) | Agents | Designing a single bounded autonomous agent loop (tool selection, loop breakers, stopping criteria, MCP). |
| [`agent-orchestration`](./skills/agent-orchestration/SKILL.md) | Agents | Coordinating durable multi-step workflows, sub-agents, cross-service handoffs (A2A), and crash recovery. |
| [`guardrails-safety`](./skills/guardrails-safety/SKILL.md) | Safety | Adding programmable input/output rails, prompt-injection defenses (`OWASP LLM01:2025`), and red-teaming. |
| [`security`](./skills/security/SKILL.md) | Safety | Hardening auth (OAuth 2.1/DPoP/WIF), secrets, micro-VM sandboxes, supply chain, and `MITRE ATLAS` threat models. |
| [`model-evaluation`](./skills/model-evaluation/SKILL.md) | Quality | Designing offline/online eval datasets, component RAG metrics, calibrated LLM-as-a-judge, and error analysis. |
| [`cicd-for-ai`](./skills/cicd-for-ai/SKILL.md) | Quality | Wiring automated prompt/model/workflow PR gates, flake-tolerant repeats, and artifact/data versioning in CI/CD. |
| [`system-design`](./skills/system-design/SKILL.md) | Architecture | Architecting end-to-end scalable AI products—buy-vs-build, defensive UX, flywheels, and SLA/cost budgets. |

### Pillar 4 — Routing, Performance, Reliability & Infrastructure (7 Skills)

| Slug | Category | Distinct Trigger Condition |
| :--- | :--- | :--- |
| [`model-routing`](./skills/model-routing/SKILL.md) | Economics | Choosing models dynamically by task difficulty, capability tier, SLA, cache warmth, and provider failover. |
| [`latency-optimization`](./skills/latency-optimization/SKILL.md) | Performance | Reducing TTFT (prefill) and TPOT (decode) via prefix caching, FlashAttention, speculative decoding, and parallelism. |
| [`cost-optimization`](./skills/cost-optimization/SKILL.md) | Economics | Cutting cost per successful task using token budgets, prompt/KV/semantic caching, Batch APIs, and cascades. |
| [`reliability-engineering`](./skills/reliability-engineering/SKILL.md) | Resilience | Implementing deadlines, exponential backoff with jitter, circuit breakers, bulkheads, and retry-storm protection. |
| [`observability`](./skills/observability/SKILL.md) | Operations | Instrumenting OTLP traces, spans, token/cache/reasoning metrics, and events (`gen_ai.*` / OpenInference). |
| [`production-monitoring`](./skills/production-monitoring/SKILL.md) | Operations | Detecting live data/embedding drift, quality drops, refusal spikes, PII masking, and SLO incident alerts. |
| [`ai-infrastructure`](./skills/ai-infrastructure/SKILL.md) | Infrastructure | Deploying and scaling self-hosted serving on Kubernetes (`vLLM` stack, Gateway Inference Extension, KServe, KubeRay, Triton). |

---

## Contributing & Validation
1. Copy [`templates/SKILL.template.md`](./templates/SKILL.template.md) to `skills/<new-slug>/SKILL.md` (include `license: MIT` and keep `<= 120` lines).
2. Place bulky rubrics/schemas in `skills/<new-slug>/references/`.
3. Update `skills.json` and `README.md`.
4. Run validation and bundled script smoke tests locally before opening a PR:
   ```bash
   python scripts/validate_skills.py
   python -m unittest discover -s tests -v
   ```

## License
Released under the [MIT License](./LICENSE).
