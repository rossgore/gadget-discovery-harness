"""Unit tests for the cross-domain automated gadget discovery harness."""
import json
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from harness.decider import _predicts_bind, decide_entries, evaluate_against_ground_truth
from harness.llm import CommandProvider, _extract_json
from harness.verifier import load_corpus_files, sha256_file, validate_entries, verify_passages


class VerifierTests(unittest.TestCase):
    def test_drops_hallucinated_quotes_and_keeps_verbatim(self):
        tdir = ROOT / "targets/redis"
        cfg = json.loads((tdir / "target.json").read_text())
        docs = load_corpus_files(tdir, cfg)
        scan = json.loads((tdir / "replay/scan.json").read_text())["passages"]
        fake = {
            "id": "P99",
            "kind": "source",
            "locator": "fake",
            "url": "https://example.com",
            "quote": "this quote does not exist anywhere in the redis corpus",
            "why_flagged": "hallucination test",
        }
        verified, dropped = verify_passages(scan + [fake], docs)
        self.assertEqual(len(verified), len(scan))
        self.assertEqual(len(dropped), 1)
        self.assertEqual(dropped[0]["passage"]["id"], "P99")

    def test_prerun_lock_rejects_bound_status_or_unverified_passage(self):
        schema = ROOT / "contracts/entry.schema.json"
        prerun = json.loads((ROOT / "targets/redis/replay/propose.json").read_text())
        scan = json.loads((ROOT / "targets/redis/replay/scan.json").read_text())["passages"]
        valid_ids = {p["id"] for p in scan}
        validate_entries(prerun, schema, verified_passage_ids=valid_ids, require_prerun=True)

        bad_status = json.loads(json.dumps(prerun))
        bad_status["entries"][0]["status"] = "bound"
        bad_status["entries"][0]["observation"] = "contract_cases/REDIS-SET-GET"
        with self.assertRaises(ValueError):
            validate_entries(bad_status, schema, verified_passage_ids=valid_ids, require_prerun=True)

        bad_ref = json.loads(json.dumps(prerun))
        bad_ref["entries"][0]["passages"] = ["P999"]
        with self.assertRaises(ValueError):
            validate_entries(bad_ref, schema, verified_passage_ids=valid_ids, require_prerun=True)


class ProviderAndDeciderTests(unittest.TestCase):
    def test_extract_json_handles_markdown_fences(self):
        raw = '```json\n{"passages": [{"id": "P01"}]}\n```'
        self.assertEqual(_extract_json(raw)["passages"][0]["id"], "P01")

    def test_command_provider_round_trip(self):
        cmd = f"{sys.executable} -c \"import json,sys; d=json.load(sys.stdin); print(json.dumps({{'echo_step': d['step']}}))\""
        p = CommandProvider(cmd)
        out = p.complete_json("scan", "sys", "usr")
        self.assertEqual(out["echo_step"], "scan")

    def test_decider_marks_missing_probe_as_deferred(self):
        prerun = json.loads((ROOT / "targets/redis/replay/propose.json").read_text())
        obs = {"decisions": {"REDIS-SET-GET": {"status": "bound", "observation_pointer": "p", "reason": "ok"}}}
        decided, stats = decide_entries(prerun, obs)
        self.assertEqual(stats["bound"], 1)
        self.assertEqual(stats["deferred"], len(prerun["entries"]) - 1)
        ev = evaluate_against_ground_truth(decided, ROOT / "targets/redis/ground_truth.json")
        self.assertEqual(ev["bound_tp"], 1)
        self.assertEqual(ev["bound_fp"], 0)

    def test_predicts_bind_parses_loto_prediction_phrasings(self):
        self.assertEqual(_predicts_bind("Will likely pass all four MEMORY_CELL cases."), "bound")
        self.assertEqual(_predicts_bind("Proposed to pass MEMORY_CELL on %QW."), "bound")
        self.assertEqual(_predicts_bind("Proposed to fail COMBINE_BITS because mask is client-supplied."), "rejected")
        self.assertEqual(_predicts_bind("Unary NOT does not satisfy two-cell COMBINE_BITS."), "rejected")


class LiveRunManifestTests(unittest.TestCase):
    def test_recorded_manifests_keep_frozen_contracts_and_match_ground_truth(self):
        frozen_sha = sha256_file(ROOT / "contracts/contracts.json")
        self.assertEqual(
            frozen_sha,
            "faa954320f232df9e71b04fdd2e635b94927bef566c79ec9a86fb5484971da0e",
        )
        for tid in ("mqtt", "redis", "modbus"):
            mpath = ROOT / "runs" / tid / "run_manifest.json"
            self.assertTrue(mpath.is_file(), f"Missing manifest for {tid}")
            m = json.loads(mpath.read_text())
            self.assertTrue(m["contracts_unchanged"])
            self.assertEqual(m["contracts_sha256"], frozen_sha)
            self.assertEqual(m["dropped_quotes"], 0)
            self.assertEqual(
                m["evaluation"]["exact_matches"],
                m["evaluation"]["ground_truth_count"],
            )


if __name__ == "__main__":
    unittest.main()
