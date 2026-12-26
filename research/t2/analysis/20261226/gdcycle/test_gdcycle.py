"""Tests PLAN.md fixes before the run (gd at cycles 50 and 75 s, seeds 2000-2029)."""
import ast
import importlib.util
import sys
import unittest
from itertools import product
from math import gcd, lcm
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import gdcycle as gc  # noqa: E402

_spec = importlib.util.spec_from_file_location("summarize_gdcycle", HERE / "summarize.py")
sm = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(sm)

tm, ctm, heavy = gc.tm, gc.ctm, gc.heavy


def decision_times(cycle: int, slot: int, phase: int, horizon: int = 300) -> list:
    """Times at which ctm.simulate calls count_pick for policy gd on the given point."""
    times = []
    real = ctm.count_pick

    def spy(*args, **kwargs):
        times.append(args[3])
        return real(*args, **kwargs)

    ctm.count_pick = spy
    try:
        arr, d = heavy.inputs(2000, 700, 0.75)
        j = tm.junction("fifo", "one_block", (20, cycle - 20), 0)
        ctm.simulate("gd", slot, j, arr, d, lost=0, test="entry", grid_phase=phase, horizon=horizon)
    finally:
        ctm.count_pick = real
    return times


class GdCycle(unittest.TestCase):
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
        ends = [(c, s, ph) for (c, s, _st) in gc.POINTS for ph in (0, gc.phases(s, 2)[-1])]
        for cycle, slot, phase in ends:
            want = [t for t in range(1, 300) if (t - phase) % slot == 0]
            self.assertEqual(decision_times(cycle, slot, phase), want, (cycle, slot, phase))

    def test_3_decision_cosets_mod_signal_cycle(self):
        allowed = sorted({(c, s, ph) for (c, s, _st) in gc.POINTS for ph in gc.phases(s, 2)})
        for cycle, slot, phase in allowed:
            g, span = gcd(slot, cycle), lcm(slot, cycle)
            times = [t for t in range(max(phase, 1), span + slot) if t > 0 and (t - phase) % slot == 0]
            residues = {t % cycle for t in times}
            self.assertEqual(len(residues), cycle // g, (cycle, slot, phase))
            self.assertEqual(residues, {(phase + j * g) % cycle for j in range(cycle // g)})
        for cycle, slot, _st in gc.POINTS:
            g = gcd(slot, cycle)
            cosets = {frozenset({(p + j * g) % cycle for j in range(cycle // g)}) for p in gc.phases(slot, 2)}
            self.assertEqual(len(cosets), len({p % g for p in gc.phases(slot, 2)}), (cycle, slot))

    def test_4_size_and_seeds(self):
        self.assertEqual(sum(len(gc.phases(slot, 2)) for _c, slot, _s in gc.POINTS), 44)
        conds = gc.conditions()
        self.assertEqual(len(conds), 352)
        self.assertEqual(len(conds) * len(gc.RULES) * len(gc.SEEDS), 21120)
        self.assertEqual(list(gc.SEEDS), list(range(2000, 2030)))
        used = (set(tm.SEEDS) | set(tm.GR_SEEDS) | set(tm.RM_SEEDS) | set(tm.HD_SEEDS) | set(tm.DD_SEEDS)
                | set(tm.RT_SEEDS) | set(tm.SL_SEEDS) | set(range(1400, 1460)) | set(range(1600, 1660))
                | set(range(1700, 1720)) | set(range(1720, 1760)) | set(range(1800, 2000))
                | set(range(350, 680)) | set(range(700, 760)))
        self.assertFalse(set(gc.SEEDS) & used)

    def test_5_condition_matches_a_direct_simulation(self):
        cond = ("one_block", 650, 0.5, 50, 25, 2)
        seeds = [2000, 2001]
        rows, cons = gc.condition(cond, seeds=seeds)
        self.assertEqual(len(rows), 2)
        self.assertEqual(len(cons), 1)
        sc, vph, p, cycle, slot, phase = cond
        j = tm.junction("fifo", sc, (20, cycle - 20), 0)
        prof = {k: ctm.free_flow_profile(tm.junction("fifo", sc, 60, 0), k) for k in (ctm.S, ctm.T, ctm.B)}
        direct = {}
        for seed, rule in product(seeds, gc.RULES):
            arr, dests = heavy.inputs(seed, vph, p)
            o = ctm.simulate(rule, slot, j, arr, dests, lost=0, test="entry", grid_phase=phase)
            direct.setdefault(rule, []).append(ctm.delay(o["wait"], j, arr, dests, profiles=prof))
        by_rule = {r["rule"]: r for r in rows}
        for rule in gc.RULES:
            self.assertAlmostEqual(by_rule[rule]["delay"], tm.mean(direct[rule]), places=3)
        d = [a - b for a, b in zip(direct["gd"], direct["g0"])]
        self.assertAlmostEqual(cons[0]["d_delay"], tm.mean(d), places=3)

    def test_6_all_rules_conserve_at_each_cycle(self):
        for cycle in (50, 75):
            arr, d = heavy.inputs(2001, 700, 0.75)
            j = tm.junction("fifo", "two_block", (20, cycle - 20), 0)
            for rule in gc.RULES:
                o = ctm.simulate(rule, 20, j, arr, d, lost=0, test="entry", grid_phase=2, horizon=600)
                self.assertGreater(o["left"], 0)
                self.assertGreater(o["wait"], 0)

    def test_7_summary_helpers_on_synthetic_rows(self):
        rows = []
        for phase, val in ((0, 0.0), (2, 4.0)):
            for sc, vph, p in product(("one_block", "two_block"), (650, 700), (0.5, 0.75)):
                rows.append({"rule": "gd", "cycle_s": 50, "slot_s": 15, "phase_s": phase, "scenario": sc,
                             "vph": vph, "p": p, "d_delay": val, "d_delay_hi": val - 1, "d_delay_lo": val - 2,
                             "gain": False, "loss": False})
        self.assertAlmostEqual(sm.pooled(rows, "gd", 50, 15, 2), 4.0)
        self.assertAlmostEqual(sm.rng(rows, "gd", 50, 15), 4.0)
        self.assertAlmostEqual(sm.pavg(rows, "gd", 50, 15), 2.0)


if __name__ == "__main__":
    unittest.main()
