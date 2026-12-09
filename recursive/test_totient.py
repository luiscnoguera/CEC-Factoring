import unittest
from math import gcd, isqrt, lcm
from recursive.totient import factor, quotient_interval, verify


class TotientTests(unittest.TestCase):
    def test_all_divisors(self):
        primes = [i for i in range(3,110,2) if all(i%j for j in range(2,isqrt(i)+1))]
        for i,p in enumerate(primes):
            for q in primes[i+1:]:
                E = lcm(p-1,q-1)//2
                phi = (p-1)*(q-1)
                for M in range(1,E+1):
                    if E%M:
                        continue
                    D,lo,hi = quotient_interval(p*q,M)
                    self.assertEqual(phi%D,0)
                    self.assertTrue(lo<=phi//D<=hi)
                    self.assertLessEqual(E//M,hi)
                    if M==E:
                        self.assertEqual((D,lo,hi),(phi,1,1))

    def test_unbalanced_and_corrupt(self):
        for seed in range(6):
            self.assertEqual(factor(11*97,seed)[0],(11,97))
            got,_ = factor(11*97,seed,sampler=lambda N,u,m,rng: int(rng.integers(1<<m)))
            self.assertIn(got,(None,(11,97)))
        self.assertIsNone(verify(97,96))
