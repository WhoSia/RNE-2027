"""Tests PLAN.md fixes before the run (gd-23, seeds 3300-3339)."""
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import gd23 as g23  # noqa: E402


class Gd23(unittest.TestCase):
    def test_1_gdN_returns_pre(self):
        log = []
        g23.run_rule("gdN", 3300, 15, 4, 5, "one_block", 700, 0.75, log=log)
        self.assertTrue(log)
        self.assertTrue(all(out == pre for _, _, pre, _, out in log))

    def test_2_gd_matches_gd22(self):
        a = g23.run_rule("gd", 3201, 20, 0, 0, "two_block", 650, 0.5)["delay"]
        b = g23.g22.run_rule("gd", 3201, 0, "two_block", 650, 0.5)["delay"]
        self.assertAlmostEqual(a, b, places=6)

    def test_3_lattice(self):
        self.assertEqual([len(g23.phases(s)) for s in g23.SLOTS], [2, 3, 4, 6])
        self.assertEqual(len(g23.conditions()) * len(g23.SEEDS) * len(g23.RULES), 28800)

    def test_4_seeds(self):
        s = set(g23.SEEDS)
        self.assertEqual((len(s), min(s), max(s)), (40, 3300, 3339))
        self.assertFalse(s & (set(range(3100, 3140)) | set(range(3200, 3260)) | set(range(1720, 1760))))


if __name__ == "__main__":
    unittest.main()
