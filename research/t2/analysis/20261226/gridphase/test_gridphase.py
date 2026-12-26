"""Tests PLAN.md fixes before the run."""
import ast
import csv
import sys
import unittest
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import gridphase as gp  # noqa: E402

tm, ctm, heavy = gp.tm, gp.ctm, gp.heavy


def decision_times(slot, phase, horizon=300):
    """Times at which ctm.simulate calls oracle_pick (the decision points of policy 'oracle')."""
    times = []
    real = ctm.oracle_pick

    def spy(*args, **kwargs):
        times.append(args[3])  # oracle_pick(app, links, phase, t, ...)
        return real(*args, **kwargs)

    ctm.oracle_pick = spy
    try:
        arr, d = heavy.inputs(1601, 700, 0.75)
        j = tm.junction("fifo", "one_block", (20, 40), 0)
        ctm.simulate("oracle", slot, j, arr, d, lost=4, test="entry", grid_phase=phase, horizon=horizon)
    finally:
        ctm.oracle_pick = real
    return times


class GridPhase(unittest.TestCase):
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

    def test_2_decisions_follow_the_grid_phase(self):
        for slot, phase in product(gp.SLOTS, gp.PHASES):
            want = [t for t in range(1, 300) if (t - phase) % slot == 0]
            self.assertEqual(decision_times(slot, phase), want, (slot, phase))
            if phase:
                self.assertEqual(want[0], phase)

    def test_3_residues_mod_signal_cycle(self):
        for phase, (slot, n) in product(gp.PHASES, ((20, 3), (30, 2), (25, 12))):
            times = [t for t in range(1, 1800) if (t - phase) % slot == 0]
            residues = {t % 60 for t in times}
            self.assertEqual(len(residues), n, (slot, phase))
            if slot == 25:
                self.assertEqual(residues, set(range(0, 60, 5)))

    def test_4_size_and_seeds(self):
        self.assertEqual(len(gp.conditions()), 192)
        self.assertEqual(len(gp.conditions()) * len(gp.SEEDS) * len(gp.RULES), 46080)
        used = (set(tm.SEEDS) | set(tm.GR_SEEDS) | set(tm.RM_SEEDS) | set(tm.HD_SEEDS) | set(tm.DD_SEEDS)
                | set(tm.RT_SEEDS) | set(tm.SL_SEEDS) | set(range(1400, 1460)) | set(range(350, 680)))
        self.assertFalse(set(gp.SEEDS) & used)

    def test_5_phase_0_slot_point_reproduces_slot_contrasts(self):
        with open(HERE.parents[1] / "20261225" / "timing" / "slot_contrasts.csv") as f:
            rows = list(csv.DictReader(f))
        row = next(r for r in rows if r["rule"] == "g1" and r["scenario"] == "one_block"
                   and int(float(r["vph"])) == 650 and float(r["p"]) == 0.5
                   and int(float(r["slot_s"])) == 20 and int(float(r["lost_s"])) == 0)
        j = tm.junction("fifo", "one_block", (20, 40), 0)
        prof = {k: ctm.free_flow_profile(j, k) for k in (ctm.S, ctm.T, ctm.B)}
        res = {"g0": [], "g1": []}
        for seed, rule in product(tm.SL_SEEDS, ("g0", "g1")):
            arr, d = heavy.inputs(seed, 650, 0.5)
            o = ctm.simulate(rule, 20, j, arr, d, lost=0, test="entry", grid_phase=0)
            res[rule].append(ctm.delay(o["wait"], j, arr, d, profiles=prof))
        diff = tm.mean(res["g1"]) - tm.mean(res["g0"])
        self.assertAlmostEqual(diff, float(row["d_delay"]), places=2)

    def test_6_all_rules_run_at_phase_5(self):
        arr, d = heavy.inputs(1602, 700, 0.75)
        j = tm.junction("fifo", "two_block", (20, 40), 0)
        for rule in gp.RULES:
            o = ctm.simulate(rule, 20, j, arr, d, lost=4, test="entry", grid_phase=5, horizon=600)
            self.assertGreater(o["left"], 0)
            self.assertGreater(o["wait"], 0)


if __name__ == "__main__":
    unittest.main()
