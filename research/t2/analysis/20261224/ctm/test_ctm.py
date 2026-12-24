"""Unit tests for ctm.py: cell rules, FIFO diverge, geometry invariance, reuse of the shared-lane rules."""
import sys
import unittest
from collections import deque
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "shared_lane"))
import ctm  # noqa: E402
import shared_lane as sl  # noqa: E402

S, T, B = ctm.S, ctm.T, ctm.B


def bernoulli(seed, vph, p):
    arr = sl.ab.demand(seed, vph)
    u = sl.dest_draws(seed)
    return arr, [S if x < p else T for x in u]


class Cells(unittest.TestCase):
    def test_capacity_and_free_flow_speed(self):
        link = ctm.Link(ctm.LinkSpec(10))
        outs = []
        for t in range(60):
            r = link.room()
            outs.append(link.step(t, exit_open=True))
            link.add(min(0.9, r))  # demand above capacity is cut to Q by receiving
        self.assertTrue(all(o <= ctm.Q + 1e-12 for o in outs))
        self.assertAlmostEqual(outs[-1], ctm.Q)
        self.assertEqual(next(t for t, o in enumerate(outs) if o > 0), 10)  # first exit after 10 cells

    def test_single_pulse_keeps_its_shape(self):
        link = ctm.Link(ctm.LinkSpec(8))
        link.add(0.5)
        seen = []
        for t in range(12):
            seen.append(link.step(t, exit_open=True))
        self.assertEqual(seen.index(0.5), 7)
        self.assertAlmostEqual(sum(seen), 0.5)

    def test_daganzo_formula(self):
        y = ctm.daganzo_fifo(0.5, {S: 0.5, T: 0.5}, {S: 0.1, T: 0.5})
        self.assertAlmostEqual(y[S], 0.1)
        self.assertAlmostEqual(y[T], 0.1)  # T is held back by the S share
        y = ctm.daganzo_fifo(0.5, {S: 0.5, T: 0.5}, {S: 0.0, T: 0.5})
        self.assertEqual((y[S], y[T]), (0.0, 0.0))
        y = ctm.daganzo_fifo(0.5, {S: 0.0, T: 1.0}, {S: 0.0, T: 0.5})
        self.assertAlmostEqual(y[T], 0.5)  # no S share, S's room does not matter

    def test_take_fifo_front_blocks(self):
        dq = deque([(0.3, S), (0.7, T)])
        rooms = {S: 0.0, T: 0.5}
        self.assertEqual(ctm.take_fifo(dq, 0.5, rooms), [])
        self.assertEqual(list(dq), [(0.3, S), (0.7, T)])
        rooms = {S: 0.1, T: 0.5}
        out = ctm.take_fifo(dq, 0.5, rooms)
        self.assertEqual(out, [(0.1, S)])  # stops inside the S parcel; T behind waits
        rooms = {S: 0.5, T: 0.5}
        out = ctm.take_fifo(deque([(0.3, S), (0.7, T)]), 0.5, rooms)
        self.assertEqual([k for _, k in out], [S, T])
        self.assertAlmostEqual(sum(x for x, _ in out), 0.5)


class Junction(unittest.TestCase):
    def blocked_case(self, pocket):
        j = ctm.scenario("one_block", 5, approach_cells=4, pocket=pocket)
        a = ctm.SharedApproach(j.approach_cells, j.pocket)
        a.arrive(S)
        a.arrive(T)
        rooms = {S: 0.0, T: 0.5, B: 0.5}
        moved_t, blocked_any = 0.0, 0
        for _ in range(20):
            moved, blocked, _ = a.step(True, dict(rooms))
            moved_t += moved[T]
            blocked_any += blocked
        return moved_t, blocked_any

    def test_front_vehicle_holds_the_lane(self):
        moved_t, blocked = self.blocked_case(pocket=0)
        self.assertEqual(moved_t, 0.0)
        self.assertGreater(blocked, 0)

    def test_pocket_lets_the_other_movement_go(self):
        moved_t, _ = self.blocked_case(pocket=2)
        self.assertAlmostEqual(moved_t, 1.0)

    def test_conservation_and_bounds(self):
        # simulate() asserts conservation and 0 <= n <= 1 for every link
        for pocket in (0, 5, 20):
            j = ctm.scenario("two_block", 5, pocket=pocket)
            for p in (1.0, 0.5):
                arr, dests = bernoulli(361, 700, p)
                out = ctm.simulate("g1", 15, j, arr, dests, lost=4)
                self.assertGreater(out["crossed"], 0)
                self.assertLessEqual(out["blocked_s"], out["green_s"])

    def test_pocket_is_invisible_at_p1(self):
        arr, dests = bernoulli(362, 600, 1.0)
        for rule in ctm.RULES:
            a = ctm.simulate(rule, 15, ctm.scenario("one_block", 5), arr, dests, lost=4)
            b = ctm.simulate(rule, 15, ctm.scenario("one_block", 5, pocket=6), arr, dests, lost=4)
            for k in ("blocked_s", "left", "crossed"):
                self.assertAlmostEqual(a[k], b[k], places=6, msg=(rule, k))
            self.assertAlmostEqual(a["wait"], b["wait"], places=6, msg=rule)

    def test_no_behind_without_a_second_movement(self):
        arr, dests = bernoulli(363, 700, 1.0)
        self.assertEqual(ctm.simulate("g0", 30, ctm.scenario("one_block", 5), arr, dests)["behind_s"], 0)
        arr, dests = bernoulli(363, 700, 0.5)
        self.assertGreater(ctm.simulate("linear", 60, ctm.scenario("one_block", 5), arr, dests)["behind_s"], 0)

    def test_fixed_plan_runs(self):
        arr, dests = bernoulli(364, 500, 0.5)
        out = ctm.simulate("fixed", (30, 30), ctm.scenario("one_block", 5), arr, dests, lost=4)
        self.assertGreater(out["left"], 0)


class RulesReused(unittest.TestCase):
    def test_weight_matches_shared_lane_rule_on_a_stopped_queue(self):
        """Same queue and link occupancy as integer vehicles: the CTM weight equals the old one."""
        j = ctm.scenario("one_block", 5)
        a = ctm.SharedApproach(j.approach_cells, 0)
        order = [S, T, T, S, S, T, S]
        for i, k in enumerate(order):  # vehicles standing at the stopline end, front first
            a.shared[-1 - i].append((1.0, k))
            a.tot[-1 - i] = 1.0
        links = {S: ctm.Link(j.s_link), T: ctm.Link(j.t_link), B: ctm.Link(j.b_link)}
        links[S].n[:3] = [1.0, 1.0, 1.0]
        links[T].n[:2] = [1.0, 1.0]
        old_links = sl.make_links("one_block", 5)
        for i in range(3):
            old_links[sl.S].occupied[i] = (f"s{i}", 0, 0)
        for i in range(2):
            old_links[sl.T].occupied[i] = (f"t{i}", 0, 0)
        queue = deque((i, sl.S if k == S else sl.T) for i, k in enumerate(order))
        for rule in ctm.RULES:
            self.assertAlmostEqual(ctm.weight(rule, a, links), sl.weight(rule, queue, old_links), msg=rule)

    def test_send_tests_differ_when_entry_is_taken_but_link_not_full(self):
        j = ctm.scenario("one_block", 5)
        a = ctm.SharedApproach(j.approach_cells, 0)
        a.shared[-1].append((1.0, S))
        a.tot[-1] = 1.0
        links = {S: ctm.Link(j.s_link), T: ctm.Link(j.t_link), B: ctm.Link(j.b_link)}
        links[S].n[0] = 1.0
        self.assertTrue(ctm.can_send(a, links, "not_full"))
        self.assertFalse(ctm.can_send(a, links, "entry"))


if __name__ == "__main__":
    unittest.main()
