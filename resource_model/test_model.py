import unittest
from fractions import Fraction
from math import isqrt, prod
from resource_model.model import (allowed,prime_count,wheel,interval_count,
    bisection_bound,divisor_domain,majority_failure,sufficient_shots,schedule)


class ResourceTests(unittest.TestCase):
    def test_prime_formula(self):
        count = 0
        for ell in range(3,98,2):
            if any(ell%d==0 for d in range(3,isqrt(ell)+1,2)):
                continue
            for N in range(1,ell):
                self.assertEqual(len(allowed(N,ell)),prime_count(N,ell))
                count += 1
        print('Prime formula cases:',count)

    def test_digital_roots_and_crt(self):
        expected = [(0,1,2,3,4,5,6,7,8),(1,8),(0,3,6),(1,2,4,5,7,8),
                    (2,7),(0,3,6),(1,2,4,5,7,8),(4,5),(0,3,6)]
        for N,e in enumerate(expected):self.assertEqual(allowed(N,9),e)
        count=0
        for N in range(1,40):
            mods=(8,9,5,7); W,R=wheel(N,mods)
            self.assertEqual(W,prod(mods))
            self.assertEqual(len(R),prod(len(allowed(N,m)) for m in mods))
            for lo,hi in ((0,W),(1,20),(W-3,W+17),(2*W+1,5*W+11),(7,7)):
                self.assertEqual(interval_count(lo,hi,W,R),sum(a%W in R for a in range(lo,hi)))
                count+=1
        print('CRT interval comparisons:',count)

    def test_bisection_bound(self):
        for n in range(3,17):
            for N in (max(4,2**(n-1)),2**n-1):
                self.assertLessEqual(bisection_bound(divisor_domain(N)),(n+1)//2)
        for C in range(1,501):
            for target in range(C):
                lo,hi,k=0,C,0
                while hi-lo>1:
                    mid=(lo+hi)//2
                    if target<mid:hi=mid
                    else:lo=mid
                    k+=1
                self.assertEqual(lo,target)
                self.assertLessEqual(k,bisection_bound(C))
        print('Bisection target cases:',sum(range(1,501)))

    def test_noise(self):
        count=0
        for m in (1,17,3072):
            for p in (Fraction(0),Fraction(3,100),Fraction(1,5),Fraction(1,3)):
                for d in (Fraction(1,100),Fraction(1,10**9)):
                    r=sufficient_shots(m,p,d)
                    self.assertEqual(r%2,1)
                    self.assertLessEqual(m*majority_failure(r,p),d)
                    count+=1
        self.assertEqual(majority_failure(2,Fraction(1,10)),Fraction(19,100))
        print('Exact error budget comparisons:',count)

    def test_schedule(self):
        a=schedule(144,9,[3]*1024,100,Fraction(1,1000))
        self.assertEqual(a['quantum_seconds'],Fraction(512,5))
        self.assertEqual(a['shots_total'],307200)
        self.assertEqual(schedule(18,9,[3,3],1,1)['batches'],4)
        self.assertEqual(schedule(18,9,[6],1,1)['batches'],3)
        self.assertEqual(schedule(9,9,[],1,1,2)['total_seconds'],2)
        with self.assertRaises(ValueError):schedule(8,9,[1],1,1)
        print('Schedule checks: 6')


if __name__=='__main__':unittest.main(verbosity=2)
