"""Tests HEAVY_PLAN.md fixes before the run."""
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import ctm  # noqa: E402
import heavy  # noqa: E402


class Heavy(unittest.TestCase):
    def test_1_switch_counter(self):
        arr, d = heavy.inputs(500, 600, 0.75)
        out = ctm.simulate("fixed", (30, 30), ctm.scenario("one_block", 5), arr, d, lost=4)
        self.assertEqual(out["switches"], 59)
        out = ctm.simulate("g0", 15, ctm.scenario("one_block", 5), arr, d, lost=4)
        self.assertLessEqual(out["switches"], 1800 // 15)

    def test_2_p1_lanes_identical(self):
        for scen, vph, lost in (("one_block", 750, 6), ("two_block", 650, 2)):
            arr, d = heavy.inputs(501, vph, 1.0)
            for rule in heavy.RULES:
                a = ctm.simulate(rule, 15, heavy.junction("fifo", scen), arr, d, lost=lost)
                b = ctm.simulate(rule, 15, heavy.junction("bypass", scen), arr, d, lost=lost)
                for k in ("wait", "upstream", "blocked_s", "left", "switches"):
                    self.assertAlmostEqual(a[k], b[k], places=6, msg=(scen, rule, k))

    def test_3_conservation_at_750(self):
        for lane in heavy.LANES:
            arr, d = heavy.inputs(502, 750, 0.75)
            out = ctm.simulate("g1", 15, heavy.junction(lane, "two_block"), arr, d, lost=6)
            self.assertGreater(out["left"], 0)


if __name__ == "__main__":
    unittest.main()
