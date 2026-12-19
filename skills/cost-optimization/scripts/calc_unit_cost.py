#!/usr/bin/env python3
"""Unit-economics calculator for LLM JSONL traces (pure Python stdlib).

Computes cost per successful completed task including input, cache_read,
cache_write, output, reasoning tokens, and failed/retry call spend.

Expected JSONL trace row format:
  {
    "task_id": "t1",
    "success": true,
    "input_tokens": 1000,
    "cache_read_tokens": 500,
    "cache_write_tokens": 0,
    "output_tokens": 200,
    "reasoning_tokens": 100,
    "price_in_per_1m": 3.0,          // optional overrides if --pricing omitted
    "price_cache_read_per_1m": 0.3,
    "price_cache_write_per_1m": 3.75,
    "price_out_per_1m": 15.0,
    "extra_cost_usd": 0.0            // optional rerank/judge/tool spend
  }
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

DEFAULT_PRICING = {
    "in": 3.0,
    "cache_read": 0.3,
    "cache_write": 3.75,
    "out": 15.0,
}


def compute_summary(rows: list[dict], pricing: dict[str, float]) -> dict[str, float | int]:
    total_cost = 0.0
    failed_cost = 0.0
    totals = {
        "input_tokens": 0,
        "cache_read_tokens": 0,
        "cache_write_tokens": 0,
        "output_tokens": 0,
        "reasoning_tokens": 0,
    }
    task_success: dict[str, bool] = {}

    for idx, row in enumerate(rows):
        in_tok = int(row.get("input_tokens", 0) or 0)
        cr_tok = int(row.get("cache_read_tokens", 0) or 0)
        cw_tok = int(row.get("cache_write_tokens", 0) or 0)
        out_tok = int(row.get("output_tokens", 0) or 0)
        rs_tok = int(row.get("reasoning_tokens", 0) or 0)
        extra = float(row.get("extra_cost_usd", 0.0) or 0.0)

        p_in = float(row.get("price_in_per_1m", pricing["in"]))
        p_cr = float(row.get("price_cache_read_per_1m", pricing["cache_read"]))
        p_cw = float(row.get("price_cache_write_per_1m", pricing["cache_write"]))
        p_out = float(row.get("price_out_per_1m", pricing["out"]))

        row_cost = (
            (in_tok * p_in + cr_tok * p_cr + cw_tok * p_cw + (out_tok + rs_tok) * p_out) / 1_000_000.0
            + extra
        )
        total_cost += row_cost

        totals["input_tokens"] += in_tok
        totals["cache_read_tokens"] += cr_tok
        totals["cache_write_tokens"] += cw_tok
        totals["output_tokens"] += out_tok
        totals["reasoning_tokens"] += rs_tok

        tid = str(row.get("task_id", f"row-{idx}"))
        ok = bool(row.get("success", False))
        task_success[tid] = task_success.get(tid, False) or ok
        if not ok:
            failed_cost += row_cost

    successful_tasks = sum(1 for ok in task_success.values() if ok)
    total_tasks = len(task_success)
    cost_per_success = total_cost / successful_tasks if successful_tasks > 0 else 0.0
    total_prompt = totals["input_tokens"] + totals["cache_read_tokens"] + totals["cache_write_tokens"]
    cache_hit_ratio = totals["cache_read_tokens"] / total_prompt if total_prompt > 0 else 0.0

    return {
        "calls": len(rows),
        "total_tasks": total_tasks,
        "successful_tasks": successful_tasks,
        "total_cost_usd": round(total_cost, 6),
        "failed_retry_cost_usd": round(failed_cost, 6),
        "cost_per_successful_task_usd": round(cost_per_success, 6),
        "cache_hit_ratio": round(cache_hit_ratio, 4),
        **totals,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Compute LLM cost per successful completed task.")
    parser.add_argument("--traces", required=True, type=Path, help="Path to JSONL trace file")
    parser.add_argument("--pricing", type=Path, help="Optional JSON file overriding per-1M token prices")
    parser.add_argument("--compare", type=Path, help="Optional baseline summary JSON for delta calculation")
    parser.add_argument("--json", action="store_true", help="Emit JSON output")
    args = parser.parse_args(argv)

    if not args.traces.is_file():
        print(f"ERROR: traces file not found: {args.traces}", file=sys.stderr)
        return 2

    pricing = dict(DEFAULT_PRICING)
    if args.pricing:
        if not args.pricing.is_file():
            print(f"ERROR: pricing file not found: {args.pricing}", file=sys.stderr)
            return 2
        pricing.update({k: float(v) for k, v in json.loads(args.pricing.read_text(encoding="utf-8-sig")).items()})

    rows: list[dict] = []
    for lineno, line in enumerate(args.traces.read_text(encoding="utf-8-sig").splitlines(), start=1):
        line = line.strip()
        if not line:
            continue
        try:
            rows.append(json.loads(line))
        except json.JSONDecodeError as exc:
            print(f"ERROR: invalid JSON on line {lineno}: {exc}", file=sys.stderr)
            return 2

    if not rows:
        print("ERROR: traces file contains no rows", file=sys.stderr)
        return 2

    summary = compute_summary(rows, pricing)

    if args.compare:
        if not args.compare.is_file():
            print(f"ERROR: baseline file not found: {args.compare}", file=sys.stderr)
            return 2
        baseline = json.loads(args.compare.read_text(encoding="utf-8-sig"))
        base_cps = float(baseline.get("cost_per_successful_task_usd", 0.0) or 0.0)
        cur_cps = float(summary["cost_per_successful_task_usd"])
        delta = cur_cps - base_cps
        delta_pct = (delta / base_cps * 100.0) if base_cps > 0 else 0.0
        summary["delta_cost_per_success_usd"] = round(delta, 6)
        summary["delta_cost_per_success_pct"] = round(delta_pct, 2)

    if args.json:
        print(json.dumps(summary, indent=2))
    else:
        print(f"Calls: {summary['calls']} | Tasks: {summary['successful_tasks']}/{summary['total_tasks']} succeeded")
        print(f"Total cost: ${summary['total_cost_usd']:.6f} (failed/retry spend: ${summary['failed_retry_cost_usd']:.6f})")
        print(f"Cost per successful task: ${summary['cost_per_successful_task_usd']:.6f}")
        print(f"Cache hit ratio: {summary['cache_hit_ratio']:.2%}")
        if "delta_cost_per_success_pct" in summary:
            print(
                f"Delta vs baseline: ${summary['delta_cost_per_success_usd']:+.6f} "
                f"({summary['delta_cost_per_success_pct']:+.2f}%)"
            )
    return 0


if __name__ == "__main__":
    sys.exit(main())
