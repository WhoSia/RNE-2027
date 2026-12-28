"""Tests PLAN.md fixes before the run (gd-20 residue probe, seeds 1720-1759)."""
import importlib.util
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import gd20 as g20  # noqa: E402

_spec = importlib.util.spec_from_file_location("summarize_gd20", HERE / "summarize.py")
sm = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(sm)

tm, ctm, heavy = g20.tm, g20.ctm, g20.heavy


class Gd20(unittest.TestCase):
    def test_1_probe_matches_a_direct_simulation(self):
        cond = (20, 14, "one_block", 700, 0.75)
        rows, prow = g20.condition(cond, seeds=[1730])
        slot, phase, sc, vph, p = cond
        j = tm.junction("fifo", sc, (20, 40), 0)
        prof = {k: ctm.free_flow_profile(tm.junction("fifo", sc, 60, 0), k) for k in (ctm.S, ctm.T, ctm.B)}
        arr, dests = heavy.inputs(1730, vph, p)
        o = ctm.simulate("gd", slot, j, arr, dests, lost=0, test="entry", grid_phase=phase)
        self.assertAlmostEqual(prow["delay"], ctm.delay(o["wait"], j, arr, dests, profiles=prof), places=2)
        self.assertEqual(sorted(r["r"] for r in rows), sm.sm.coset(20, phase))
        self.assertEqual(sorted(r["r"] for r in rows), [14, 34, 54])
        want = [t for t in range(1, 1800) if (t - phase) % slot == 0]
        self.assertEqual(sum(r["n"] for r in rows), len(want))
        self.assertEqual(prow["n_dec"], len(want))
        for r in rows:
            self.assertLessEqual(r["pick_a"], r["n"])
            self.assertGreater(r["n"], 0)

    def test_2_cosets_partition_the_even_residues(self):
        seen = set()
        for ph in g20.phases():
            c = sm.sm.coset(20, ph)
            self.assertEqual(len(c), 3)
            self.assertEqual(len(set(c)), 3)
            self.assertEqual(c, sorted({ph, (ph + 20) % 60, (ph + 40) % 60}))
            self.assertFalse(seen & set(c))
            seen.update(c)
        self.assertEqual(seen, set(range(0, 60, 2)))
        self.assertEqual(sm.PRE_PHASES, (10, 12, 14, 16, 18))
        self.assertEqual(sm.OTHER_PHASES, (0, 2, 4, 6, 8))
        self.assertEqual(sorted(x for ph in sm.PRE_PHASES for x in sm.sm.coset(20, ph) if x in sm.PRE), list(sm.PRE))

    def test_3_size_and_seeds(self):
        conds = g20.conditions()
        self.assertEqual(len(conds), 80)
        self.assertEqual(len(conds) * len(g20.SEEDS), 3200)
        self.assertEqual(list(g20.SEEDS), list(range(1720, 1760)))
        self.assertEqual(sorted({c[0] for c in conds}), [20])
        self.assertEqual(sorted({c[1] for c in conds}), list(range(0, 20, 2)))
        used = (set(tm.SEEDS) | set(tm.GR_SEEDS) | set(tm.RM_SEEDS) | set(tm.HD_SEEDS) | set(tm.DD_SEEDS)
                | set(tm.RT_SEEDS) | set(tm.SL_SEEDS) | set(range(1400, 1460)) | set(range(1600, 1660))
                | set(range(1700, 1720)) | set(range(1800, 2000)) | set(range(2000, 2030))
                | set(range(350, 680)) | set(range(700, 760)))
        self.assertFalse(set(g20.SEEDS) & used)

    def test_4_helpers(self):
        self.assertEqual(sm.sm.coset(20, 14), [14, 34, 54])
        self.assertEqual(sm.sm.coset(20, 0), [0, 20, 40])
        self.assertAlmostEqual(sm.sm.spearman([1, 2, 3, 4], [10, 20, 30, 40]), 1.0)
        self.assertAlmostEqual(sm.sm.spearman([1, 2, 3, 4], [40, 30, 20, 10]), -1.0)
        m = sm.sm.res_means({"n": 10, "pick_a": 7, "est_a": 80, "est_b": 50, "socc": 40, "green": 10, "a_q": 100,
                             "b_q": 20})
        self.assertAlmostEqual(m["pick_a"], 0.7)
        self.assertAlmostEqual(m["margin"], 3.0)
        self.assertAlmostEqual(m["socc"], 4.0)

    def test_5_gd_conserves_and_delay_is_positive(self):
        arr, d = heavy.inputs(1732, 700, 0.75)
        j = tm.junction("fifo", "two_block", (20, 40), 0)
        o = ctm.simulate("gd", 20, j, arr, d, lost=0, test="entry", grid_phase=14, horizon=600)
        self.assertGreater(o["left"], 0)
        self.assertGreater(o["wait"], 0)
        delay, log = g20.g30.probe_seed(1732, 20, 14, "one_block", 700, 0.75)
        self.assertGreater(delay, 0)
        self.assertEqual(len(log), 90)

    def test_6_conditions_cover_the_ten_phases(self):
        phs = sorted({c[1] for c in g20.conditions()})
        self.assertEqual(phs, list(range(0, 20, 2)))
        self.assertEqual(sum(1 for c in g20.conditions() if c[1] in sm.PRE_PHASES), 40)


if __name__ == "__main__":
    unittest.main()
