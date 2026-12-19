#!/usr/bin/env python3
"""Fine-tuning JSONL dataset validator (pure Python stdlib).

Checks:
  - Valid JSONL schema (conversational `messages` or raw `text` format)
  - Empty/missing assistant completions or malformed roles
  - Exact duplicate detection inside train/val splits
  - Train/validation overlap (data leakage) detection
  - Approximate character/token length percentiles and max-length outlier flags
  - Optional EOS token suffix check for `text` datasets

Exits non-zero if any critical error (schema, empty row, duplicate, or leakage) is found.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
from pathlib import Path

VALID_ROLES = {"system", "user", "assistant", "tool"}


def canonical_key(record: dict) -> tuple[str, str]:
    if "messages" in record and isinstance(record["messages"], list):
        norm = json.dumps(record["messages"], sort_keys=True, ensure_ascii=False)
        return "messages", hashlib.sha256(norm.encode("utf-8")).hexdigest()
    if "text" in record and isinstance(record["text"], str):
        norm = " ".join(record["text"].split())
        return "text", hashlib.sha256(norm.encode("utf-8")).hexdigest()
    return "unknown", ""


def record_char_len(record: dict, fmt: str) -> int:
    if fmt == "messages":
        return sum(len(str(m.get("content", ""))) for m in record["messages"] if isinstance(m, dict))
    if fmt == "text":
        return len(record["text"])
    return 0


def percentile(values: list[int], pct: float) -> int:
    if not values:
        return 0
    ordered = sorted(values)
    idx = max(0, min(len(ordered) - 1, math.ceil(pct / 100.0 * len(ordered)) - 1))
    return ordered[idx]


def inspect_split(
    path: Path,
    split_name: str,
    max_approx_tokens: int,
    eos_token: str | None,
) -> tuple[set[str], dict, list[str]]:
    errors: list[str] = []
    hashes: set[str] = set()
    dup_count = 0
    formats: set[str] = set()
    lengths: list[int] = []
    over_limit = 0
    count = 0

    for lineno, line in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), start=1):
        line = line.strip()
        if not line:
            continue
        count += 1
        try:
            rec = json.loads(line)
        except json.JSONDecodeError as exc:
            errors.append(f"{split_name}:{lineno}: invalid JSON ({exc})")
            continue
        if not isinstance(rec, dict):
            errors.append(f"{split_name}:{lineno}: row must be a JSON object")
            continue

        fmt, digest = canonical_key(rec)
        if fmt == "unknown":
            errors.append(f"{split_name}:{lineno}: row must contain 'messages' (list) or 'text' (str)")
            continue
        formats.add(fmt)

        if fmt == "messages":
            msgs = rec["messages"]
            if not msgs:
                errors.append(f"{split_name}:{lineno}: empty messages list")
                continue
            has_assistant = False
            for m_idx, msg in enumerate(msgs):
                if not isinstance(msg, dict):
                    errors.append(f"{split_name}:{lineno}: messages[{m_idx}] must be an object")
                    continue
                role = msg.get("role")
                content = msg.get("content")
                if role not in VALID_ROLES:
                    errors.append(f"{split_name}:{lineno}: invalid role {role!r}")
                if not isinstance(content, str) or not content.strip():
                    errors.append(f"{split_name}:{lineno}: messages[{m_idx}] has empty content")
                if role == "assistant" and isinstance(content, str) and content.strip():
                    has_assistant = True
            if not has_assistant:
                errors.append(f"{split_name}:{lineno}: missing non-empty assistant turn")
        else:
            txt = rec["text"]
            if not txt.strip():
                errors.append(f"{split_name}:{lineno}: empty text field")
                continue
            if eos_token and not txt.endswith(eos_token):
                errors.append(f"{split_name}:{lineno}: missing EOS suffix {eos_token!r}")

        if digest in hashes:
            dup_count += 1
        hashes.add(digest)

        clen = record_char_len(rec, fmt)
        approx_tok = math.ceil(clen / 4)
        lengths.append(approx_tok)
        if approx_tok > max_approx_tokens:
            over_limit += 1

    if count == 0:
        errors.append(f"{split_name}: dataset contains zero rows")
    if len(formats) > 1:
        errors.append(f"{split_name}: mixed formats detected ({sorted(formats)})")
    if dup_count > 0:
        errors.append(f"{split_name}: {dup_count} exact duplicate row(s) detected")

    stats = {
        "rows": count,
        "formats": sorted(formats),
        "duplicates": dup_count,
        "over_max_tokens": over_limit,
        "approx_tokens_p50": percentile(lengths, 50),
        "approx_tokens_p95": percentile(lengths, 95),
        "approx_tokens_max": max(lengths) if lengths else 0,
    }
    return hashes, stats, errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate fine-tuning JSONL train/val splits.")
    parser.add_argument("--train", required=True, type=Path, help="Path to train JSONL")
    parser.add_argument("--val", type=Path, help="Optional path to validation JSONL")
    parser.add_argument("--max-tokens", type=int, default=4096, help="Approx token threshold (chars/4)")
    parser.add_argument("--eos-token", help="Optional required EOS suffix for raw text datasets")
    parser.add_argument("--json", action="store_true", help="Emit JSON report")
    args = parser.parse_args(argv)

    if not args.train.is_file():
        print(f"ERROR: train file not found: {args.train}", file=sys.stderr)
        return 2

    train_hashes, train_stats, errors = inspect_split(args.train, "train", args.max_tokens, args.eos_token)
    report: dict = {"train": train_stats, "leakage_count": 0}

    if args.val:
        if not args.val.is_file():
            print(f"ERROR: val file not found: {args.val}", file=sys.stderr)
            return 2
        val_hashes, val_stats, val_errors = inspect_split(args.val, "val", args.max_tokens, args.eos_token)
        errors.extend(val_errors)
        overlap = len(train_hashes & val_hashes)
        report["val"] = val_stats
        report["leakage_count"] = overlap
        if overlap > 0:
            errors.append(f"leakage: {overlap} identical row(s) shared between train and val")

    report["errors"] = errors
    report["ok"] = len(errors) == 0

    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print(
            f"TRAIN: rows={train_stats['rows']} dups={train_stats['duplicates']} "
            f"p50={train_stats['approx_tokens_p50']}tok p95={train_stats['approx_tokens_p95']}tok "
            f"max={train_stats['approx_tokens_max']}tok over_limit={train_stats['over_max_tokens']}"
        )
        if "val" in report:
            vs = report["val"]
            print(
                f"VAL:   rows={vs['rows']} dups={vs['duplicates']} "
                f"p50={vs['approx_tokens_p50']}tok p95={vs['approx_tokens_p95']}tok "
                f"max={vs['approx_tokens_max']}tok over_limit={vs['over_max_tokens']}"
            )
            print(f"LEAKAGE={report['leakage_count']}")
        print(f"ERRORS={len(errors)}")
        for err in errors:
            print(f"  FAIL: {err}")

    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
