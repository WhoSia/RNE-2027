"""LWR kinematic-wave hand calculations checked against the CTM.

Fundamental diagram in cell units: free-flow speed v = 1, wave speed w = 1, jam density k_j = 1,
capacity Q = 0.5 (critical density 0.5). A shock between states (k1, q1) and (k2, q2) moves at
u = (q2 - q1) / (k2 - k1) (Rankine-Hugoniot). Derivations are in LWR_CHECK.md.
"""
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import ctm  # noqa: E402

S, T, B = ctm.S, ctm.T, ctm.B
JAM = 1 - 1e-6


def jammed_from_end(n):
    j = 0
    for x in reversed(n):
        if x < JAM:
            break
        j += 1
    return j


class ShockWaves(unittest.TestCase):
    def test_red_light_shock_reaches_the_entrance_at_L_times_1_minus_q_over_q(self):
        """Steady free flow q = 0.25 on L = 20 cells; the exit turns red at t = 0.
        Shock: u = (0 - q) / (1 - q) = -1/3 cell/s. Jam tail reaches the entrance at L (1-q)/q = 60 s."""
        q, L = 0.25, 20
        link = ctm.Link(ctm.LinkSpec(L))
        link.n = [q] * L
        tail, blocked_at = {}, None
        for t in range(120):
            r = link.room()
            link.step(t, exit_open=False)
            link.add(min(q, r))
            tail[t + 1] = jammed_from_end(link.n)
            if blocked_at is None and r < q - 1e-9:
                blocked_at = t
        self.assertLessEqual(abs(blocked_at - 60), 2, blocked_at)
        for t in (15, 30, 45):
            self.assertLessEqual(abs(tail[t] - t / 3), 1, (t, tail[t]))

    def test_discharge_wave_moves_back_at_w(self):
        """Jammed link (k = 1), exit opens at t = 0 at capacity. The start-up wave between jam (1, 0) and
        capacity (0.5, 0.5) moves at u = (0.5 - 0) / (0.5 - 1) = -1 cell/s: the cell j places upstream of the
        exit starts to move at t = j. Outflow is Q from the first second."""
        L = 20
        link = ctm.Link(ctm.LinkSpec(L))
        link.n = [1.0] * L
        first_move = {}
        outs = []
        for t in range(L + 2):
            outs.append(link.step(t, exit_open=True))
            for i, x in enumerate(link.n):
                if x < JAM and i not in first_move:
                    first_move[i] = t
        self.assertTrue(all(abs(o - ctm.Q) < 1e-12 for o in outs))
        for j in (0, 5, 10, 19):
            self.assertLessEqual(abs(first_move[L - 1 - j] - j), 1, (j, first_move[L - 1 - j]))

    def test_storage_fills_at_L_over_q(self):
        """Empty link, inflow q, red exit: all inflow is stored, so the entrance blocks at L k_j / q."""
        for q, L in ((0.25, 20), (0.5, 10), (0.125, 5)):
            link = ctm.Link(ctm.LinkSpec(L))
            for t in range(400):
                r = link.room()
                link.step(t, exit_open=False)
                link.add(min(q, r))
                if r < q - 1e-9:
                    break
            self.assertLessEqual(abs(t - L / q), 2, (q, L, t))


def run_junction(pocket, steps=260, q=0.25, share_s=0.5, la=20, ls=5):
    """A gets constant fluid inflow q (share_s to S), always green; S never exits; T and B always exit."""
    j = ctm.Junction(ctm.LinkSpec(ls, green=0), ctm.LinkSpec(20), ctm.LinkSpec(20), la, pocket)
    links = {S: ctm.Link(j.s_link), T: ctm.Link(j.t_link), B: ctm.Link(j.b_link)}
    a = ctm.SharedApproach(la, pocket)
    log = []
    for t in range(steps):
        rooms = {k: L.room() for k, L in links.items()}
        for L in links.values():
            L.step(t)
        a.arrive(S, q * share_s)
        a.arrive(T, q * (1 - share_s))
        moved, _, _ = a.step(True, rooms)
        for k, x in moved.items():
            links[k].add(x)
        log.append((links[S].entered, links[T].entered, ctm.total(a.outside), links[S].full()))
    return log


def first(log, cond):
    return next(t for t, row in enumerate(log) if cond(row))


class JunctionSpillback(unittest.TestCase):
    """Approach A: 20 cells, inflow 0.25 veh/s, half to S. S (5 cells) never empties.

    Front reaches the stopline at t ~ 20; S then receives 0.125 veh/s and is full at t ~ 20 + 5/0.125 = 60.
    Shared lane (FIFO): the front S vehicle stops every movement, so T stops at ~60 and a shock
    u = -0.25/(1-0.25) = -1/3 cell/s runs up A, reaching its entrance at ~60 + 20*3 = 120.
    Separate lanes over the whole approach (pocket = 20): only the S lane jams; its inflow is 0.125 at
    density 0.125, so u = -0.125/0.875 = -1/7 and the jam reaches the lane entrance at ~60 + 20*7 = 200.
    There the FIFO diverge at the entrance stops T too; T vehicles already in their lane still need
    20 s to clear it, so T entries end at ~220."""

    def test_shared_lane_timeline(self):
        log = run_junction(pocket=0)
        t_full = first(log, lambda r: r[3])
        self.assertLessEqual(abs(t_full - 60), 3, t_full)
        t_stop = first(log, lambda r: r[1] >= log[-1][1] - 1e-9)
        self.assertLessEqual(abs(t_stop - 60), 3, t_stop)
        t_out = first(log, lambda r: r[2] > 0.3)
        self.assertLessEqual(abs(t_out - 120), 4, t_out)

    def test_separate_lanes_timeline(self):
        log = run_junction(pocket=20)
        t_full = first(log, lambda r: r[3])
        self.assertLessEqual(abs(t_full - 60), 3, t_full)
        t_out = first(log, lambda r: r[2] > 0.3)
        self.assertLessEqual(abs(t_out - 200), 6, t_out)
        t_stop = first(log, lambda r: r[1] >= log[-1][1] - 1e-9)
        self.assertLessEqual(abs(t_stop - 220), 6, t_stop)
        self.assertGreater(log[150][1], log[70][1] + 8)  # T keeps flowing well after S is full


if __name__ == "__main__":
    unittest.main()
