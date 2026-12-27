"""Unit tests for candidate grid and ranking rules."""
import unittest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import train
from common import protocol


class TrainingTests(unittest.TestCase):
    def test_candidate_count_matches_protocol(self):
        cfg = protocol()
        defs = train.candidates(cfg)
        self.assertEqual(len(defs), 2 + len(cfg["depth_grid"]) + len(cfg["alpha_grid"]) + len(cfg["forest_grid"]))
        self.assertEqual(len(defs), 23)

    def test_tie_break_prefers_fewer_leaves(self):
        cfg = protocol()
        a = {"id": "alpha_0.01", "f1_macro_mean": 0.8600, "mean_leaves": 4.0, "n_trees": 1}
        b = {"id": "alpha_0.003", "f1_macro_mean": 0.8600, "mean_leaves": 8.0, "n_trees": 1}
        self.assertLess(train.rank(a, cfg), train.rank(b, cfg))


if __name__ == "__main__":
    unittest.main()
