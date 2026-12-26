"""Tests PLAN.md fixes before the run (A1 precision re-test, seeds 1800-1999)."""
import ast
import importlib.util
import sys
import unittest
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import precise as pr  # noqa: E402

_spec = importlib.util.spec_from_file_location("summarize_precise", HERE / "summarize.py")
sm = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(sm)

tm, ctm, heavy = pr.tm, pr.ctm, pr.heavy


def decision_times(seed: int = 1800, horizon: int = 300) -> list:
    """Times at which ctm.simulate calls oracle_pick for policy oracle at phase 10."""
    times = []
    real = ctm.oracle_pick

    def spy(*args, **kwargs):
        times.append(args[3])
        return real(*args, **kwargs)

    ctm.oracle_pick = spy
    try:
        arr, d = heavy.inputs(seed, 700, 0.75)
        j = tm.junction("fifo", "one_block", (20, 40), 0)
        ctm.simulate("oracle", 20, j, arr, d, lost=0, test="entry", grid_phase=10, horizon=horizon)
    finally:
        ctm.oracle_pick = real
    return times


class Precise(unittest.TestCase):
    def test_1_defaults_reproduce_outputs_before_the_change(self):
        before = ast.literal_eval((HERE.parents[1] / "20261225" / "timing" / "fingerprint_before.txt").read_text())
        now = []
        for sc, lane, rule, lost in product(("one_block", "two_block"), heavy.LANES, ("g0", "g1", "linear"), (0, 6)):
            j = heavy.junction(lane, sc)
            arr, d = heavy.inputs(700, 700, 0.75)
            o = ctm.simulate(rule, 15, j, arr, d, lost=lost)
            now.append((sc, lane, rule, lost, round(o["wait"], 6), round(o["blocked_s"], 6),
                        o["switches"], round(o["left"], 6)))
        self.assertEqual(now, before)

    def test_2_decision_times_follow_phase_10(self):
        want = [t for t in range(1, 300) if (t - 10) % 20 == 0]
        self.assertEqual(decision_times(), want)
        self.assertEqual(want[:3], [10, 30, 50])

    def test_3_size_and_seeds(self):
        self.assertEqual(len(pr.conditions()), 8)
        self.assertEqual(len(pr.conditions()) * len(pr.RULES) * len(pr.SEEDS), 6400)
        self.assertEqual(list(pr.SEEDS), list(range(1800, 2000)))
        used = (set(tm.SEEDS) | set(tm.GR_SEEDS) | set(tm.RM_SEEDS) | set(tm.HD_SEEDS) | set(tm.DD_SEEDS)
                | set(tm.RT_SEEDS) | set(tm.SL_SEEDS) | set(range(1400, 1460)) | set(range(1600, 1660))
                | set(range(1700, 1720)) | set(range(1720, 1760)) | set(range(350, 680)) | set(range(700, 760)))
        self.assertFalse(set(pr.SEEDS) & used)

    def test_4_condition_matches_a_direct_simulation(self):
        cell = ("one_block", 700, 0.75)
        seeds = [1800, 1801]
        rows, cons = pr.condition(cell, seeds=seeds)
        self.assertEqual(len(rows), 4)
        self.assertEqual(len(cons), 3)
        j = tm.junction("fifo", cell[0], (20, 40), 0)
        prof = {k: ctm.free_flow_profile(tm.junction("fifo", cell[0], 60, 0), k) for k in (ctm.S, ctm.T, ctm.B)}
        direct = {}
        for seed, rule in product(seeds, pr.RULES):
            arr, dests = heavy.inputs(seed, cell[1], cell[2])
            o = ctm.simulate(rule, 20, j, arr, dests, lost=0, test="entry", grid_phase=10)
            direct.setdefault(rule, []).append(ctm.delay(o["wait"], j, arr, dests, profiles=prof))
        by_rule = {r["rule"]: r for r in rows}
        for rule in pr.RULES:
            self.assertAlmostEqual(by_rule[rule]["delay"], tm.mean(direct[rule]), places=3)
        con = {c["rule"]: c for c in cons}
        d = [a - b for a, b in zip(direct["oracle"], direct["g0"])]
        self.assertAlmostEqual(con["oracle"]["d_delay"], tm.mean(d), places=3)
        self.assertAlmostEqual(con["oracle"]["d_delay_sd"], pr.sd(d), places=2)

    def test_5_helpers(self):
        self.assertEqual(pr.sd([2.0, 2.0, 2.0]), 0.0)
        self.assertAlmostEqual(pr.sd([1.0, 3.0]), 2 ** 0.5, places=9)
        self.assertAlmostEqual(sm.normal_power(0.0, 1.0, 1), 0.025, places=4)
        self.assertAlmostEqual(sm.normal_power(10.0, 10.0, 4), 0.516, places=3)
        self.assertEqual(sm.normal_power(5.0, 0.0, 10), 1.0)
        self.assertEqual([round(x, 6) for x in sm.count_distribution([0.5, 0.5])], [0.25, 0.5, 0.25])
        self.assertEqual(sm.count_distribution([1.0, 0.0]), [0.0, 1.0, 0.0])
        self.assertAlmostEqual(sum(sm.count_distribution([0.2, 0.4, 0.6, 0.8])), 1.0, places=9)

    def test_6_each_rule_conserves_at_the_point(self):
        arr, d = heavy.inputs(1802, 700, 0.75)
        j = tm.junction("fifo", "two_block", (20, 40), 0)
        for rule in pr.RULES:
            o = ctm.simulate(rule, 20, j, arr, d, lost=0, test="entry", grid_phase=10, horizon=600)
            self.assertGreater(o["left"], 0)
            self.assertGreater(o["wait"], 0)


if __name__ == "__main__":
    unittest.main()
