#!/usr/bin/env python3
"""Validate skills/*/SKILL.md, bundled scripts/assets, skills.json sync, and trigger evals."""

from __future__ import annotations

import json
import py_compile
import re
import sys
from pathlib import Path

import yaml

REPO_ROOT = Path(__file__).resolve().parent.parent
SKILLS_DIR = REPO_ROOT / "skills"
SKILLS_JSON = REPO_ROOT / "skills.json"
TRIGGER_CASES = REPO_ROOT / "evals" / "trigger_cases.jsonl"

REQUIRED_SECTIONS = (
    "## When to Use",
    "## When NOT to Use",
    "## Required Inputs",
    "## Step-by-Step Workflow",
    "## Quality Checks",
    "## Failure Guardrails",
    "## Executable Verification",
    "## References",
)

MAX_LINES = 120
MAX_JACCARD = 0.30

HARDCODED_PATH_RE = re.compile(r"([A-Za-z]:[\\/]+Users[\\/]|/Users/|/home/)", re.IGNORECASE)
FRONTMATTER_RE = re.compile(r"^---\r?\n(.*?)\r?\n---\r?\n", re.DOTALL)
REF_LINK_RE = re.compile(r"\(\./(references/[^)#]+)")
# Match both markdown links (./scripts/foo.py) and bare command refs (scripts/foo.py or assets/bar.yml)
SUBPATH_REF_RE = re.compile(r"(?<![A-Za-z0-9_/-])(?:\./)?((?:scripts|assets)/[A-Za-z0-9_./-]+\.[A-Za-z0-9]+)")

STOPWORDS = {
    "the", "and", "for", "with", "use", "when", "not", "that", "this", "from",
    "into", "across", "such", "using", "adding", "building", "designing",
    "implementing", "configuring", "instead", "do", "or", "in", "of", "to",
    "on", "as", "by", "an", "a", "eg",
}


def tokenize(text: str) -> set[str]:
    return {
        tok
        for tok in re.findall(r"[a-z0-9]+", text.lower())
        if len(tok) > 2 and tok not in STOPWORDS
    }


def main() -> int:
    if not SKILLS_DIR.is_dir():
        print(f"ERROR: skills directory not found at {SKILLS_DIR}")
        return 1

    skill_dirs = sorted(p for p in SKILLS_DIR.iterdir() if p.is_dir())
    if not skill_dirs:
        print("ERROR: no skill directories found under skills/")
        return 1

    folder_slugs = {p.name for p in skill_dirs}
    errors: list[str] = []
    descriptions: dict[str, str] = {}
    licenses: dict[str, str] = {}
    max_lines_seen = 0
    ref_count = 0
    script_count = 0
    asset_count = 0
    py_compiled = 0

    for sdir in skill_dirs:
        slug = sdir.name
        skill_md = sdir / "SKILL.md"
        if not skill_md.is_file():
            errors.append(f"{slug}: missing SKILL.md")
            continue

        content = skill_md.read_text(encoding="utf-8")
        line_count = len(content.splitlines())
        max_lines_seen = max(max_lines_seen, line_count)
        if line_count > MAX_LINES:
            errors.append(f"{slug}: SKILL.md has {line_count} lines (must be <= {MAX_LINES})")

        fm_match = FRONTMATTER_RE.match(content)
        if not fm_match:
            errors.append(f"{slug}: missing or invalid YAML frontmatter block")
        else:
            try:
                fm = yaml.safe_load(fm_match.group(1))
            except yaml.YAMLError as exc:
                errors.append(f"{slug}: invalid YAML frontmatter ({exc})")
                fm = None

            if not isinstance(fm, dict):
                errors.append(f"{slug}: YAML frontmatter must be a mapping")
            else:
                name = fm.get("name")
                desc = fm.get("description")
                lic = fm.get("license")
                if name != slug:
                    errors.append(f"{slug}: frontmatter name={name!r} does not match folder slug")
                if not isinstance(desc, str) or not desc.strip():
                    errors.append(f"{slug}: frontmatter description is missing or empty")
                else:
                    descriptions[slug] = " ".join(desc.split())
                if lic != "MIT":
                    errors.append(f"{slug}: frontmatter license={lic!r} must be 'MIT'")
                else:
                    licenses[slug] = lic

        for section in REQUIRED_SECTIONS:
            if section not in content:
                errors.append(f"{slug}: missing required section '{section}'")

        # Check ./references/... links
        ref_links = REF_LINK_RE.findall(content)
        if not ref_links:
            errors.append(f"{slug}: no ./references/... links found")
        refs_root = (sdir / "references").resolve()
        for rel in ref_links:
            target = (sdir / rel).resolve()
            try:
                target.relative_to(refs_root)
            except ValueError:
                errors.append(f"{slug}: reference path escapes references/: {rel}")
                continue
            if not target.is_file() or target.stat().st_size == 0:
                errors.append(f"{slug}: broken or empty reference link ./{rel}")
            else:
                ref_count += 1

        # Check every scripts/... or assets/... reference inside SKILL.md exists on disk
        skill_root_resolved = sdir.resolve()
        seen_subpaths: set[str] = set()
        for rel in SUBPATH_REF_RE.findall(content):
            if rel in seen_subpaths:
                continue
            seen_subpaths.add(rel)
            target = (sdir / rel).resolve()
            try:
                target.relative_to(skill_root_resolved)
            except ValueError:
                errors.append(f"{slug}: path escapes skill directory: {rel}")
                continue
            if not target.is_file() or target.stat().st_size == 0:
                errors.append(f"{slug}: referenced file missing or empty: {rel}")
            elif rel.startswith("scripts/"):
                script_count += 1
            elif rel.startswith("assets/"):
                asset_count += 1

        # Compile-check all bundled Python scripts inside skills/<slug>/scripts/
        scripts_dir = sdir / "scripts"
        if scripts_dir.is_dir():
            for py_file in sorted(scripts_dir.rglob("*.py")):
                try:
                    py_compile.compile(str(py_file), doraise=True)
                    py_compiled += 1
                except py_compile.PyCompileError as exc:
                    rel_p = py_file.relative_to(REPO_ROOT).as_posix()
                    errors.append(f"{rel_p}: py_compile failed ({exc})")

        # Hardcoded personal path check across all Markdown files in skill folder
        for md_file in sorted(sdir.rglob("*.md")):
            text = md_file.read_text(encoding="utf-8")
            hit = HARDCODED_PATH_RE.search(text)
            if hit:
                rel_p = md_file.relative_to(REPO_ROOT).as_posix()
                errors.append(f"{rel_p}: hardcoded personal path detected ({hit.group(0)!r})")

    # Verify skills.json catalog stays strictly in sync with skills/*/SKILL.md
    if not SKILLS_JSON.is_file():
        errors.append("skills.json: missing root machine-readable catalog")
    else:
        try:
            catalog = json.loads(SKILLS_JSON.read_text(encoding="utf-8-sig"))
        except json.JSONDecodeError as exc:
            errors.append(f"skills.json: invalid JSON ({exc})")
            catalog = None

        if isinstance(catalog, dict) and isinstance(catalog.get("skills"), list):
            entries = catalog["skills"]
            by_name = {}
            for entry in entries:
                if not isinstance(entry, dict):
                    errors.append("skills.json: entry must be an object")
                    continue
                ename = entry.get("name")
                for req_k in ("name", "category", "path", "license", "description"):
                    if not entry.get(req_k):
                        errors.append(f"skills.json: entry {ename!r} missing required key {req_k!r}")
                if ename in by_name:
                    errors.append(f"skills.json: duplicate entry {ename!r}")
                by_name[ename] = entry

            json_slugs = set(by_name)
            for extra in sorted(json_slugs - folder_slugs):
                errors.append(f"skills.json: unknown skill not found on disk: {extra}")
            for missing in sorted(folder_slugs - json_slugs):
                errors.append(f"skills.json: missing skill from disk: {missing}")

            for slug in sorted(folder_slugs & json_slugs):
                entry = by_name[slug]
                expected_path = f"./skills/{slug}/SKILL.md"
                if entry.get("path") != expected_path:
                    errors.append(f"skills.json: {slug} path={entry.get('path')!r} expected {expected_path!r}")
                if entry.get("license") != licenses.get(slug):
                    errors.append(f"skills.json: {slug} license mismatch")
                if " ".join(str(entry.get("description", "")).split()) != descriptions.get(slug):
                    errors.append(f"skills.json: {slug} description out of sync with SKILL.md")
        else:
            errors.append("skills.json: root must be an object with a 'skills' array")

    # Validate evals/trigger_cases.jsonl if present (or fail if missing)
    trigger_count = 0
    if not TRIGGER_CASES.is_file():
        errors.append("evals/trigger_cases.jsonl: missing trigger evaluation fixture")
    else:
        for lineno, raw_line in enumerate(TRIGGER_CASES.read_text(encoding="utf-8-sig").splitlines(), start=1):
            raw_line = raw_line.strip()
            if not raw_line:
                continue
            trigger_count += 1
            try:
                case = json.loads(raw_line)
            except json.JSONDecodeError as exc:
                errors.append(f"evals/trigger_cases.jsonl:{lineno}: invalid JSON ({exc})")
                continue
            if not isinstance(case, dict):
                errors.append(f"evals/trigger_cases.jsonl:{lineno}: entry must be a JSON object")
                continue
            prompt = case.get("prompt")
            expected = case.get("expected_skill")
            if not isinstance(prompt, str) or not prompt.strip():
                errors.append(f"evals/trigger_cases.jsonl:{lineno}: missing or empty 'prompt'")
            if not isinstance(expected, str) or not expected.strip():
                errors.append(f"evals/trigger_cases.jsonl:{lineno}: missing or empty 'expected_skill'")
            elif expected not in folder_slugs:
                errors.append(f"evals/trigger_cases.jsonl:{lineno}: unknown expected_skill {expected!r}")
            rivals = case.get("rivals") or []
            if isinstance(rivals, list):
                for rival in rivals:
                    if rival not in folder_slugs:
                        errors.append(f"evals/trigger_cases.jsonl:{lineno}: unknown rival skill {rival!r}")

    # Pairwise Jaccard trigger-overlap check across all skill descriptions
    tokens = {slug: tokenize(desc) for slug, desc in descriptions.items()}
    slugs = sorted(descriptions)
    max_jaccard = 0.0
    max_pair = ("", "")
    for i, s1 in enumerate(slugs):
        for s2 in slugs[i + 1 :]:
            a, b = tokens[s1], tokens[s2]
            if not a or not b:
                continue
            score = len(a & b) / len(a | b)
            if score > max_jaccard:
                max_jaccard = score
                max_pair = (s1, s2)
            if score >= MAX_JACCARD:
                errors.append(
                    f"trigger overlap: {s1} <-> {s2} Jaccard={score:.3f} (must be < {MAX_JACCARD:.2f})"
                )

    print(
        f"SKILLS={len(skill_dirs)} | MAX_LINES={max_lines_seen} | REFS={ref_count} | "
        f"SCRIPT_REFS={script_count} | ASSET_REFS={asset_count} | PY_COMPILED={py_compiled} | "
        f"TRIGGER_CASES={trigger_count} | MAX_JACCARD={max_jaccard:.3f} ({max_pair[0]} <-> {max_pair[1]}) | "
        f"ERRORS={len(errors)}"
    )
    for err in errors:
        print(f"  FAIL: {err}")

    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
