"""Tests PLAN.md fixes before the run."""
import ast
import inspect
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import timing as tm  # noqa: E402

ctm, heavy = tm.ctm, tm.heavy
KEYS = ("wait", "upstream", "blocked_s", "left", "switches", "green_A", "green_B")


def same(a, b):
    return all(a[k] == b[k] for k in KEYS)


class Timing(unittest.TestCase):
    def test_1_defaults_reproduce_outputs_before_the_change(self):
        """fingerprint_before.txt was computed with ctm.py at 2193f3a, before grid_phase and windows existed."""
        before = ast.literal_eval((HERE / "fingerprint_before.txt").read_text())
        now = []
        for sc in ("one_block", "two_block"):
            for lane in heavy.LANES:
                j = heavy.junction(lane, sc)
                arr, d = heavy.inputs(700, 700, 0.75)
                for rule in ("g0", "g1", "linear"):
                    for lost in (0, 6):
                        o = ctm.simulate(rule, 15, j, arr, d, lost=lost)
                        now.append((sc, lane, rule, lost, round(o["wait"], 6), round(o["blocked_s"], 6),
                                    o["switches"], round(o["left"], 6)))
                        self.assertTrue(same(o, ctm.simulate(rule, 15, j, arr, d, lost=lost, grid_phase=0)))
                self.assertEqual(tm.junction(lane, sc, 60, 700), j)
        self.assertEqual(now, before)

    def test_2_phase_moves_the_decision_grid(self):
        times, orig = [], ctm.choose

        def spy(*a, **k):
            times.append(inspect.currentframe().f_back.f_locals["t"])
            return orig(*a, **k)
        ctm.choose = spy
        try:
            arr, d = heavy.inputs(701, 650, 0.5)
            ctm.simulate("g1", 15, tm.junction("fifo", "one_block", 60, 701), arr, d, lost=6, grid_phase=3,
                         horizon=100)
        finally:
            ctm.choose = orig
        self.assertEqual(times, [3, 18, 33, 48, 63, 78, 93])

    def test_3_schedules(self):
        periodic = ctm.LinkSpec(5, 20, 30, 60)
        # offset 30: red until 30, then green 20 s at the start of each 60 s cycle
        win = ctm.LinkSpec(5, windows=((0, 0, 30),) + tuple((60 * k - 30, 60 * k - 10, 60 * k + 30) for k in range(1, 31)))
        for t in range(1800):
            self.assertEqual(periodic.is_green(t), win.is_green(t), t)
        arr, d = heavy.inputs(702, 700, 0.75)
        a = ctm.Junction(ctm.LinkSpec(5, 20, 0, 60), ctm.LinkSpec(20), periodic, ctm.CU)
        b = ctm.Junction(ctm.LinkSpec(5, windows=tuple((k * 60, k * 60 + 20, k * 60 + 60) for k in range(30))),
                         ctm.LinkSpec(20), win, ctm.CU)
        for rule in tm.RULES:
            self.assertTrue(same(ctm.simulate(rule, 15, a, arr, d, lost=6), ctm.simulate(rule, 15, b, arr, d, lost=6)))
        for seed in tm.SEEDS:
            for link in ("S", "B"):
                w = tm.irregular(seed, link)
                self.assertEqual(w[0][0], 0)
                self.assertGreaterEqual(w[-1][2], tm.HORIZON)
                for (s0, g, e), nxt in zip(w, w[1:] + ((w[-1][2],),)):
                    self.assertTrue(40 <= e - s0 <= 80)
                    self.assertEqual(g - s0, round((e - s0) / 3))
                    self.assertEqual(nxt[0], e)
            fifo, byp = (tm.junction(lane, "two_block", "irregular", seed) for lane in tm.LANES)
            self.assertEqual((fifo.s_link, fifo.b_link), (byp.s_link, byp.b_link))
            self.assertNotEqual(fifo.s_link, fifo.b_link)
        self.assertNotEqual(tm.irregular(700, "S"), tm.irregular(701, "S"))
        self.assertEqual(tm.short_links("two_block", 45, 0)[1], ctm.LinkSpec(5, 15, 22, 45))
        self.assertEqual([tm.short_links("one_block", c, 0)[0].green for c in (45, 50, 60, 70, 90)],
                         [15, 17, 20, 23, 30])

    def test_4_lanes_equal_at_p1(self):
        arr, d = heavy.inputs(703, 700, 1.0)
        for phase, cycle in ((6, 70), (0, "irregular"), (12, 60)):
            for sc in ("one_block", "two_block"):
                f, b = (tm.junction(lane, sc, cycle, 703) for lane in tm.LANES)
                for rule in tm.RULES:
                    x = ctm.simulate(rule, 15, f, arr, d, lost=6, grid_phase=phase)
                    y = ctm.simulate(rule, 15, b, arr, d, lost=6, grid_phase=phase)
                    for k in ("wait", "upstream", "left", "switches"):
                        self.assertAlmostEqual(x[k], y[k], 6, (phase, cycle, sc, rule, k))

    def test_5_size(self):
        self.assertEqual(len(tm.conditions()) * len(tm.SEEDS) * len(tm.LANES) * len(tm.RULES), 38400)


if __name__ == "__main__":
    unittest.main()
