"""The five tests PLAN.md fixes before the run."""
import sys
import unittest
from collections import deque
from pathlib import Path

import shared_lane as sl

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "penalty_rhythm"))
import penalty_rhythm as pr  # noqa: E402

CASES = (("one_block", 5, 500, 4, 15, 351), ("two_block", 5, 700, 0, 5, 352), ("one_block", 10, 400, 4, 60, 353))


class SharedLane(unittest.TestCase):
    def test_1_p1_reproduces_existing_model(self):
        for scenario, short, vph, lost, slot, seed in CASES:
            for lane in sl.LANES:
                for rule in ("g0", "g0.5", "g1", "g1.5", "queue_only"):
                    new = sl.simulate(rule, slot, lane, 1.0, scenario, short, vph, lost, seed)["wait"]
                    old = pr.simulate(rule, slot, scenario, short, vph, lost, "periodic", seed)
                    self.assertEqual(new, old, (lane, rule, scenario))
                for rule, old_rule in (("linear", "linear"), ("g0", "linear_skip")):
                    new = sl.simulate(rule, slot, lane, 1.0, scenario, short, vph, lost, seed)
                    old = sl.ab.simulate(old_rule, slot, scenario, short, vph, lost, seed)
                    self.assertEqual((new["wait"], new["blocked_s"]), old, (lane, rule, scenario))

    def test_2_conservation_holds(self):
        # simulate() asserts conservation per approach, per link and per destination count
        for lane in sl.LANES:
            for p in sl.PS:
                out = sl.simulate("g1", 15, lane, p, "two_block", 5, 700, 4, 354)
                self.assertGreater(out["crossed"], 0)
                self.assertLessEqual(out["upstream"], out["wait"])
                self.assertEqual(out["wait"], out["wait_S"] + out["wait_T"] + out["wait_B"])

    def test_3_bypass_never_blocks_behind(self):
        for p in (0.75, 0.5, 0.25):
            for rule in sl.RULES:
                out = sl.simulate(rule, 15, "bypass", p, "one_block", 5, 600, 4, 355)
                self.assertEqual(out["behind_s"], 0)
        fifo = sl.simulate("g0", 15, "fifo", 0.5, "one_block", 5, 600, 4, 355)
        self.assertGreater(fifo["behind_s"], 0)

    def test_4_hand_built_head_of_line_case(self):
        for lane, moved in (("fifo", None), ("bypass", sl.T)):
            links = sl.make_links("one_block", 5)
            links[sl.S].accept(("x", 0, 0))  # cell 0 of S taken
            queue = deque([(0, sl.S), (1, sl.T)])
            k, blocked, behind = sl.discharge(lane, queue, links, 1, 0)
            self.assertEqual(k, moved)
            if lane == "fifo":
                self.assertEqual((blocked, behind, list(queue)), (1, 1, [(0, sl.S), (1, sl.T)]))
            else:
                self.assertEqual((blocked, behind, list(queue)), (0, 0, [(0, sl.S)]))
                self.assertIn(0, links[sl.T].occupied)

    def test_5_destinations_shared_and_nested(self):
        u = sl.dest_draws(356)
        self.assertEqual(u, sl.dest_draws(356))
        self.assertNotEqual(u, sl.dest_draws(357))
        for lo, hi in zip(sl.PS[1:], sl.PS):  # smaller p sends a subset of vehicles to S
            self.assertTrue(all((x < hi) or not (x < lo) for x in u))
        n_s = [sum(x < p for x in u[:500]) for p in sl.PS]
        self.assertEqual(n_s, sorted(n_s, reverse=True))


if __name__ == "__main__":
    unittest.main()
