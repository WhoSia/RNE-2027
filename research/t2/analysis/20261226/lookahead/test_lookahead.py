"""Tests PLAN.md fixes before the run."""
import ast
import random
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import lookahead as la  # noqa: E402

tm, ctm, heavy = la.tm, la.ctm, la.heavy
sys.path.insert(0, str(HERE.parents[1] / "20261225" / "timing"))
import test_slot as ts  # noqa: E402


class Lookahead(unittest.TestCase):
    def test_1_defaults_reproduce_outputs_before_the_change(self):
        before = ast.literal_eval((HERE.parents[1] / "20261225" / "timing" / "fingerprint_before.txt").read_text())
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
        self.assertEqual(now, before)

    def test_2_gd_picks_as_the_oracle_on_built_states(self):
        j = tm.junction("fifo", "one_block", (20, 40), 0)
        t_red = next(t for t in range(1, 200) if not j.s_link.is_green(t) and not j.s_link.is_green(t + 15))
        for phase in (0, 1):
            app, links = ts.state(j, [ctm.S] * 5, 5, True)
            rooms = ts.at(j, t_red, app, links)
            o, _ = ctm.oracle_pick(app, links, phase, t_red, 15, t_red, lambda a: 4, rooms)
            for plan in (True, False):
                g, _ = ctm.count_pick(app, links, phase, t_red, 15, t_red, lambda a: 4, plan=plan)
                self.assertEqual(g, o)
        t_green = next(t for t in range(1, 200) if all(j.s_link.is_green(s) for s in range(t, t + 15)))
        app, links = ts.state(j, [ctm.S, ctm.T] * 3, 0, False)
        rooms = ts.at(j, t_green, app, links)
        o, _ = ctm.oracle_pick(app, links, 1, t_green, 15, t_green, lambda a: 4, rooms)
        for plan in (True, False):
            g, _ = ctm.count_pick(app, links, 1, t_green, 15, t_green, lambda a: 4, plan=plan)
            self.assertEqual(g, o)

    def test_3_estimates_follow_the_derivation(self):
        j = tm.junction("fifo", "one_block", (20, 40), 0)
        t = next(t for t in range(1, 200) if not any(j.s_link.is_green(s) for s in range(t, t + 15)))
        app, links = ts.state(j, [ctm.S] * 10, 0, False)
        _, est = ctm.count_pick(app, links, 0, t, 15, t, lambda a: 0)
        self.assertAlmostEqual(est[0], 5.0)       # the room of an empty 5-cell link
        app, links = ts.state(j, [ctm.T] * 10, 0, False)
        _, est = ctm.count_pick(app, links, 0, t, 15, t, lambda a: 0)
        self.assertAlmostEqual(est[0], 7.5)       # Q * slot
        app, links = ts.state(j, [ctm.S, ctm.T] * 10, 0, True)
        _, est = ctm.count_pick(app, links, 0, t, 15, t, lambda a: 0)
        self.assertAlmostEqual(est[0], 0.0)       # full S at the head holds everyone (FIFO)

    def test_4_gd0_equals_gd_where_no_signal_changes_in_the_slot(self):
        rng = random.Random(14)
        checked = 0
        for sc, red in (("one_block", 40), ("two_block", 60)):
            j = tm.junction("fifo", sc, (20, red), 0)
            for slot in la.SLOTS:
                for t in range(1, 300, 7):
                    specs = (j.s_link, j.t_link, j.b_link)
                    if any(len({sp.is_green(s) for s in range(t, t + slot)}) > 1 for sp in specs):
                        continue
                    app, links = ts.state(j, [rng.choice((ctm.S, ctm.T)) for _ in range(rng.randint(0, 12))],
                                          rng.randint(0, 8), False)
                    for k in (ctm.S, ctm.B):
                        links[k].n = [rng.choice((0.0, 0.5, 1.0)) for _ in links[k].n]
                    for phase in (0, 1):
                        a = ctm.count_pick(app, links, phase, t, slot, t, lambda x: 6, plan=True)
                        b = ctm.count_pick(app, links, phase, t, slot, t, lambda x: 6, plan=False)
                        self.assertEqual(a, b)
                        checked += 1
        self.assertGreater(checked, 50)

    def test_5_red_60_and_red_40_junctions(self):
        for sc in ("one_block", "two_block"):
            j60 = tm.junction("fifo", sc, (20, 60), 0)
            self.assertEqual((j60.s_link.cells, j60.s_link.green, j60.s_link.cycle), (5, 20, 80))
            self.assertEqual([j60.s_link.is_green(t) for t in (0, 19, 20, 79, 80)], [True, True, False, False, True])
            if sc == "two_block":
                self.assertEqual((j60.b_link.green, j60.b_link.offset, j60.b_link.cycle), (20, 40, 80))
            j40 = tm.junction("fifo", sc, (20, 40), 0)
            self.assertEqual((j40.s_link.green, j40.s_link.cycle), (20, 60))

    def test_6_size_and_seeds(self):
        self.assertEqual(len(la.conditions()) * len(la.SEEDS) * len(la.RULES), 28800)
        used = (set(tm.SEEDS) | set(tm.GR_SEEDS) | set(tm.RM_SEEDS) | set(tm.HD_SEEDS) | set(tm.DD_SEEDS)
                | set(tm.RT_SEEDS) | set(tm.SL_SEEDS) | set(range(350, 680)))
        self.assertFalse(set(la.SEEDS) & used)

    def test_7_new_rules_run_and_conserve(self):
        arr, d = heavy.inputs(1401, 700, 0.75)
        j = tm.junction("fifo", "two_block", (20, 60), 0)
        for rule in ("gd", "gd0"):
            o = ctm.simulate(rule, 15, j, arr, d, lost=6)
            self.assertGreater(o["left"], 0)


if __name__ == "__main__":
    unittest.main()
