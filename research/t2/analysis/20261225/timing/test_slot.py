"""Tests SLOT_PLAN.md fixes before the run."""
import ast
import copy
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import timing as tm  # noqa: E402

ctm, heavy = tm.ctm, tm.heavy
KEYS = ("wait", "upstream", "blocked_s", "switches", "green_A", "green_B", "switchins_A", "left", "crossed")


def state(j, a_dests, n_b, s_full):
    links = {ctm.S: ctm.Link(j.s_link), ctm.T: ctm.Link(j.t_link), ctm.B: ctm.Link(j.b_link)}
    if s_full:
        links[ctm.S].n = [1.0] * len(links[ctm.S].n)
    app = [ctm.SharedApproach(j.approach_cells, j.pocket, j.shared_stopline), ctm.SimpleApproach(j.approach_cells)]
    for k in a_dests:
        app[0].arrive(k)
    for _ in range(n_b):
        app[1].arrive()
    for _ in range(2 * j.approach_cells):  # bring the queues to the stopline under red
        for a in app:
            a.step(False, {k: L.room() for k, L in links.items()})
    return app, links


def at(j, t, app, links):
    rooms = {k: L.room() for k, L in links.items()}
    for L in links.values():
        L.step(t)
    return rooms


def snap(app, links):
    return ([round(a.amount(), 9) for a in app], {k: list(L.n) for k, L in links.items()})


class Slot(unittest.TestCase):
    def test_1_defaults_reproduce_outputs_before_the_change(self):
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
                        self.assertEqual(o["sred_decisions"], 0)
        self.assertEqual(now, before)

    def test_2_oracle_shadow_changes_nothing(self):
        arr, d = heavy.inputs(1301, 700, 0.75)
        for sc in ("one_block", "two_block"):
            j = tm.junction("fifo", sc, (20, 40), 0)
            for slot, lost in ((10, 0), (15, 4), (25, 4)):
                for rule in tm.RULES:
                    x = ctm.simulate(rule, slot, j, arr, d, lost=lost, shadow=tm.OTHER[rule])
                    y = ctm.simulate(rule, slot, j, arr, d, lost=lost, shadow=tm.OTHER[rule], oracle=True)
                    for k in KEYS + ("disagree", "decisions"):
                        self.assertEqual(x[k], y[k], (sc, slot, lost, rule, k))
                    self.assertGreater(y["sred_decisions"], 0)
                    self.assertLessEqual(y["dis_shadow_oracle"], y["disagree"])

    def test_3_oracle_picks_on_built_states(self):
        j = tm.junction("fifo", "one_block", (20, 40), 0)
        t_red = next(t for t in range(1, 200) if not j.s_link.is_green(t) and not j.s_link.is_green(t + 15))
        for phase in (0, 1):
            app, links = state(j, [ctm.S] * 5, 5, True)
            rooms = at(j, t_red, app, links)
            pick, got = ctm.oracle_pick(app, links, phase, t_red, 15, t_red, lambda a: 4, rooms)
            self.assertEqual(pick, 1, (phase, got))
        t_green = next(t for t in range(1, 200) if all(j.s_link.is_green(s) for s in range(t, t + 15)))
        app, links = state(j, [ctm.S, ctm.T] * 3, 0, False)
        rooms = at(j, t_green, app, links)
        pick, got = ctm.oracle_pick(app, links, 1, t_green, 15, t_green, lambda a: 4, rooms)
        self.assertEqual(pick, 0, got)
        self.assertGreater(got[0], 0)

    def test_4_lost_time_and_live_state(self):
        j = tm.junction("fifo", "one_block", (20, 40), 0)
        t = next(t for t in range(1, 200) if all(j.s_link.is_green(s) for s in range(t, t + 15)))

        def run(phase, ready_at, lost):
            app, links = state(j, [ctm.T] * 10, 0, False)
            rooms = at(j, t, app, links)
            before = snap(app, links)
            _, got = ctm.oracle_pick(app, links, phase, t, 15, ready_at, lambda a: lost, rooms)
            self.assertEqual(snap(app, links), before)
            return got[0]

        self.assertEqual(run(0, t, 0), run(0, t, 4))          # keeping A charges no lost time
        self.assertLess(run(1, t, 4), run(1, t, 0))           # switching into A charges it
        self.assertLess(run(0, t + 3, 0), run(0, t, 0))       # lost time still running is kept

    def test_5_point_20_4_is_the_ratio_point_4_20(self):
        # SLOT_PLAN.md test 5 names (Δ 15, ℓ 4), but Δ = 15 s is not in the plan's grid; the plan's own
        # grid point shared with the ratio test is (Δ 20, ℓ 4) = ratio (4, 20), checked here instead.
        self.assertIn(20, tm.SL_SLOTS)
        self.assertIn(4, tm.SL_LOSTS)
        self.assertIn((4, 20), tm.RT_POINTS)
        arr, d = heavy.inputs(1305, 650, 0.5)
        for sc in ("one_block", "two_block"):
            j = tm.junction("fifo", sc, (20, 40), 0)
            for rule in tm.RULES:
                a = ctm.simulate(rule, 20, j, arr, d, lost=4, test="entry")
                b = ctm.simulate(rule, 20, j, arr, d, lost=4, test="entry", oracle=True,
                                 shadow="g1" if rule == "g0" else None)
                for k in KEYS:
                    self.assertEqual(a[k], b[k])

    def test_6_size_and_seeds(self):
        self.assertEqual(len(tm.sl_conditions()) * len(tm.SL_SEEDS) * len(tm.SL_RULES), 23040)
        used = (set(tm.SEEDS) | set(tm.GR_SEEDS) | set(tm.RM_SEEDS) | set(tm.HD_SEEDS) | set(tm.DD_SEEDS)
                | set(tm.RT_SEEDS) | set(range(350, 680)))
        self.assertFalse(set(tm.SL_SEEDS) & used)


if __name__ == "__main__":
    unittest.main()
