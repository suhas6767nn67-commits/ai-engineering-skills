#!/usr/bin/env python3
"""Offline retrieval evaluation CLI (pure Python stdlib).

Computes Recall@K, MRR@K, and NDCG@K across dense, lexical, hybrid RRF fusion,
and reranked candidate lists from a JSONL query fixture.

Expected JSONL row format:
  {
    "id": "q1",
    "relevant": ["doc_a", "doc_b"],
    "dense": ["doc_c", "doc_a", ...],
    "lexical": ["doc_b", "doc_d", ...],
    "reranked": ["doc_a", "doc_b", ...]   // optional
  }
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path


def rrf_fuse(rankings: list[list[str]], k: int = 60) -> list[str]:
    scores: dict[str, float] = {}
    for ranked in rankings:
        seen: set[str] = set()
        for rank_idx, doc_id in enumerate(ranked, start=1):
            if doc_id in seen:
                continue
            seen.add(doc_id)
            scores[doc_id] = scores.get(doc_id, 0.0) + (1.0 / (k + rank_idx))
    return [doc for doc, _ in sorted(scores.items(), key=lambda kv: (-kv[1], kv[0]))]


def recall_at_k(ranked: list[str], relevant: set[str], k: int) -> float:
    if not relevant:
        return 0.0
    return len(set(ranked[:k]) & relevant) / len(relevant)


def mrr_at_k(ranked: list[str], relevant: set[str], k: int) -> float:
    for idx, doc_id in enumerate(ranked[:k], start=1):
        if doc_id in relevant:
            return 1.0 / idx
    return 0.0


def ndcg_at_k(ranked: list[str], relevant: set[str], k: int) -> float:
    if not relevant:
        return 0.0
    dcg = 0.0
    for idx, doc_id in enumerate(ranked[:k], start=1):
        if doc_id in relevant:
            dcg += 1.0 / math.log2(idx + 1)
    ideal_hits = min(len(relevant), k)
    idcg = sum(1.0 / math.log2(idx + 1) for idx in range(1, ideal_hits + 1))
    return dcg / idcg if idcg > 0 else 0.0


def evaluate_mode(rows: list[dict], mode: str, k: int, rrf_k: int) -> dict[str, float]:
    recalls: list[float] = []
    mrrs: list[float] = []
    ndcgs: list[float] = []
    for row in rows:
        relevant = set(row.get("relevant") or [])
        if mode == "dense":
            ranked = list(row.get("dense") or [])
        elif mode == "lexical":
            ranked = list(row.get("lexical") or [])
        elif mode == "hybrid_rrf":
            ranked = rrf_fuse([list(row.get("dense") or []), list(row.get("lexical") or [])], k=rrf_k)
        elif mode == "hybrid_rerank":
            reranked = row.get("reranked")
            ranked = (
                list(reranked)
                if reranked is not None
                else rrf_fuse([list(row.get("dense") or []), list(row.get("lexical") or [])], k=rrf_k)
            )
        else:
            raise ValueError(f"Unsupported mode: {mode}")
        recalls.append(recall_at_k(ranked, relevant, k))
        mrrs.append(mrr_at_k(ranked, relevant, k))
        ndcgs.append(ndcg_at_k(ranked, relevant, k))
    n = len(rows)
    return {
        f"recall@{k}": round(sum(recalls) / n, 4),
        f"mrr@{k}": round(sum(mrrs) / n, 4),
        f"ndcg@{k}": round(sum(ndcgs) / n, 4),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Evaluate dense, lexical, hybrid RRF, and reranked retrieval.")
    parser.add_argument("--queries", required=True, type=Path, help="Path to JSONL query fixture")
    parser.add_argument(
        "--modes",
        default="dense,lexical,hybrid_rrf,hybrid_rerank",
        help="Comma-separated modes: dense,lexical,hybrid_rrf,hybrid_rerank",
    )
    parser.add_argument("--k", type=int, default=10, help="Cutoff K for Recall/MRR/NDCG")
    parser.add_argument("--rrf-k", type=int, default=60, help="RRF smoothing constant (default: 60)")
    parser.add_argument("--json", action="store_true", help="Emit JSON report")
    args = parser.parse_args(argv)

    if args.k <= 0 or args.rrf_k <= 0:
        print("ERROR: --k and --rrf-k must be positive integers", file=sys.stderr)
        return 2
    if not args.queries.is_file():
        print(f"ERROR: queries file not found: {args.queries}", file=sys.stderr)
        return 2

    rows: list[dict] = []
    for lineno, line in enumerate(args.queries.read_text(encoding="utf-8-sig").splitlines(), start=1):
        line = line.strip()
        if not line:
            continue
        try:
            rows.append(json.loads(line))
        except json.JSONDecodeError as exc:
            print(f"ERROR: invalid JSON on line {lineno}: {exc}", file=sys.stderr)
            return 2

    if not rows:
        print("ERROR: queries file contains no rows", file=sys.stderr)
        return 2

    modes = [m.strip() for m in args.modes.split(",") if m.strip()]
    results: dict[str, dict[str, float]] = {}
    try:
        for mode in modes:
            results[mode] = evaluate_mode(rows, mode, args.k, args.rrf_k)
    except ValueError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    payload = {"queries": len(rows), "k": args.k, "rrf_k": args.rrf_k, "results": results}
    if args.json:
        print(json.dumps(payload, indent=2))
    else:
        print(f"Queries: {len(rows)} | K={args.k} | RRF_k={args.rrf_k}")
        print(f"{'mode':<16} {'recall@'+str(args.k):>10} {'mrr@'+str(args.k):>10} {'ndcg@'+str(args.k):>10}")
        for mode, metrics in results.items():
            print(
                f"{mode:<16} {metrics[f'recall@{args.k}']:>10.4f} "
                f"{metrics[f'mrr@{args.k}']:>10.4f} {metrics[f'ndcg@{args.k}']:>10.4f}"
            )
    return 0


if __name__ == "__main__":
    sys.exit(main())
