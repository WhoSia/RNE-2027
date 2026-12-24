import unittest

import ablation as a


class Ablation(unittest.TestCase):
    def test_reproduces_the_first_experiment(self):
        for rule in ("linear", "normalized", "gregoire"):
            for seed in (0, 7):
                old = a.base.simulate(rule, "one_block", 500, 15, seed)
                self.assertEqual(a.simulate(rule, 15, "one_block", 5, 500, 4, seed),
                                 (old["wait_s"], old["blocked_green_s"]))
                two = a.base.simulate(rule, "two_block", 700, 10, seed)
                self.assertEqual(a.simulate(rule, 10, "two_block", 5, 700, 4, seed),
                                 (two["wait_s"], two["blocked_green_s"]))

    def test_fixed_30_30_matches_first_experiment(self):
        old = a.base.simulate("fixed", "one_block", 700, 15, 3)
        self.assertEqual(a.simulate("fixed", (30, 30), "one_block", 5, 700, 4, 3)[0], old["wait_s"])

    def test_skip_leaves_a_full_link(self):
        links = [a.base.ReceivingCells(a.base.LinkConfig(cells=5, downstream_green_s=0)),
                 a.base.ReceivingCells(a.base.LinkConfig(cells=20))]
        for t in range(12):
            links[0].tick(t)
            links[0].accept((t, 0, t))
        self.assertEqual(a.choose("linear", [20, 2], links, [5, 20], 0), 0)
        self.assertEqual(a.choose("linear_skip", [20, 2], links, [5, 20], 0), 1)


if __name__ == "__main__":
    unittest.main()
