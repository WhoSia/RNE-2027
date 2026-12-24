"""Tests REDGREEN_PLAN.md fixes before the run."""
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import timing as tm  # noqa: E402

ctm, heavy = tm.ctm, tm.heavy


class RedGreen(unittest.TestCase):
    def test_1_corners_equal_timing_cycles(self):
        for sc in ("one_block", "two_block"):
            for lane in tm.LANES:
                self.assertEqual(tm.junction(lane, sc, (20, 40), 0), tm.junction(lane, sc, 60, 0))
                self.assertEqual(tm.junction(lane, sc, (30, 60), 0), tm.junction(lane, sc, 90, 0))

    def test_2_green_and_red_lengths(self):
        for g in tm.GREENS:
            for r in tm.REDS:
                s, b = tm.short_links("two_block", (g, r), 0)
                c = g + r
                self.assertEqual(b.offset, c // 2)
                for spec in (s, b):
                    seq = [spec.is_green(t) for t in range(1800)]
                    start = next(t for t in range(1, c + 1) if seq[t] and not seq[t - 1])  # first green onset after 0
                    for k in range(1800 // c - 2):
                        cyc = seq[start + k * c: start + (k + 1) * c]
                        self.assertEqual(sum(cyc), g, (g, r))
                        self.assertEqual(cyc, [True] * g + [False] * r)

    def test_3_lanes_equal_at_p1(self):
        arr, d = heavy.inputs(801, 700, 1.0)
        for cyc in ((25, 50), (30, 60)):
            for sc in ("one_block", "two_block"):
                f, b = (tm.junction(lane, sc, cyc, 801) for lane in tm.LANES)
                for rule in tm.RULES:
                    x = ctm.simulate(rule, 15, f, arr, d, lost=6)
                    y = ctm.simulate(rule, 15, b, arr, d, lost=6)
                    for k in ("wait", "upstream", "left", "switches"):
                        self.assertAlmostEqual(x[k], y[k], 6, (cyc, sc, rule, k))

    def test_4_size_and_seeds(self):
        n = len(tm.gr_conditions()) * len(tm.GR_SEEDS) * len(tm.LANES) * len(tm.RULES)
        self.assertEqual(n, 17280)
        self.assertFalse(set(tm.GR_SEEDS) & set(tm.SEEDS))


if __name__ == "__main__":
    unittest.main()
