import unittest
from math import gcd,lcm
from fractions import Fraction
import numpy as np
from congruencias import *

def order(g,N):
    v=1
    for r in range(1,N+1):
        v=v*g%N
        if v==1:return r
    raise AssertionError

class Tests(unittest.TestCase):
    def test_group_identity_and_congruence(self):
        count=0
        primes=(11,13,17,19,23,29,31,37,41,43)
        for p in primes:
            for q in primes:
                if not p<q<2*p:continue
                N=p*q;L,U=domain(N);d=(p+q)//2-L
                self.assertTrue(0<=d<=U-L)
                lam=lcm((p-1)//2,(q-1)//2)
                self.assertGreaterEqual(lam,U-L+1)
                for g in range(1,N,7):
                    if gcd(g,N)!=1:continue
                    G=g*g%N;H=pow(g,N+1-2*L,N)
                    self.assertEqual(H,pow(G,d,N));r=order(G,N)
                    for j in range(r):
                        f=Fraction(j,r);s=f.denominator
                        if s>1:
                            u=f.numerator;v=u*d%s
                            m=s.bit_length()+1;Q=1<<m
                            y=((2*Q*v+s)//(2*s))%Q
                            self.assertEqual(decode_second(u,s,y,m),d%s)
                        count+=1
        print('Exact eigenphase/congruence checks:',count)
    def test_quotient_invariant(self):
        count=0
        for p,q in ((73,137),(101,199),(127,251),(167,239)):
            N=p*q;L,U=domain(N);d=(p+q)//2-L
            lam=lcm((p-1)//2,(q-1)//2)
            for M in range(1,lam+1):
                if lam%M:continue
                c=d%M;k=(d-c)//M
                for g in (2,3,5,7,11):
                    if gcd(g,N)!=1:continue
                    G=pow(g,2*M,N);H=pow(g,N+1-2*(L+c),N)
                    r=order(G,N)
                    self.assertEqual(H,pow(G,k,N))
                    self.assertEqual((lam//M)%r,0)
                    self.assertLessEqual(r,(N-1)//(4*M));count+=1
        print('Recursive quotient identities:',count)
    def test_crt(self):
        count=0
        for M in range(1,15):
            for s in range(1,15):
                for c in range(M):
                    for b in range(s):
                        z=combine(c,M,b,s)
                        ref=[x for x in range(lcm(M,s)) if x%M==c and x%s==b]
                        self.assertEqual(z,(ref[0],lcm(M,s)) if ref else None);count+=1
        print('CRT checks:',count)
    def test_joint_distribution(self):
        N,G,d=35,4,3;H=pow(G,d,N);m1,m2=4,3
        ids=np.arange(N);start=np.zeros(N,complex);start[1]=1
        def branches(u,m,initial):
            states={0:initial}
            for h in range(m):
                c=pow(u,1<<(m-1-h),N);out={}
                for y,v in states.items():
                    z=np.empty_like(v);z[ids*c%N]=v
                    z*=np.exp(-2j*np.pi*y/(1<<(h+1)))
                    out[y]=(v+z)/2;out[y|(1<<h)]=(v-z)/2
                states=out
            return states
        r=order(G,N);Q1,Q2=1<<m1,1<<m2;count=0
        def prob(theta,y,Q):return abs(np.mean(np.exp(2j*np.pi*np.arange(Q)*(theta-y/Q))))**2
        for y,v in branches(G,m1,start).items():
            for z,w in branches(H,m2,v).items():
                expected=sum(prob(j/r,y,Q1)*prob(j*d/r,z,Q2) for j in range(r))/r
                self.assertAlmostEqual(float(np.vdot(w,w).real),expected,places=12);count+=1
        print('Joint distribution probabilities:',count)
    def test_recovery_and_verification(self):
        cases=(10001,20099,31877,167*239)
        quantum=classical=0
        for N in cases:
            for seed in range(10):
                f,t=solve(N,seed=seed)
                self.assertIsNotNone(f,(N,seed,t))
                self.assertEqual(f[0]*f[1],N)
                if t and t[-1]['source']=='joint_phase':quantum+=1
                else:classical+=1
        f,t=solve(31877,seed=11)
        self.assertEqual(f,(127,251))
        self.assertEqual([z['remaining'] for z in t],[2,1])
        self.assertLess(t[1]['phase_bits_G'],t[0]['phase_bits_G'])
        self.assertIsNone(verify_coordinate(10001,104))
        print('Numerical recoveries:',quantum,'joint-phase;',classical,'classical paths')

if __name__=='__main__':unittest.main(verbosity=2)
