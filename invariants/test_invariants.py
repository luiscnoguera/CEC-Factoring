import unittest
from math import gcd, isqrt, lcm
from random import Random
from invariants import *

class Invariants(unittest.TestCase):
    def test_interval_product(self):
        rng=Random(2026); count=0
        for N in range(4,104):
            for _ in range(12):
                L=rng.randrange(1,100);U=L+rng.randrange(-1,130)
                p=1
                for j in range(L,U+1):p=p*j%N
                self.assertEqual(interval_product(N,L,U),p);count+=1
                self.assertEqual(interval_bit(N,L,U),int(any(gcd(N,j)>1 for j in range(L,U+1))))
        print('Exact interval products and predicates:',count)
    def test_factor(self):
        for N in range(4,504):
            ref=next((d for d in range(2,isqrt(N)+1) if N%d==0),None)
            p,t=least_factor(N)
            self.assertEqual(p,ref)
            self.assertLessEqual(len(t),(isqrt(N)-2).bit_length())
        self.assertEqual(least_factor(10001,True)[0],73)
        print('Complete small domains:',500)
    def test_group(self):
        def order(a,p):
            x=a%p;r=1
            while x!=1:x=x*a%p;r+=1
            return r
        count=0
        for p in (3,5,7,11,13,17):
            for q in (3,5,7,11,13,17):
                if p>=q:continue
                N=p*q
                for a in range(1,N):
                    if gcd(a,N)!=1:continue
                    r,s=order(a,p),order(a,q); E=1;old=1
                    for B in range(1,13):
                        E=lcm(E,B);g=group_gcd(N,a,B)
                        self.assertEqual(g,(p if E%r==0 else 1)*(q if E%s==0 else 1))
                        self.assertEqual(g%old,0);old=g;count+=1
        print('Group-order identities:',count)
        self.assertEqual(first_group_event(10001,2,16)[0],(9,73))
        self.assertEqual(first_group_event(10001,10000,16)[0],(2,10001))
    def test_quantum_trace_identity(self):
        count=0
        for N in range(3,80):
            D=1<<N.bit_length()
            for u in range(1,N):
                if gcd(u,N)!=1:continue
                fixed=sum((u*x%N if x<N else x)==x for x in range(D))
                self.assertEqual(trace_probability(N,u),Fraction(D+fixed,2*D))
                count+=1
        print('Analytical permutation trace checks:',count)
    def test_monic_remainder(self):
        rng=Random(15)
        for N in (4,8,15,49,97,10001):
            for _ in range(25):
                a=[rng.randrange(N) for _ in range(40)]
                g=[rng.randrange(N) for _ in range(12)]+[1]
                r=a[:]
                for i in range(len(r)-len(g),-1,-1):
                    c=r[i+len(g)-1]
                    for j,v in enumerate(g):r[i+j]=(r[i+j]-c*v)%N
                self.assertEqual(rem(a,g,N),trim(r[:len(g)-1]))
        print('Monic division over composite rings:',150)

if __name__=='__main__':unittest.main(verbosity=2)
