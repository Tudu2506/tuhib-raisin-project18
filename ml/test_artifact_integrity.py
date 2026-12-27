"""Verify checksums of frozen artifacts, parity evidence, and evaluation lock."""
import unittest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import ROOT, digest, read_json


class ArtifactIntegrityTests(unittest.TestCase):
    def test_lock_hashes_match_files(self):
        lock = read_json(ROOT / "models/selection_lock.json")
        self.assertEqual(digest(ROOT / "ml/protocol.json"), lock["protocol_sha256"])
        self.assertEqual(digest(ROOT / "data/splits.json"), lock["split_sha256"])
        self.assertEqual(digest(ROOT / "data/processed/raisin.csv"), lock["processed_sha256"])
        self.assertEqual(digest(ROOT / "models/serving.json"), lock["serving_sha256"])
        self.assertEqual(digest(ROOT / "models/dev_feature_bounds.json"), lock["dev_feature_bounds_sha256"])
        for role, entry in lock["models"].items():
            self.assertEqual(digest(ROOT / f"models/{role}.json"), entry["json_sha256"])

    def test_evaluation_and_parity_consistent(self):
        eval_data = read_json(ROOT / "reports/evaluation.json")
        parity = read_json(ROOT / "reports/parity.json")
        self.assertFalse(eval_data["test_used_for_selection"])
        self.assertEqual(eval_data["selection_lock_sha256"], digest(ROOT / "models/selection_lock.json"))
        self.assertEqual(eval_data["predictions_sha256"], digest(ROOT / "reports/test_predictions.csv"))
        self.assertTrue(parity["passed"])
        self.assertEqual(sum(m["labelMismatches"] for m in parity["models"]), 0)


if __name__ == "__main__":
    unittest.main()
