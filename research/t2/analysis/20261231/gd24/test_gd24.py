"""Tests PLAN.md fixes before the run (gd-24, seeds 3400-3439)."""
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import gd24 as g24  # noqa: E402

ctm = g24.ctm


class Gd24(unittest.TestCase):
    def test_1_shift0_reproduces_gd(self):
        for cell in (("one_block", 700, 0.75), ("two_block", 650, 0.5)):
            for seed in (3400, 3405, 3412):
                a = g24.run_rule("gd", seed, 15, 4, 5, *cell, shift=False)["delay"]
                b = g24.run_rule("gd", seed, 15, 4, 5, *cell)["delay"]
                self.assertAlmostEqual(a, b, places=6)

    def test_2_no_skip_returns_pre(self):
        log = []
        g24.run_rule("gdNT", 3400, 10, 0, 0, "one_block", 700, 0.75, log=log)
        self.assertTrue(log)
        self.assertTrue(all(out == pre for _, pre, out, _, _ in log))
        log = []
        g24.run_rule("gdT", 3400, 10, 0, 0, "one_block", 700, 0.75, log=log)
        self.assertTrue(any(out != pre for _, pre, out, _, _ in log), "some skip must occur in gdT")

    def test_3_shifted_window(self):
        spec = ctm.LinkSpec(5, 20, 0, 60)
        self.assertEqual(g24.travel_green(spec, 10, 10, 5), 5)   # green 10-19, counted 15-19
        self.assertEqual(g24.travel_green(spec, 10, 10, 0), 10)
        self.assertEqual(g24.travel_green(spec, 40, 10, 5), 0)   # red 40-59
        self.assertEqual(g24.travel_green(spec, 15, 10, 0), 5)   # green 15-19

    def test_4_counts(self):
        self.assertEqual([len(g24.phases(s)) for s in g24.SLOTS], [2, 3, 4])
        self.assertEqual(len(g24.conditions()), 18 * 8)  # 18 (slot, lost, phase) points x 8 cells
        self.assertEqual(len(g24.conditions()) * len(g24.SEEDS) * len(g24.RULES), 23040)

    def test_5_seeds(self):
        s = set(g24.SEEDS)
        self.assertEqual((len(s), min(s), max(s)), (40, 3400, 3439))
        self.assertFalse(s & (set(range(3100, 3140)) | set(range(3200, 3260)) | set(range(3300, 3340))
                              | set(range(1720, 1760)) | set(range(1400, 1460)) | set(range(1600, 1660))))

    def test_6_restored(self):
        real = ctm.count_pick
        g24.run_rule("gdT", 3400, 10, 0, 0, "one_block", 650, 0.5)
        self.assertIs(ctm.count_pick, real)
        sim = ctm.simulate

        def boom(*a, **k):
            raise RuntimeError("boom")
        ctm.simulate = boom
        try:
            with self.assertRaises(RuntimeError):
                g24.run_rule("gdNT", 3400, 10, 0, 0, "one_block", 650, 0.5)
        finally:
            ctm.simulate = sim
        self.assertIs(ctm.count_pick, real)

    def test_7_shift_bites(self):
        a = g24.run_rule("gd", 3400, 10, 0, 0, "one_block", 700, 0.75)["delay"]
        b = g24.run_rule("gdT", 3400, 10, 0, 0, "one_block", 700, 0.75)["delay"]
        self.assertNotAlmostEqual(a, b, places=3)


if __name__ == "__main__":
    unittest.main()
