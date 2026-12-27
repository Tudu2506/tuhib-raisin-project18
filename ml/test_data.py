"""Unit tests for data quality and split integrity."""
import unittest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import ROOT, frame, read_json


class DataTests(unittest.TestCase):
    def test_source_counts_and_balance(self):
        df = frame()
        self.assertEqual(len(df), 900)
        self.assertEqual(df["Class"].value_counts().to_dict(), {"Kecimen": 450, "Besni": 450})
        self.assertEqual(int(df.isna().sum().sum()), 0)

    def test_split_disjoint_and_stratified(self):
        split = read_json(ROOT / "data/splits.json")
        dev = set(split["development"])
        test = set(split["test"])
        self.assertEqual(len(dev), 720)
        self.assertEqual(len(test), 180)
        self.assertEqual(len(dev & test), 0)
        self.assertEqual(split["class_counts"]["development"], {"Kecimen": 360, "Besni": 360})
        self.assertEqual(split["class_counts"]["test"], {"Kecimen": 90, "Besni": 90})
        self.assertEqual(len(split["folds"]), 25)
        for fold in split["folds"]:
            tr, va = set(fold["train"]), set(fold["validation"])
            self.assertEqual(len(tr & va), 0)
            self.assertEqual(tr | va, dev)

    def test_demo_samples_strictly_from_development(self):
        split = read_json(ROOT / "data/splits.json")
        dev = set(split["development"])
        prov = read_json(ROOT / "data/demo_samples_provenance.json")
        for s in prov["form_samples"]:
            self.assertIn(s["row_id"], dev)
            self.assertEqual(s["split"], "development")
        for s in prov["batch_csv_samples"]:
            self.assertIn(s["row_id"], dev)
            self.assertEqual(s["split"], "development")


if __name__ == "__main__":
    unittest.main()
