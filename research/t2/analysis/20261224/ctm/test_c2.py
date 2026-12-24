"""Tests C2_PLAN.md fixes before the run."""
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "shared_lane"))
import ctm  # noqa: E402
import shared_lane as sl  # noqa: E402

S, T, B = ctm.S, ctm.T, ctm.B
RULES = ("linear", "g0", "g0.5", "g1", "g1.5")


def junctions(scenario, short):
    return (ctm.scenario(scenario, short),
            ctm.scenario(scenario, short, pocket=ctm.CU, shared_stopline=True))


def inputs(seed, vph, p):
    return sl.ab.demand(seed, vph), [S if x < p else T for x in sl.dest_draws(seed)]


class C2(unittest.TestCase):
    def test_1_p1_lanes_identical(self):
        for scen, short, vph, lost, seed in (("one_block", 5, 500, 4, 401), ("two_block", 5, 700, 0, 402)):
            arr, d = inputs(seed, vph, 1.0)
            fifo, bypass = junctions(scen, short)
            for rule in RULES:
                for slot in (15, 60):
                    a = ctm.simulate(rule, slot, fifo, arr, d, lost=lost)
                    b = ctm.simulate(rule, slot, bypass, arr, d, lost=lost)
                    for k in ("wait", "upstream", "blocked_s", "left", "crossed"):
                        self.assertAlmostEqual(a[k], b[k], places=6, msg=(scen, rule, slot, k))

    def test_2_bypass_stopline_capacity(self):
        app = ctm.SharedApproach(4, 4, shared_stopline=True)
        app.pocket[S].n = [1.0] * 4
        app.pocket[T].n = [1.0] * 4
        moved, blocked, demand = app.step(True, {S: 0.5, T: 0.5, B: 0.5})
        self.assertAlmostEqual(moved[S] + moved[T], ctm.Q)
        self.assertAlmostEqual(moved[S], moved[T])
        self.assertEqual((blocked, demand), (0, 2))

    def test_3_hand_case_front_vehicle(self):
        for pocket, shared, t_moves in ((0, False, False), (4, True, True)):
            app = ctm.SharedApproach(4, pocket, shared)
            app.arrive(S)
            app.arrive(T)
            moved_t = 0.0
            for _ in range(20):
                moved, _, _ = app.step(True, {S: 0.0, T: 0.5, B: 0.5})
                moved_t += moved[T]
            self.assertEqual(moved_t > 0.99, t_moves, pocket)

    def test_4_conservation_both_lanes(self):
        for j in junctions("two_block", 5):
            for p in (0.75, 0.5):
                arr, d = inputs(403, 700, p)
                out = ctm.simulate("g1", 15, j, arr, d, lost=4)
                self.assertGreater(out["left"], 0)
                self.assertLessEqual(out["blocked_s"], out["green_s"])


if __name__ == "__main__":
    unittest.main()
