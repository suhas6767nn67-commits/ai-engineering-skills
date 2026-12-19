# AGENTS.md

This repository provides **28 portable, vendor-neutral AI Engineering Agent Skills** under `./skills/<slug>/SKILL.md`, indexed in [`skills.json`](./skills.json).

## Agent Routing Rule
Before writing, reviewing, or architecting AI/LLM system code:
1. Scan [`skills.json`](./skills.json) (or [`README.md`](./README.md)) to match the user's task against the 28 skill trigger descriptions.
2. Activate only the specific matching skill(s)—read `./skills/<slug>/SKILL.md` first, and load `./skills/<slug>/references/*.md` on demand (progressive disclosure).
3. Respect each skill's **When NOT to Use** boundaries so adjacent skills do not collide (e.g., `rag-basics` vs. `retrieval-engineering`, `ai-agents` vs. `agent-orchestration`, `guardrails-safety` vs. `security`, `observability` vs. `production-monitoring`).
4. Always execute or propose the skill's **Executable Verification** check before claiming completion.

## Modifying Skills in This Repository
- Follow [`templates/SKILL.template.md`](./templates/SKILL.template.md).
- Keep every `SKILL.md` concise (`<= 120` lines) with `license: MIT` in YAML frontmatter.
- Update [`skills.json`](./skills.json) and [`README.md`](./README.md) whenever adding, removing, or changing a skill's description.
- Run `python scripts/validate_skills.py` and confirm `EXIT=0` before committing.
