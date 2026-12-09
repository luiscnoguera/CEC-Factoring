import unittest
from math import gcd
from random import Random
from arithmetic.circuit import plan,apply,accumulator,compile_masks

class CircuitTests(unittest.TestCase):
    def test_permutation_and_cleanup(self):
        count=0
        for N in (2,3,5,7,9,15,17,21,35):
            n=N.bit_length()
            for c in range(1,N):
                if gcd(c,N)!=1:continue
                w,g=plan(N,c);m=compile_masks(g)
                self.assertTrue(all(1<=len(t)<=3 and max(t)<w for t in g))
                for x in range(1<<n):
                    for ctl in (0,1):
                        word=2*x+ctl;expected=2*(c*x%N if ctl and x<N else x)+ctl
                        self.assertEqual(apply(m,word),expected)
                        self.assertEqual(apply(reversed(m),expected),word);count+=1
        print('Clean forward/inverse basis cases:',count)
    def test_arbitrary_accumulator(self):
        N,c=7,3;n=N.bit_length();_,g=accumulator(N,c);m=compile_masks(g)
        for x in range(1<<n):
            for y in range(1<<n):
                for ctl in (0,1):
                    f=c*x%N if ctl and x<N else x
                    self.assertEqual(apply(m,ctl+2*x+(y<<(n+1))),ctl+2*x+((y^f)<<(n+1)))
    def test_large_sample(self):
        rng=Random(2026);N=10001;c=2;n=N.bit_length();w,g=plan(N,c);m=compile_masks(g)
        for x in [0,1,N-1,N,(1<<n)-1]+[rng.randrange(1<<n) for _ in range(12)]:
            for ctl in (0,1):
                self.assertEqual(apply(m,2*x+ctl),2*(c*x%N if ctl and x<N else x)+ctl)
        print('10001 logical width:',w,'X/CX/CCX:',len(g))

    def test_exact_clifford_t(self):
        import numpy as np
        from arithmetic.circuit import clifford_t
        h=np.array([[1,1],[1,-1]],complex)/np.sqrt(2)
        t=np.diag([1,np.exp(1j*np.pi/4)])
        U=np.eye(8,dtype=complex)
        for name,*q in clifford_t([(0,1,2)]):
            V=np.zeros((8,8),complex)
            for x in range(8):
                if name=='cx':V[x^((1<<q[1]) if x&(1<<q[0]) else 0),x]=1
                else:
                    m={'h':h,'t':t,'tdg':t.conj().T}[name];bit=(x>>q[0])&1
                    for y in (0,1):V[(x&~(1<<q[0]))|(y<<q[0]),x]=m[y,bit]
            U=V@U
        expected=np.zeros((8,8),complex)
        for x in range(8):expected[x^(4 if x&3==3 else 0),x]=1
        np.testing.assert_allclose(U,expected,atol=1e-12)

if __name__=='__main__':unittest.main(verbosity=2)
