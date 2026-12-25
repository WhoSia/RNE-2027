"""Tests HOLD_PLAN.md fixes before the run."""
import ast
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import timing as tm  # noqa: E402

ctm, heavy = tm.ctm, tm.heavy
KEYS = ("wait", "upstream", "blocked_s", "switches", "green_A", "green_B", "switchins_A", "left", "crossed")


class Hold(unittest.TestCase):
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
                        self.assertEqual(o["held"], 0)
        self.assertEqual(now, before)

    def test_2_hold_is_inert_when_S_is_always_green(self):
        arr, d = heavy.inputs(1001, 700, 0.75)
        for sc in ("one_block", "two_block"):
            s, b = tm.short_links(sc, (20, 40), 0)
            j = ctm.Junction(ctm.LinkSpec(5, 60, 0, 60), ctm.LinkSpec(20), b, ctm.CU)
            for rule in tm.RULES:
                x = ctm.simulate(rule, 15, j, arr, d, lost=6)
                y = ctm.simulate(rule, 15, j, arr, d, lost=6, hold=True)
                for k in KEYS:
                    self.assertEqual(x[k], y[k], (sc, rule, k))
                self.assertEqual(y["held"], 0)

    def test_3_no_switch_into_A_during_S_red_while_B_waits(self):
        seen = 0
        for seed in (1002, 1003):
            arr, d = heavy.inputs(seed, 700, 0.75)
            for red in tm.RM_REDS:
                for lane in tm.LANES:
                    j = tm.junction(lane, "one_block", (20, red), seed)
                    for rule in tm.RULES:
                        x = ctm.simulate(rule, 15, j, arr, d, lost=6)
                        y = ctm.simulate(rule, 15, j, arr, d, lost=6, hold=True)
                        self.assertEqual(y["switchins_A_Sred_Bq"], 0)
                        seen += x["switchins_A_Sred_Bq"]
                        if y["held"]:
                            self.assertGreater(y["held"], 0)
        self.assertGreater(seen, 0)  # the unheld rules do make such switch-ins

    def test_4_size_and_seeds(self):
        n = len(tm.hd_conditions()) * len(tm.HD_SEEDS) * len(tm.LANES) * len(tm.HD_RULES)
        self.assertEqual(n, 11520)
        used = set(tm.SEEDS) | set(tm.GR_SEEDS) | set(tm.RM_SEEDS) | set(range(350, 680))
        self.assertFalse(set(tm.HD_SEEDS) & used)


if __name__ == "__main__":
    unittest.main()
