"""Real execution smoke tests for all 4 bundled stdlib skill scripts."""

from __future__ import annotations

import http.server
import json
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
EVAL_RETRIEVAL = REPO_ROOT / "skills" / "retrieval-engineering" / "scripts" / "eval_retrieval.py"
CALC_UNIT_COST = REPO_ROOT / "skills" / "cost-optimization" / "scripts" / "calc_unit_cost.py"
VALIDATE_DATASET = REPO_ROOT / "skills" / "fine-tuning-models" / "scripts" / "validate_dataset.py"
BENCH_LATENCY = REPO_ROOT / "skills" / "latency-optimization" / "scripts" / "bench_latency.py"


class _MockSSEHandler(http.server.BaseHTTPRequestHandler):
    def log_message(self, format: str, *args) -> None:  # noqa: A002
        return

    def do_POST(self) -> None:  # noqa: N802
        length = int(self.headers.get("Content-Length", "0"))
        _ = self.rfile.read(length)
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.send_header("Cache-Control", "no-cache")
        self.end_headers()
        for token in ("OK", " ", "done"):
            chunk = json.dumps({"choices": [{"delta": {"content": token}}]})
            self.wfile.write(f"data: {chunk}\n\n".encode("utf-8"))
            self.wfile.flush()
            time.sleep(0.01)
        self.wfile.write(b"data: [DONE]\n\n")
        self.wfile.flush()


class TestBundledScripts(unittest.TestCase):
    def test_eval_retrieval_metrics(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            qfile = Path(tmp) / "queries.jsonl"
            rows = [
                {
                    "id": "q1",
                    "relevant": ["d1", "d2"],
                    "dense": ["d3", "d1", "d4"],
                    "lexical": ["d2", "d5", "d1"],
                    "reranked": ["d1", "d2", "d3"],
                },
                {
                    "id": "q2",
                    "relevant": ["d9"],
                    "dense": ["d9", "d8"],
                    "lexical": ["d7", "d8"],
                    "reranked": ["d9", "d7"],
                },
            ]
            qfile.write_text("\n".join(json.dumps(r) for r in rows) + "\n", encoding="utf-8")

            proc = subprocess.run(
                [sys.executable, str(EVAL_RETRIEVAL), "--queries", str(qfile), "--k", "2", "--json"],
                capture_output=True,
                text=True,
                check=True,
            )
            data = json.loads(proc.stdout)
            self.assertEqual(data["queries"], 2)
            # q1 dense[:2] hits d1 (recall=0.5, mrr=0.5); q2 dense[:2] hits d9 (recall=1.0, mrr=1.0)
            self.assertAlmostEqual(data["results"]["dense"]["recall@2"], 0.75, places=4)
            self.assertAlmostEqual(data["results"]["dense"]["mrr@2"], 0.75, places=4)
            # q1 lexical[:2] hits d2 (recall=0.5, mrr=1.0); q2 lexical[:2] misses (0, 0)
            self.assertAlmostEqual(data["results"]["lexical"]["recall@2"], 0.25, places=4)
            self.assertAlmostEqual(data["results"]["lexical"]["mrr@2"], 0.5, places=4)
            # reranked puts all relevant docs at top ranks -> perfect 1.0 across all metrics
            self.assertEqual(data["results"]["hybrid_rerank"]["recall@2"], 1.0)
            self.assertEqual(data["results"]["hybrid_rerank"]["mrr@2"], 1.0)
            self.assertEqual(data["results"]["hybrid_rerank"]["ndcg@2"], 1.0)

    def test_calc_unit_cost_and_baseline_delta(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tfile = Path(tmp) / "traces.jsonl"
            basefile = Path(tmp) / "baseline.json"
            rows = [
                # Failed retry on t1: in=1000 ($0.003) + out=100 ($0.0015) = $0.0045
                {
                    "task_id": "t1",
                    "success": False,
                    "input_tokens": 1000,
                    "cache_read_tokens": 0,
                    "cache_write_tokens": 0,
                    "output_tokens": 100,
                    "reasoning_tokens": 0,
                },
                # Successful attempt on t1:
                # in=500 ($0.0015) + cache_read=1000 ($0.0003) + cw=0 + (out=100 + rs=100) ($0.003) = $0.0048
                {
                    "task_id": "t1",
                    "success": True,
                    "input_tokens": 500,
                    "cache_read_tokens": 1000,
                    "cache_write_tokens": 0,
                    "output_tokens": 100,
                    "reasoning_tokens": 100,
                },
            ]
            tfile.write_text("\n".join(json.dumps(r) for r in rows) + "\n", encoding="utf-8")
            basefile.write_text(json.dumps({"cost_per_successful_task_usd": 0.01}), encoding="utf-8")

            proc = subprocess.run(
                [sys.executable, str(CALC_UNIT_COST), "--traces", str(tfile), "--compare", str(basefile), "--json"],
                capture_output=True,
                text=True,
                check=True,
            )
            data = json.loads(proc.stdout)
            self.assertEqual(data["calls"], 2)
            self.assertEqual(data["successful_tasks"], 1)
            self.assertAlmostEqual(data["failed_retry_cost_usd"], 0.0045, places=6)
            self.assertAlmostEqual(data["total_cost_usd"], 0.0093, places=6)
            self.assertAlmostEqual(data["cost_per_successful_task_usd"], 0.0093, places=6)
            self.assertAlmostEqual(data["cache_hit_ratio"], 0.4, places=4)
            self.assertAlmostEqual(data["delta_cost_per_success_pct"], -7.0, places=2)

    def test_validate_dataset_pass_and_leakage_fail(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            train = Path(tmp) / "train.jsonl"
            val_ok = Path(tmp) / "val_ok.jsonl"
            val_leak = Path(tmp) / "val_leak.jsonl"

            row_a = {"messages": [{"role": "user", "content": "hi"}, {"role": "assistant", "content": "hello"}]}
            row_b = {"messages": [{"role": "user", "content": "bye"}, {"role": "assistant", "content": "goodbye"}]}
            train.write_text(json.dumps(row_a) + "\n", encoding="utf-8")
            val_ok.write_text(json.dumps(row_b) + "\n", encoding="utf-8")
            val_leak.write_text(json.dumps(row_a) + "\n", encoding="utf-8")

            ok_proc = subprocess.run(
                [sys.executable, str(VALIDATE_DATASET), "--train", str(train), "--val", str(val_ok), "--json"],
                capture_output=True,
                text=True,
                check=True,
            )
            ok_data = json.loads(ok_proc.stdout)
            self.assertTrue(ok_data["ok"])
            self.assertEqual(ok_data["leakage_count"], 0)

            leak_proc = subprocess.run(
                [sys.executable, str(VALIDATE_DATASET), "--train", str(train), "--val", str(val_leak), "--json"],
                capture_output=True,
                text=True,
            )
            self.assertEqual(leak_proc.returncode, 1)
            leak_data = json.loads(leak_proc.stdout)
            self.assertFalse(leak_data["ok"])
            self.assertEqual(leak_data["leakage_count"], 1)

    def test_bench_latency_against_local_sse_mock(self) -> None:
        server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), _MockSSEHandler)
        port = server.server_address[1]
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            url = f"http://127.0.0.1:{port}/v1/chat/completions"
            proc = subprocess.run(
                [
                    sys.executable,
                    str(BENCH_LATENCY),
                    "--url", url,
                    "--concurrency", "4",
                    "--requests", "8",
                    "--warm-prefix",
                    "--json",
                ],
                capture_output=True,
                text=True,
                check=True,
            )
            data = json.loads(proc.stdout)
            self.assertEqual(data["succeeded"], 8)
            self.assertEqual(data["failed"], 0)
            self.assertEqual(data["error_rate"], 0.0)
            self.assertTrue(data["warm_prefix"])
            self.assertGreater(data["ttft_p50_ms"], 0.0)
            self.assertGreater(data["tpot_p50_ms"], 0.0)
            self.assertGreaterEqual(data["total_p95_ms"], data["total_p50_ms"])
        finally:
            server.shutdown()
            server.server_close()
            thread.join(timeout=2)

    def test_utf8_bom_inputs_supported(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)

            qfile = tmp_dir / "queries_bom.jsonl"
            qrow = {"id": "q1", "relevant": ["d1"], "dense": ["d1"], "lexical": ["d1"], "reranked": ["d1"]}
            qfile.write_text(json.dumps(qrow) + "\n", encoding="utf-8-sig")
            qproc = subprocess.run(
                [sys.executable, str(EVAL_RETRIEVAL), "--queries", str(qfile), "--k", "1", "--json"],
                capture_output=True,
                text=True,
                check=True,
            )
            self.assertEqual(json.loads(qproc.stdout)["results"]["hybrid_rrf"]["recall@1"], 1.0)

            tfile = tmp_dir / "traces_bom.jsonl"
            bfile = tmp_dir / "baseline_bom.json"
            pfile = tmp_dir / "pricing_bom.json"
            trow = {"task_id": "t1", "success": True, "input_tokens": 1000, "output_tokens": 0}
            tfile.write_text(json.dumps(trow) + "\n", encoding="utf-8-sig")
            bfile.write_text(json.dumps({"cost_per_successful_task_usd": 0.002}), encoding="utf-8-sig")
            pfile.write_text(json.dumps({"in": 2.0, "out": 10.0}), encoding="utf-8-sig")
            cproc = subprocess.run(
                [
                    sys.executable, str(CALC_UNIT_COST),
                    "--traces", str(tfile),
                    "--pricing", str(pfile),
                    "--compare", str(bfile),
                    "--json",
                ],
                capture_output=True,
                text=True,
                check=True,
            )
            cdata = json.loads(cproc.stdout)
            self.assertAlmostEqual(cdata["cost_per_successful_task_usd"], 0.002, places=6)
            self.assertAlmostEqual(cdata["delta_cost_per_success_pct"], 0.0, places=2)

            dfile = tmp_dir / "train_bom.jsonl"
            drow = {"messages": [{"role": "user", "content": "hi"}, {"role": "assistant", "content": "hello"}]}
            dfile.write_text(json.dumps(drow) + "\n", encoding="utf-8-sig")
            dproc = subprocess.run(
                [sys.executable, str(VALIDATE_DATASET), "--train", str(dfile), "--json"],
                capture_output=True,
                text=True,
                check=True,
            )
            self.assertTrue(json.loads(dproc.stdout)["ok"])


if __name__ == "__main__":
    unittest.main()
