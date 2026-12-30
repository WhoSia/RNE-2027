"""Tests PLAN.md fixes before the run (gd-21 skip-flag probe, seeds 3100-3139)."""
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import gd21 as g21  # noqa: E402

tm, ctm, heavy = g21.tm, g21.ctm, g21.heavy


class Gd21(unittest.TestCase):
    def test_1_probe_matches_direct_and_k1_holds(self):
        cond = (20, 14, "one_block", 700, 0.75)
        slot, phase, sc, vph, p = cond
        d, log = g21.probe_seed(3100, *cond)
        j = tm.junction("fifo", sc, (20, 40), 0)
        prof = {k: ctm.free_flow_profile(tm.junction("fifo", sc, 60, 0), k) for k in (ctm.S, ctm.T, ctm.B)}
        arr, dests = heavy.inputs(3100, vph, p)
        o = ctm.simulate("gd", slot, j, arr, dests, lost=0, test="entry", grid_phase=phase)
        self.assertAlmostEqual(d, ctm.delay(o["wait"], j, arr, dests, profiles=prof), places=2)
        self.assertTrue(log)
        self.assertTrue(all(g21.k1_ok(rec) for rec in log))
        self.assertEqual(sorted({rec[0] for rec in log}), [14, 34, 54])

    def test_2_pre_skip_recompute(self):
        self.assertEqual(g21.pre_skip({0: 3.0, 1: 3.0}, 1), 1)  # tie keeps the phase
        self.assertEqual(g21.pre_skip({0: 3.0, 1: 3.0}, 0), 0)
        self.assertEqual(g21.pre_skip({0: 4.0, 1: 3.0}, 1), 0)
        self.assertEqual(g21.pre_skip({0: 2.0, 1: 3.0}, 0), 1)

    def test_3_seeds_fresh(self):
        s = list(g21.SEEDS)
        self.assertEqual((len(s), s[0], s[-1]), (40, 3100, 3139))
        self.assertFalse(set(s) & set(range(1720, 1760)))
        self.assertEqual(len(g21.conditions()), 80)

    def test_4_aggregation(self):
        rows, prow = g21.condition((20, 16, "two_block", 650, 0.5), seeds=[3101, 3102])
        self.assertEqual(prow["k1_bad"], 0)
        self.assertEqual(sum(r["n"] for r in rows), 2 * prow["n_dec"])
        for r in rows:
            self.assertEqual(r["skip_from_a"] + r["skip_from_b"], r["skip"])
            for k in ("skip", "pick_a", "pre_a", "cs_a_false", "cs_b_false"):
                self.assertLessEqual(r[k], r["n"])

    def test_5_conservation(self):
        j = tm.junction("fifo", "one_block", (20, 40), 0)
        arr, dests = heavy.inputs(3100, 700, 0.75)
        o = ctm.simulate("gd", 20, j, arr, dests, lost=0, test="entry", grid_phase=10)
        self.assertGreater(o["left"], 0)
        self.assertGreater(o["wait"], 0)


if __name__ == "__main__":
    unittest.main()
