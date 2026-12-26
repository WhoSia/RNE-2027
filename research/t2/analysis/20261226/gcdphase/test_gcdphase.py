"""Tests PLAN.md fixes before the run."""
import ast
import csv
import sys
import unittest
from math import gcd, lcm
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import anatomy as an  # noqa: E402
import gcdphase as gp  # noqa: E402

tm, ctm, heavy = gp.tm, gp.ctm, gp.heavy


def decision_times(slot: int, phase: int, cycle: tuple, horizon: int = 300) -> list:
    """Times at which ctm.simulate calls oracle_pick (the decision points of policy 'oracle')."""
    times = []
    real = ctm.oracle_pick

    def spy(*args, **kwargs):
        times.append(args[3])  # oracle_pick(app, links, phase, t, ...)
        return real(*args, **kwargs)

    ctm.oracle_pick = spy
    try:
        arr, d = heavy.inputs(1720, 700, 0.75)
        j = tm.junction("fifo", "one_block", cycle, 0)
        ctm.simulate("oracle", slot, j, arr, d, lost=0, test="entry", grid_phase=phase, horizon=horizon)
    finally:
        ctm.oracle_pick = real
    return times


class GcdPhase(unittest.TestCase):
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
        ends = [(c, s, st, ph) for (c, s, st) in gp.POINTS for ph in (0, gp.phases(s, st)[-1])]
        for cycle, slot, step, phase in ends:
            want = [t for t in range(1, 300) if (t - phase) % slot == 0]
            self.assertEqual(decision_times(slot, phase, (20, cycle - 20)), want, (cycle, slot, phase))

    def test_3_decision_cosets_mod_signal_cycle(self):
        for (cycle, slot, step), phase in product(gp.POINTS, range(30)):
            if phase not in gp.phases(slot, step):
                continue
            g, span = gcd(slot, cycle), lcm(slot, cycle)
            times = [t for t in range(max(phase, 1), span + slot) if t > 0 and (t - phase) % slot == 0]
            residues = {t % cycle for t in times}
            self.assertEqual(len(residues), cycle // g, (cycle, slot, phase))
            self.assertEqual(residues, {(phase + j * g) % cycle for j in range(cycle // g)})
            cosets = {frozenset({(p + j * g) % cycle for j in range(cycle // g)})
                      for p in gp.phases(slot, step)}
            self.assertEqual(len(cosets), len({p % g for p in gp.phases(slot, step)}), (cycle, slot))

    def test_4_size_and_seeds(self):
        conds = gp.conditions()
        self.assertEqual(len(conds), 1088)
        self.assertEqual(sum(len(gp.rules(c[3])) for c in conds) * len(gp.SEEDS), 108480)
        used = (set(tm.SEEDS) | set(tm.GR_SEEDS) | set(tm.RM_SEEDS) | set(tm.HD_SEEDS) | set(tm.DD_SEEDS)
                | set(tm.RT_SEEDS) | set(tm.SL_SEEDS) | set(range(1400, 1460)) | set(range(1600, 1660))
                | set(range(1700, 1720)) | set(range(350, 680)) | set(range(700, 760)))
        self.assertFalse(set(gp.SEEDS) & used)
        self.assertFalse(set(an.SEEDS) & used)

    def test_5_phase_0_slot_point_reproduces_gridphase_contrasts(self):
        with open(HERE.parent / "gridphase" / "contrasts.csv") as f:
            row = next(r for r in csv.DictReader(f) if r["rule"] == "g1" and r["scenario"] == "one_block"
                       and int(float(r["vph"])) == 650 and float(r["p"]) == 0.5
                       and int(float(r["slot_s"])) == 20 and int(float(r["phase_s"])) == 0
                       and int(float(r["lost_s"])) == 0)
        _runs, cons = gp.condition(("one_block", 650, 0.5, 60, 20, 0), seeds=range(1600, 1660))
        g1 = next(c for c in cons if c["rule"] == "g1")
        self.assertAlmostEqual(g1["d_delay"], float(row["d_delay"]), places=2)

    def test_6_all_rules_conserve_at_each_cycle(self):
        for cycle, slot in ((50, 20), (60, 20), (75, 20)):
            arr, d = heavy.inputs(1721, 700, 0.75)
            j = tm.junction("fifo", "two_block", (20, cycle - 20), 0)
            for rule in gp.rules(cycle):
                o = ctm.simulate(rule, slot, j, arr, d, lost=0, test="entry", grid_phase=2, horizon=600)
                self.assertGreater(o["left"], 0)
                self.assertGreater(o["wait"], 0)

    def test_7_anatomy_trace_and_decision_log(self):
        o, log = an.run_rule("oracle", 1720, ("one_block", 700, 0.75), 10)
        self.assertEqual(o["a_h1"] + o["b_h1"], 300)
        self.assertEqual(o["a_h2"] + o["b_h2"], 300)
        self.assertEqual(len(log), 90)
        self.assertEqual({t % 60 for t, *_ in log}, {10, 30, 50})
        o0, _log0 = an.run_rule("g0", 1720, ("one_block", 700, 0.75), 0)
        self.assertEqual(o0["a_h1"], o0["a_h2"])
        _o2, log2 = an.run_rule("gd", 1720, ("one_block", 700, 0.75), 10)
        rows, dec, cons = an.condition((10, "one_block", 700, 0.75), seeds=[1720])
        self.assertEqual(len(rows), 4)
        self.assertEqual(len(cons), 3)
        self.assertEqual(dec["n_dec"], len(log2))
        self.assertEqual(sum(dec[f"dis_r{r}"] for r in an.RESIDUES), dec["n_dis"])


if __name__ == "__main__":
    unittest.main()
