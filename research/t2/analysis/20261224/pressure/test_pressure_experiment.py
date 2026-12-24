import unittest

import pressure_experiment as p


class PressureExperiment(unittest.TestCase):
    def test_full_link_has_unit_pressure(self):
        for c in (5, 20):
            self.assertAlmostEqual(p.pressure("gregoire", c, c), 1.0)
            self.assertEqual(p.pressure("gregoire", 0, c), 0.0)

    def test_deterministic_and_paired_demand(self):
        a = p.simulate("gregoire", "one_block", 500, 15, 3)
        self.assertEqual(a, p.simulate("gregoire", "one_block", 500, 15, 3))
        self.assertEqual(a["arrived"], p.simulate("linear", "one_block", 500, 15, 3)["arrived"])

    def test_negative_control_same_decisions(self):
        for seed in range(5):
            x, y = [], []
            p.simulate("linear", "open", 700, 15, seed, x)
            p.simulate("normalized", "open", 700, 15, seed, y)
            self.assertEqual(x, y)

    def test_full_downstream_loses_to_open_approach(self):
        links = [p.ReceivingCells(p.LinkConfig(cells=5, downstream_green_s=0)),
                 p.ReceivingCells(p.LinkConfig(cells=20))]
        for t in range(12):
            links[0].tick(t)
            links[0].accept((t, 0, t))
        self.assertEqual(len(links[0]), 5)
        self.assertEqual(p.choose("linear", [20, 2], links, [5, 20], 0), 0)
        for policy in ("normalized", "gregoire"):
            self.assertEqual(p.choose(policy, [20, 2], links, [5, 20], 0), 1)


if __name__ == "__main__":
    unittest.main()
