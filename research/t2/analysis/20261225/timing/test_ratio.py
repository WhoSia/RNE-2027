"""Tests RATIO_PLAN.md fixes before the run."""
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import timing as tm  # noqa: E402

ctm, heavy = tm.ctm, tm.heavy
KEYS = ("wait", "upstream", "blocked_s", "switches", "green_A", "green_B", "left")


class Ratio(unittest.TestCase):
    def test_1_anchor_point_is_the_green_red_setting(self):
        arr, d = heavy.inputs(1201, 700, 0.75)
        for sc in ("one_block", "two_block"):
            j = tm.junction("fifo", sc, (20, 40), 0)
            self.assertEqual(j, tm.junction("fifo", sc, (20, 40), 1201))
            for rule in tm.RULES:
                a = ctm.simulate(rule, 15, j, arr, d, lost=6, test="entry")
                b = ctm.simulate(rule, 15, tm.junction("fifo", sc, (20, 40), 800), arr, d, lost=6)
                for k in KEYS:
                    self.assertEqual(a[k], b[k])

    def test_2_lost_time_and_interval_reach_the_run(self):
        arr, d = heavy.inputs(1202, 650, 0.75)
        j = tm.junction("fifo", "two_block", (20, 40), 0)
        for lost, slot in tm.RT_POINTS:
            out = ctm.simulate("g1", slot, j, arr, d, lost=lost)
            lost_s = tm.HORIZON - out["green_A"] - out["green_B"]
            self.assertLessEqual(lost_s, out["switches"] * lost)
            self.assertGreaterEqual(lost_s, out["switches"] * lost - lost)
            o = ctm.simulate("g1", slot, j, arr, d, lost=lost, shadow="g0")
            self.assertEqual(o["decisions"], (tm.HORIZON - 1) // slot)

    def test_3_zero_lost_time_is_the_earlier_behaviour(self):
        arr, d = heavy.inputs(1203, 700, 0.5)
        j = tm.junction("fifo", "one_block", (20, 40), 0)
        for slot in (10, 15, 20):
            for rule in tm.RULES:
                a = ctm.simulate(rule, slot, j, arr, d, lost=0)
                b = ctm.simulate(rule, slot, j, arr, d, lost=6, lost_mode="none")
                for k in KEYS:
                    self.assertEqual(a[k], b[k])

    def test_4_size_and_seeds(self):
        self.assertEqual(len(tm.RT_POINTS), 17)
        self.assertEqual(len(set(tm.RT_POINTS)), 17)
        self.assertEqual(len(tm.rt_conditions()) * len(tm.RT_SEEDS) * len(tm.RULES), 16320)
        used = (set(tm.SEEDS) | set(tm.GR_SEEDS) | set(tm.RM_SEEDS) | set(tm.HD_SEEDS) | set(tm.DD_SEEDS)
                | set(range(350, 680)))
        self.assertFalse(set(tm.RT_SEEDS) & used)


if __name__ == "__main__":
    unittest.main()
