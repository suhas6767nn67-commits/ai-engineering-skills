#!/usr/bin/env python3
"""Concurrent LLM latency benchmark using pure Python stdlib.

Uses concurrent.futures.ThreadPoolExecutor + urllib.request so it runs
cross-platform (Windows/Linux/macOS) with zero external dependencies.

Measures TTFT (time-to-first-token), TPOT (time-per-output-token), end-to-end
latency percentiles (p50/p95), and error rate against any OpenAI-compatible
`/v1/chat/completions` streaming endpoint.
"""

from __future__ import annotations

import argparse
import concurrent.futures
import json
import math
import os
import sys
import time
import urllib.error
import urllib.request


def percentile(values: list[float], pct: float) -> float:
    if not values:
        return 0.0
    ordered = sorted(values)
    idx = max(0, min(len(ordered) - 1, math.ceil(pct / 100.0 * len(ordered)) - 1))
    return ordered[idx]


def run_single_request(
    url: str,
    model: str,
    prompt: str,
    max_tokens: int,
    timeout: float,
    api_key: str | None,
) -> dict:
    payload = json.dumps(
        {
            "model": model,
            "max_tokens": max_tokens,
            "stream": True,
            "messages": [{"role": "user", "content": prompt}],
        }
    ).encode("utf-8")
    headers = {"Content-Type": "application/json", "Accept": "text/event-stream"}
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"

    req = urllib.request.Request(url, data=payload, headers=headers, method="POST")
    t_start = time.perf_counter()
    t_first: float | None = None
    chunks = 0

    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            if resp.status >= 400:
                return {"ok": False, "error": f"HTTP {resp.status}"}
            for raw_line in resp:
                line = raw_line.decode("utf-8", errors="ignore").strip()
                if not line or not line.startswith("data:"):
                    continue
                data_str = line[5:].strip()
                if data_str == "[DONE]":
                    break
                try:
                    event = json.loads(data_str)
                except json.JSONDecodeError:
                    continue
                choices = event.get("choices") or []
                delta = choices[0].get("delta", {}) if choices else {}
                text_piece = delta.get("content") or ""
                if text_piece:
                    now = time.perf_counter()
                    if t_first is None:
                        t_first = now
                    chunks += 1
        t_end = time.perf_counter()
        total_ms = (t_end - t_start) * 1000.0
        ttft_ms = ((t_first - t_start) * 1000.0) if t_first is not None else total_ms
        decode_ms = max(0.0, total_ms - ttft_ms)
        tpot_ms = (decode_ms / max(1, chunks - 1)) if chunks > 1 else 0.0
        return {
            "ok": True,
            "ttft_ms": ttft_ms,
            "tpot_ms": tpot_ms,
            "total_ms": total_ms,
            "chunks": chunks,
        }
    except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError, OSError) as exc:
        return {"ok": False, "error": str(exc)}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Benchmark TTFT, TPOT, and p95 latency (stdlib-only).")
    parser.add_argument("--url", default="http://127.0.0.1:8000/v1/chat/completions", help="Chat completions endpoint URL")
    parser.add_argument("--model", default="test-model", help="Model ID")
    parser.add_argument("--prompt", default="Reply with a short confirmation.", help="Base prompt text")
    parser.add_argument("--warm-prefix", action="store_true", help="Prepend a shared static prefix across requests")
    parser.add_argument("--max-tokens", type=int, default=64, help="Max output tokens")
    parser.add_argument("--concurrency", type=int, default=4, help="Worker thread count")
    parser.add_argument("--requests", type=int, default=16, help="Total requests to send")
    parser.add_argument("--timeout", type=float, default=30.0, help="Per-request timeout seconds")
    parser.add_argument("--api-key-env", default="LLM_API_KEY", help="Env var holding optional Bearer token")
    parser.add_argument("--json", action="store_true", help="Emit JSON report")
    args = parser.parse_args(argv)

    if args.concurrency <= 0 or args.requests <= 0:
        print("ERROR: --concurrency and --requests must be positive integers", file=sys.stderr)
        return 2

    api_key = os.environ.get(args.api_key_env)
    prefix = ("SYSTEM PREFIX: " + ("context " * 40) + "\n") if args.warm_prefix else ""

    prompts = [
        f"{prefix}{args.prompt}" if args.warm_prefix else f"[req-{i}] {args.prompt}"
        for i in range(args.requests)
    ]

    t0 = time.perf_counter()
    results: list[dict] = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.concurrency) as pool:
        futures = [
            pool.submit(run_single_request, args.url, args.model, p, args.max_tokens, args.timeout, api_key)
            for p in prompts
        ]
        for fut in concurrent.futures.as_completed(futures):
            results.append(fut.result())
    wall_s = max(1e-6, time.perf_counter() - t0)

    ok_rows = [r for r in results if r["ok"]]
    err_rows = [r for r in results if not r["ok"]]
    ttfts = [r["ttft_ms"] for r in ok_rows]
    tpots = [r["tpot_ms"] for r in ok_rows]
    totals = [r["total_ms"] for r in ok_rows]

    summary = {
        "requests": args.requests,
        "concurrency": args.concurrency,
        "warm_prefix": args.warm_prefix,
        "succeeded": len(ok_rows),
        "failed": len(err_rows),
        "error_rate": round(len(err_rows) / args.requests, 4),
        "throughput_rps": round(len(ok_rows) / wall_s, 2),
        "ttft_p50_ms": round(percentile(ttfts, 50), 2),
        "ttft_p95_ms": round(percentile(ttfts, 95), 2),
        "tpot_p50_ms": round(percentile(tpots, 50), 2),
        "tpot_p95_ms": round(percentile(tpots, 95), 2),
        "total_p50_ms": round(percentile(totals, 50), 2),
        "total_p95_ms": round(percentile(totals, 95), 2),
    }

    if args.json:
        print(json.dumps(summary, indent=2))
    else:
        print(
            f"Requests: {summary['succeeded']}/{summary['requests']} ok "
            f"(error_rate={summary['error_rate']:.2%}, rps={summary['throughput_rps']})"
        )
        print(f"TTFT  p50={summary['ttft_p50_ms']:.2f}ms  p95={summary['ttft_p95_ms']:.2f}ms")
        print(f"TPOT  p50={summary['tpot_p50_ms']:.2f}ms  p95={summary['tpot_p95_ms']:.2f}ms")
        print(f"TOTAL p50={summary['total_p50_ms']:.2f}ms  p95={summary['total_p95_ms']:.2f}ms")

    return 0 if ok_rows else 1


if __name__ == "__main__":
    sys.exit(main())
