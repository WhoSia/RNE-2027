"""Tests PLAN.md fixes before the run (gd-30 residue probe, seeds 1720-1759)."""
import importlib.util
import sys
import unittest
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import gd30 as g30  # noqa: E402

_spec = importlib.util.spec_from_file_location("summarize_gd30", HERE / "summarize.py")
sm = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(sm)

tm, ctm, heavy = g30.tm, g30.ctm, g30.heavy


class Gd30(unittest.TestCase):
    def test_1_probe_matches_a_direct_simulation(self):
        cond = (30, 20, "one_block", 700, 0.75)
        rows, prow = g30.condition(cond, seeds=[1730])
        slot, phase, sc, vph, p = cond
        j = tm.junction("fifo", sc, (20, 40), 0)
        prof = {k: ctm.free_flow_profile(tm.junction("fifo", sc, 60, 0), k) for k in (ctm.S, ctm.T, ctm.B)}
        arr, dests = heavy.inputs(1730, vph, p)
        o = ctm.simulate("gd", slot, j, arr, dests, lost=0, test="entry", grid_phase=phase)
        self.assertAlmostEqual(prow["delay"], ctm.delay(o["wait"], j, arr, dests, profiles=prof), places=2)
        self.assertEqual(sorted(r["r"] for r in rows), sm.coset(30, 20))
        want = [t for t in range(1, 1800) if (t - phase) % slot == 0]
        self.assertEqual(sum(r["n"] for r in rows), len(want))
        self.assertEqual(prow["n_dec"], len(want))
        for r in rows:
            self.assertLessEqual(r["pick_a"], r["n"])
            self.assertGreater(r["n"], 0)

    def test_2_delta_25_residues_are_the_12_residue_coset(self):
        rows, prow = g30.condition((25, 12, "one_block", 650, 0.5), seeds=[1731])
        self.assertEqual(sorted(r["r"] for r in rows), sm.coset(25, 12))
        self.assertEqual(len(rows), 12)
        want = [t for t in range(1, 1800) if (t - 12) % 25 == 0]
        self.assertEqual(sum(r["n"] for r in rows), len(want))
        self.assertEqual(prow["n_dec"], len(want))

    def test_3_size_and_seeds(self):
        conds = g30.conditions()
        self.assertEqual(len(conds), 224)
        self.assertEqual(len(conds) * len(g30.SEEDS), 8960)
        self.assertEqual(list(g30.SEEDS), list(range(1720, 1760)))
        used = (set(tm.SEEDS) | set(tm.GR_SEEDS) | set(tm.RM_SEEDS) | set(tm.HD_SEEDS) | set(tm.DD_SEEDS)
                | set(tm.RT_SEEDS) | set(tm.SL_SEEDS) | set(range(1400, 1460)) | set(range(1600, 1660))
                | set(range(1700, 1720)) | set(range(1800, 2000)) | set(range(2000, 2030))
                | set(range(350, 680)) | set(range(700, 760)))
        self.assertFalse(set(g30.SEEDS) & used)

    def test_4_helpers(self):
        self.assertEqual(sm.coset(30, 20), [20, 50])
        self.assertEqual(len(sm.coset(25, 12)), 12)
        self.assertEqual(len(sm.coset(25, 12)), len(set(sm.coset(25, 12))))
        self.assertEqual(sm.coset(25, 12), sorted(sm.coset(25, 12)))
        self.assertAlmostEqual(sm.spearman([1, 2, 3, 4], [10, 20, 30, 40]), 1.0)
        self.assertAlmostEqual(sm.spearman([1, 2, 3, 4], [40, 30, 20, 10]), -1.0)
        m = sm.res_means({"n": 10, "pick_a": 7, "est_a": 80, "est_b": 50, "socc": 40, "green": 10, "a_q": 100,
                          "b_q": 20})
        self.assertAlmostEqual(m["pick_a"], 0.7)
        self.assertAlmostEqual(m["margin"], 3.0)
        self.assertAlmostEqual(m["socc"], 4.0)

    def test_5_gd_conserves_and_delay_is_positive(self):
        arr, d = heavy.inputs(1732, 700, 0.75)
        j = tm.junction("fifo", "two_block", (20, 40), 0)
        o = ctm.simulate("gd", 30, j, arr, d, lost=0, test="entry", grid_phase=20, horizon=600)
        self.assertGreater(o["left"], 0)
        self.assertGreater(o["wait"], 0)
        delay, log = g30.probe_seed(1732, 30, 20, "one_block", 700, 0.75)
        self.assertGreater(delay, 0)
        self.assertEqual(len(log), 60)

    def test_6_conditions_cover_both_slots(self):
        slots = sorted({c[0] for c in g30.conditions()})
        self.assertEqual(slots, [25, 30])
        n30 = sum(1 for c in g30.conditions() if c[0] == 30)
        n25 = sum(1 for c in g30.conditions() if c[0] == 25)
        self.assertEqual((n30, n25), (120, 104))


if __name__ == "__main__":
    unittest.main()
