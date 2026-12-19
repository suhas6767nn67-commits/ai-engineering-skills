# Release Notes

## v1.0.0 — 28 Portable AI Engineering Agent Skills (Multi-Harness Edition)

Initial public release of [`suhas6767nn67-commits/ai-engineering-skills`](https://github.com/suhas6767nn67-commits/ai-engineering-skills): **28 production-grade, vendor-neutral Agent Skills** packaged with thin zero-duplication manifests for **Antigravity, Gemini CLI, Claude Code, Cursor, Codex CLI, Copilot CLI, and OpenCode**, backed by automated GitHub Actions CI validation.

### Highlights
- **28 complete skills** (`skills/<slug>/SKILL.md` + `skills/<slug>/references/*.md` — 56 skill files, each `SKILL.md` <= 120 lines).
- **Zero trigger collisions** (automated pairwise Jaccard check strictly `< 0.30` across all 378 pairs).
- **Multi-harness native packaging**: root `AGENTS.md`, `GEMINI.md`, machine-readable `skills.json`, `gemini-extension.json`, `.claude-plugin/plugin.json`, and `.cursor-plugin/plugin.json` pointing straight to `./skills`.
- **Automated CI validation**: `scripts/validate_skills.py` + `.github/workflows/validate-skills.yml` checking YAML frontmatter (`name`, `description`, `license: MIT`), folder-slug match, all 8 required sections, line budget (`<= 120`), `./references/` links, `skills.json` sync, trigger overlap, and zero hardcoded personal paths.

### The 4 Skill Pillars (28 Skills Total)
1. **LLM Interface, Contracts & Customization (7):** `prompt-engineering`, `calling-llm-apis`, `building-chatbots`, `using-langchain`, `fine-tuning-models`, `structured-outputs`, `tool-calling`
2. **Data, Retrieval, Context & Governance (7):** `data-pipelines`, `vector-databases`, `rag-basics`, `retrieval-engineering`, `context-engineering`, `data-governance`, `human-in-the-loop`
3. **Agents, Safety, Evaluation & Architecture (7):** `ai-agents`, `agent-orchestration`, `guardrails-safety`, `security`, `model-evaluation`, `cicd-for-ai`, `system-design`
4. **Routing, Performance, Reliability & Infrastructure (7):** `model-routing`, `latency-optimization`, `cost-optimization`, `reliability-engineering`, `observability`, `production-monitoring`, `ai-infrastructure`

### Quick Install
```bash
# GitHub CLI
gh skill install suhas6767nn67-commits/ai-engineering-skills retrieval-engineering

# Skills CLI
npx skills add suhas6767nn67-commits/ai-engineering-skills
```

Released under the [MIT License](./LICENSE).
