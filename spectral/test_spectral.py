import unittest
from math import gcd
import numpy as np
from spectral import *


def order(N,a):
    x=1
    for r in range(1,N):
        x=x*a%N
        if x==1:return r
    raise AssertionError('not a unit')


class Tests(unittest.TestCase):
    def test_order_and_bound(self):
        count=0
        primes=(3,5,7,11,13,17,19,23)
        for p in primes:
            for q in primes:
                if q<=p:continue
                N=p*q
                for a in range(1,N):
                    if gcd(a,N)!=1:continue
                    r=order(N,a)
                    for K in (2,6,60):
                        s=order(N,pow(a,K,N))
                        self.assertEqual(s,r//gcd(r,K))
                        self.assertLessEqual(s,parameters(N,K,True)[0]);count+=1
        print('Order and uniform semiprime-bound checks:',count)

    def test_iterative_distribution(self):
        for N,u,m in ((15,2,5),(21,2,6),(35,4,6)):
            phase=IterativePhase(N,u,m); states={0:phase.initial()}
            for j in range(m):
                states={y|(b<<j):v for y,s in states.items() for b,v in enumerate(phase.branches(s,y,j))}
            got=np.array([np.sum(abs(states[y])**2) for y in range(1<<m)])
            # Independent QFT of exponent/work state, not used by sampler.
            M=1<<m; joint=np.zeros((M,N));x=1
            for j in range(M):joint[j,x]=1;x=x*u%N
            expected=np.sum(abs(np.fft.fft(joint,axis=0))**2,axis=1)/M**2
            np.testing.assert_allclose(got,expected,atol=1e-12)
        print('Full distribution comparisons:',3)

    def test_recovery(self):
        for N in (10001,10403,9797,9991):
            for seed in range(3):
                f,j,R=factor(N,semiprime=True,seed=seed)
                self.assertIsNotNone(f);self.assertEqual(f[0]*f[1],N)
                self.assertTrue(1<f[0]<N);self.assertLessEqual(j,64)
        print('Independent ideal simulation recoveries:',12)

    def test_multiple_and_bad_base(self):
        self.assertEqual(split(10001,2,612*15),(73,137))
        self.assertIsNone(split(10001,2,611))
        self.assertIsNone(split(10001,10000,2))
        self.assertEqual(factor(10001,a=73)[0],(73,137))
        # No universal strict decrease: 4 mod 77 has order 15, coprime to K=2.
        self.assertEqual(order(77,4),15);self.assertEqual(order(77,16),15)

if __name__=='__main__':unittest.main(verbosity=2)
