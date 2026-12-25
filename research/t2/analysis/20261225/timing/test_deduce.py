"""Tests DEDUCE_PLAN.md fixes before the run."""
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import timing as tm  # noqa: E402

ctm, heavy = tm.ctm, tm.heavy
EPS = 1e-9


def fill_time(L):
    """S red, entrance fed at capacity Q whenever there is room: seconds until the link is full."""
    link = ctm.Link(ctm.LinkSpec(L))
    for t in range(1, 10 * L + 50):
        room = link.room()
        link.step(t, exit_open=False)
        link.add(min(ctm.Q, room))
        if link.full():
            return t
    return None


def startup_delay(L):
    """A full link whose exit opens at t = 0: seconds until its entrance first has room."""
    link = ctm.Link(ctm.LinkSpec(L))
    link.n = [ctm.N] * L
    for t in range(0, 3 * L + 10):
        if link.room() > EPS:
            return t
        link.step(t, exit_open=True)
    return None


class Deduce(unittest.TestCase):
    def test_1_L5_builds_the_earlier_junctions(self):
        for sc in ("one_block", "two_block"):
            for lane in tm.LANES:
                for cyc in (60, (20, 40), (20, 60), (30, 50)):
                    self.assertEqual(tm.junction(lane, sc, cyc, 0, 5), tm.junction(lane, sc, cyc, 0))
        j = tm.junction("fifo", "one_block", (20, 40), 0, 5)
        arr, d = heavy.inputs(1101, 700, 0.75)
        self.assertEqual(ctm.simulate("g1", 15, j, arr, d, lost=6)["wait"],
                         ctm.simulate("g1", 15, tm.junction("fifo", "one_block", (20, 40), 0), arr, d, lost=6)["wait"])

    def test_2_lengths_and_schedule(self):
        for L in tm.DD_SHORTS:
            for sc in ("one_block", "two_block"):
                s, b = tm.short_links(sc, (tm.DD_GREEN, 50), 0, L)
                self.assertEqual(s.cells, L)
                self.assertEqual(b.cells, L if sc == "two_block" else 20)
                seq = [s.is_green(t) for t in range(160)]
                self.assertEqual(seq[:80], [True] * 30 + [False] * 50)
                self.assertEqual(seq[80:160], [True] * 30 + [False] * 50)

    def test_3_fill_and_startup_times_used_in_the_derivation(self):
        for L in tm.DD_SHORTS:
            self.assertLessEqual(abs(fill_time(L) - 2 * L), 1, L)
            self.assertLessEqual(abs(startup_delay(L) - L), 1, L)

    def test_4_size_and_seeds(self):
        n = len(tm.dd_conditions()) * len(tm.DD_SEEDS) * len(tm.RULES)
        self.assertEqual(n, 60480)
        used = set(tm.SEEDS) | set(tm.GR_SEEDS) | set(tm.RM_SEEDS) | set(tm.HD_SEEDS) | set(range(350, 680))
        self.assertFalse(set(tm.DD_SEEDS) & used)


if __name__ == "__main__":
    unittest.main()
