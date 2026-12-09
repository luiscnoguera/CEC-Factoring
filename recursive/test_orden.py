import unittest
from fractions import Fraction
from math import gcd, isqrt, lcm
from unittest.mock import patch

from orden import budgets, domain, plan, solve_order


class OrderTests(unittest.TestCase):
    def test_every_divisor_of_square_exponent(self):
        primes = [p for p in range(3, 130, 2) if all(p % i for i in range(2, isqrt(p) + 1))]
        for p in primes:
            for q in primes:
                if not p < q < 2*p:
                    continue
                N = p*q
                a = (p+q)//2
                L, U = domain(N)
                exponent = lcm(p-1, q-1)//2
                for M in range(1, exponent + 1):
                    if exponent % M:
                        continue
                    c, count, bound = plan(N, L, U-L+1, M)
                    stride = M*gcd(2*M, N-1)
                    ref = [x for x in range(L, U+1) if (N+1-2*x) % (2*stride) == 0]
                    self.assertIn(a, ref)
                    self.assertEqual((ref[0], len(ref)), (L+c, count))
                    self.assertGreaterEqual(bound, exponent//M)
                    if M == exponent:
                        self.assertEqual(count, 1)

    def test_exact_budget(self):
        for delta in (Fraction(1, 2), Fraction(1, 10), Fraction(1, 10**8)):
            k, t = budgets(delta)
            self.assertLessEqual(4*Fraction(3, 4)**(k-2) + Fraction(k, 2*((1 << (t-1))-1)), delta)

    def test_zero_signal_abstains_and_uniform_is_verified(self):
        N = 31877
        class UnitGenerator:
            def integers(self, low, high):
                return 2
        with patch('orden.np.random.default_rng', return_value=UnitGenerator()):
            f, trace = solve_order(N, sample=lambda *args: 0)
        self.assertIsNone(f)
        self.assertEqual(len(trace), budgets(Fraction(1, 10))[0])
        for seed in range(12):
            def uniform(N, element, bits, rng):
                return int(rng.integers(1 << bits))
            f, _ = solve_order(N, seed, sample=uniform)
            self.assertTrue(f is None or (1 < f[0] <= f[1] < N and f[0]*f[1] == N))

    def test_ideal_and_classical_singleton(self):
        f, trace = solve_order(31877, seed=11)
        self.assertEqual(f, (127, 251))
        self.assertTrue(trace and all(row['source'] == 'order_phase' for row in trace))
        f, trace = solve_order(31877, seed=34)
        self.assertEqual(f, (127, 251))
        self.assertEqual([row['candidates_before'] for row in trace], [6, 2])
        self.assertLess(trace[1]['bits'], trace[0]['bits'])
        self.assertEqual(solve_order(15), ((3, 5), []))
        self.assertIsNone(solve_order(97)[0])


if __name__ == '__main__':
    unittest.main()
