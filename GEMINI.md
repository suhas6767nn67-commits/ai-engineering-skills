# GEMINI.md

This workspace is the **AI Engineering Agent Skills** suite (`28` skills under `./skills/<slug>/SKILL.md`, indexed in [`skills.json`](./skills.json)).

## Instructions for Gemini & Antigravity Agents
1. **Match Before Acting:** Before implementing or reviewing AI/LLM workflows, consult [`skills.json`](./skills.json) and activate the matching skill's `./skills/<slug>/SKILL.md`.
2. **Progressive Disclosure:** Do not preload all 28 skills into context. Load only the matched `SKILL.md`, and read its linked `./references/*.md` file when detailed rubrics, schemas, or edge-case matrices are needed.
3. **Honor Skill Boundaries:** Follow each skill's `When NOT to Use` exclusions to avoid trigger ambiguity.
4. **Verify Every Change:** Run each skill's `Executable Verification` step. When editing this repository itself, run `python scripts/validate_skills.py` and confirm zero errors.
