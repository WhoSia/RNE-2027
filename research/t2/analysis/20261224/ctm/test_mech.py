"""Tests MECH_PLAN.md fixes before the run."""
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import ctm  # noqa: E402
import heavy  # noqa: E402

KEYS = ("wait", "upstream", "blocked_s", "left", "switches")


class Mech(unittest.TestCase):
    def test_1_modes_reproduce_symmetric_lost_time(self):
        arr, d = heavy.inputs(600, 700, 0.75)
        j = ctm.scenario("one_block", 5)
        for rule in ("g0", "g1"):
            a = ctm.simulate(rule, 15, j, arr, d, lost=0)
            b = ctm.simulate(rule, 15, j, arr, d, lost=6, lost_mode="none")
            c = ctm.simulate(rule, 15, j, arr, d, lost=6)
            e = ctm.simulate(rule, 15, j, arr, d, lost=6, lost_mode="both")
            for k in KEYS:
                self.assertEqual(a[k], b[k], (rule, k))
                self.assertEqual(c[k], e[k], (rule, k))

    def test_2_lost_time_only_on_one_direction(self):
        arr, d = heavy.inputs(601, 500, 0.5)
        j = ctm.scenario("one_block", 5)
        a = ctm.simulate("fixed", (30, 30), j, arr, d, lost=6, lost_mode="into_A")
        self.assertEqual((a["switchins_A"], a["green_A"], a["green_B"]), (29, 30 + 29 * 24, 900))
        b = ctm.simulate("fixed", (30, 30), j, arr, d, lost=6, lost_mode="into_B")
        self.assertEqual((b["green_A"], b["green_B"]), (900, 30 * 24))

    def test_3_futile_switch_ins(self):
        """S never empties; A gets a vehicle every 2 s, every fourth bound for S, so T vehicles keep waiting.
        By LWR the bypass S lane spills back to its entrance only after ~200 s, so the horizon is 180 s."""
        arr = [(t % 2 == 0, t % 4 == 0) for t in range(1800)]
        d = [ctm.S if i % 4 == 0 else ctm.T for i in range(1800)]
        closed = ctm.LinkSpec(5, green=0)
        fifo = ctm.Junction(closed, ctm.LinkSpec(20), ctm.LinkSpec(20), 20, 0)
        bypass = ctm.Junction(closed, ctm.LinkSpec(20), ctm.LinkSpec(20), 20, 20, True)
        f = ctm.simulate("linear", 15, fifo, arr, d, lost=4, horizon=180)
        b = ctm.simulate("linear", 15, bypass, arr, d, lost=4, horizon=180)
        self.assertGreater(f["futile_A"], 0)
        self.assertEqual(b["futile_A"], 0)
        self.assertLessEqual(f["futile_A"], f["switchins_A"])

    def test_4_green_and_lost_seconds_add_up(self):
        arr, d = heavy.inputs(603, 650, 0.75)
        for lane in heavy.LANES:
            out = ctm.simulate("g1", 15, heavy.junction(lane, "two_block"), arr, d, lost=6)
            lost_s = 1800 - out["green_A"] - out["green_B"]
            self.assertLessEqual(lost_s, out["switches"] * 6)
            self.assertGreaterEqual(lost_s, out["switches"] * 6 - 6)


if __name__ == "__main__":
    unittest.main()
