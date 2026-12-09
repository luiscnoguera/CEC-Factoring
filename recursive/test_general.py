import unittest
from math import gcd, lcm
from general import split_composite, split_trial, power_base


class GeneralTests(unittest.TestCase):
    def test_powers(self):
        for n in (9, 27, 49, 81, 125, 3**11, 17**5):
            d, trace = split_composite(n)
            self.assertEqual(n%d, 0)
            self.assertEqual(trace, [])
        for n in (15, 35, 45, 105, 101):
            self.assertIsNone(power_base(n))

    def test_split_distribution(self):
        for n, exponent in [(3*101, 100), (45, 12), (105, 12), (11*13*17, lcm(10,12,16))]:
            units = [a for a in range(1,n) if gcd(a,n)==1]
            self.assertGreaterEqual(2*sum(split_trial(n,exponent,a) is not None for a in units), len(units))
            for a in units:
                d = split_trial(n,2,a)
                self.assertTrue(d is None or 1<d<n and n%d==0)

    def test_input_only_simulator(self):
        for n in (3*101, 45, 105, 17*103, 49*29):
            d, trace = split_composite(n, seed=13)
            self.assertTrue(d and 1<d<n and n%d==0)
            self.assertEqual(sorted((v['bound'] for v in trace), reverse=True),
                             [v['bound'] for v in trace])
        self.assertIsNone(split_composite(97, sample=lambda *args: 0)[0])
