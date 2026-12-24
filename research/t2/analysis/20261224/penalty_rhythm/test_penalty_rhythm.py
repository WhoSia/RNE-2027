import unittest

import penalty_rhythm as p


class PenaltyRhythm(unittest.TestCase):
    def test_endpoints_reproduce_earlier_rules(self):
        for scenario, vph, slot, seed in (("one_block", 500, 15, 1), ("two_block", 700, 5, 2)):
            for new, old in (("g0", "linear_skip"), ("g1", "normalized")):
                self.assertEqual(p.simulate(new, slot, scenario, 5, vph, 4, "periodic", seed),
                                 p.ab.simulate(old, slot, scenario, 5, vph, 4, seed)[0], (new, old))

    def test_irregular_reds_keep_one_third_green(self):
        windows = p.irregular_reds(3, 0)
        start = 0
        for red_from, end in windows:
            self.assertTrue(40 <= end - start <= 80)
            self.assertAlmostEqual((red_from - start) / (end - start), 1 / 3, delta=0.01)
            start = end
        self.assertNotEqual(windows, p.irregular_reds(4, 0))


if __name__ == "__main__":
    unittest.main()
