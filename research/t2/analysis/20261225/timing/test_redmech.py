"""Tests REDMECH_PLAN.md fixes before the run."""
import ast
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import timing as tm  # noqa: E402

ctm, heavy = tm.ctm, tm.heavy
KEYS = ("wait", "upstream", "blocked_s", "behind_s", "lost_green", "green_s", "switches", "green_A", "green_B",
        "switchins_A", "futile_A", "switchins_A_Sred", "left", "crossed", "s_full_s")


class RedMech(unittest.TestCase):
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
                        self.assertEqual((o["disagree"], o["decisions"]), (0, 0))
        self.assertEqual(now, before)

    def test_2_shadow_does_not_change_the_run(self):
        for red in tm.RM_REDS:
            for sc in ("one_block", "two_block"):
                arr, d = heavy.inputs(901, 700, 0.75)
                j = tm.junction("fifo", sc, (20, red), 901)
                for rule in tm.RULES:
                    a = ctm.simulate(rule, 15, j, arr, d, lost=6)
                    b = ctm.simulate(rule, 15, j, arr, d, lost=6, shadow=tm.OTHER[rule])
                    for k in KEYS:
                        self.assertEqual(a[k], b[k], (red, sc, rule, k))
                    self.assertEqual(b["decisions"], 1799 // 15)

    def test_3_self_shadow_never_disagrees(self):
        arr, d = heavy.inputs(902, 650, 0.5)
        for rule in tm.RULES:
            o = ctm.simulate(rule, 15, tm.junction("fifo", "two_block", (20, 60), 902), arr, d, lost=6, shadow=rule)
            self.assertEqual(o["disagree"], 0)
            self.assertGreater(o["decisions"], 0)

    def test_4_full_seconds_match_the_trace(self):
        arr, d = heavy.inputs(903, 700, 0.75)
        for red in tm.RM_REDS:
            trace = []
            j = tm.junction("fifo", "one_block", (20, red), 903)
            o = ctm.simulate("g1", 15, j, arr, d, lost=6, trace=trace)
            self.assertEqual(o["s_full_s"], sum(row[3][0] >= j.s_link.cells - 1e-6 for row in trace))
            self.assertGreater(o["s_full_s"], 0)

    def test_5_size_and_seeds(self):
        n = len(tm.rm_conditions()) * len(tm.RM_SEEDS) * len(tm.LANES) * len(tm.RULES)
        self.assertEqual(n, 5760)
        used = set(tm.SEEDS) | set(tm.GR_SEEDS) | set(range(350, 680))
        self.assertFalse(set(tm.RM_SEEDS) & used)


if __name__ == "__main__":
    unittest.main()
