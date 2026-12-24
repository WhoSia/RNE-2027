"""Checks for Smith et al. (2023) Theorem 1 and two consequences (s2 = 1, r = s1/s2)."""
import random
import unittest


def equilibrium(r, th, T, D):
    """Solve Wardrop (k1 b1 - k2 b2 = D) with P0 (r b1 = b2) directly."""
    g1 = (1 - T) / (1 - r)
    g2 = 1 - g1
    k1, k2 = 1 - th * g1, 1 - th * g2
    det = k1 - k2 * r
    b1 = D / det
    return b1, r * b1, g1, g2


def t_star(r, th, delta=0.0):
    return (1 + delta + r * r - (1 - r) ** 2 / th) / (1 + delta + r)


class P0Nonexistence(unittest.TestCase):
    def draws(self):
        rng = random.Random(0)
        for _ in range(100_000):
            r = rng.uniform(0.05, 0.99)
            th = rng.uniform(0.01, 1.0)
            T = rng.uniform(r, 1.0)
            c1 = rng.uniform(0.2, 50.0)
            yield r, th, T, c1

    def test_theorem_1_threshold(self):
        for r, th, T, _ in self.draws():
            if abs(T - t_star(r, th)) < 1e-9:
                continue
            b1, b2, _, _ = equilibrium(r, th, T, 1.0)
            self.assertEqual(b1 > 0 and b2 > 0, T > t_star(r, th), (r, th, T))

    def test_finite_storage_threshold(self):
        # Q_i = s_i g_i b_i <= MaxQ_i = s_i c_i / th, with c2 = c1 + 1
        for r, th, T, c1 in self.draws():
            if abs(T - t_star(r, th, 1.0 / c1)) < 1e-9:
                continue
            b1, b2, g1, g2 = equilibrium(r, th, T, 1.0)
            fits = b1 > 0 and g1 * b1 <= c1 / th and g2 * b2 <= (c1 + 1.0) / th
            self.assertEqual(fits, T > t_star(r, th, 1.0 / c1), (r, th, T, c1))

    def test_width_formula(self):
        for th in (0.1, 0.27, 0.5, 1.0):
            for i in range(1, 100):
                u = th * i / 100
                r = 1 - u
                self.assertAlmostEqual(t_star(r, th) - r, u * (th - u) / (th * (2 - u)))


if __name__ == "__main__":
    unittest.main()
