from math import isqrt
import unittest

from interval_linear import decide, slope, window


class IntervalTests(unittest.TestCase):
    def test_all_intervals(self):
        for N in range(4, 420):
            for lo in range(2, isqrt(N)+2):
                for hi in range(lo, isqrt(N)+2):
                    d, count, _ = decide(N, lo, hi)
                    expected = [x for x in range(lo, hi) if N%x == 0]
                    self.assertTrue(d in expected if expected else d == 0)
                    self.assertLessEqual(count, hi-lo)

    def test_approximation_and_bound(self):
        for N in (10007, 12601, 15625, 8189, 35):
            for lo in range(2, isqrt(N)):
                for w in range(1, isqrt(N)-lo+1):
                    s, r = slope(N, lo*lo, w)
                    self.assertLessEqual(abs(r*N-s*lo*lo)*w, lo*lo)
                    region = window(N, lo, lo+w, s, r)
                    self.assertLessEqual(region.cost, 3 + (2*N*w**3)//lo**3)

    def test_exponential_width(self):
        N = ((1 << 127)-1)*((1 << 131)-1)
        d = (1 << 127)-1
        lo = d-(1 << 37)
        hi = d+(1 << 37)
        found, count, _ = decide(N, lo, hi, budget=5)
        self.assertEqual(found, d)
        self.assertLessEqual(count, 5)
        self.assertEqual(decide(N, lo, hi, budget=0)[0], None)

    def test_empty_and_invalid(self):
        self.assertEqual(decide(9, 3, 3, 0)[0], 0)
        with self.assertRaises(ValueError):
            decide(9, 1, 3)
