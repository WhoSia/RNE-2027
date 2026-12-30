"""Tests PLAN.md fixes before the run (gd-22 skip intervention, seeds 3200-3259)."""
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import gd22 as g22  # noqa: E402

tm, ctm, g21 = g22.tm, g22.ctm, g22.g21


class Gd22(unittest.TestCase):
    def test_1_wrapper_picks(self):
        for mode in ("N", "P"):
            log = []
            g22.run_rule("gd" + mode, 3200, 12, "one_block", 700, 0.75, log=log)
            self.assertTrue(log)
            for t, real, pre, win, out in log:
                self.assertEqual(out, pre if (mode == "N" or win) else real)
            self.assertTrue(any(real != pre for _, real, pre, _, _ in log), "some skip must occur")

    def test_2_window_residues(self):
        j = tm.junction("fifo", "one_block", (20, 40), 0)
        links = {ctm.S: ctm.Link(j.s_link)}
        win = [r for r in range(0, 60, 2) if g22.in_window(links, r, 20)]
        self.assertEqual(win, list(range(42, 60, 2)))

    def test_3_phase0_gdP_equals_gd(self):
        for cell in (("one_block", 700, 0.75), ("two_block", 650, 0.5)):
            for seed in (3200, 3201, 3202):
                a = g22.run_rule("gdP", seed, 0, *cell)["delay"]
                b = g22.run_rule("gd", seed, 0, *cell)["delay"]
                self.assertAlmostEqual(a, b, places=9)

    def test_4_seeds_fresh(self):
        s = list(g22.SEEDS)
        self.assertEqual((len(s), s[0], s[-1]), (60, 3200, 3259))
        self.assertFalse(set(s) & (set(range(3100, 3140)) | set(range(1720, 1760))))
        self.assertEqual(len(g22.conditions()) * len(s) * len(g22.RULES), 19200)

    def test_5_restored(self):
        real = ctm.count_pick
        g22.run_rule("gdP", 3200, 10, "one_block", 650, 0.5)
        self.assertIs(ctm.count_pick, real)
        sim = ctm.simulate

        def boom(*a, **k):
            raise RuntimeError("boom")
        ctm.simulate = boom
        try:
            with self.assertRaises(RuntimeError):
                g22.run_rule("gdN", 3200, 10, "one_block", 650, 0.5)
        finally:
            ctm.simulate = sim
        self.assertIs(ctm.count_pick, real)

    def test_6_gd_matches_gd21_probe(self):
        d, _ = g21.probe_seed(3100, 20, 14, "one_block", 700, 0.75)
        self.assertAlmostEqual(g22.run_rule("gd", 3100, 14, "one_block", 700, 0.75)["delay"], d, places=2)


if __name__ == "__main__":
    unittest.main()
