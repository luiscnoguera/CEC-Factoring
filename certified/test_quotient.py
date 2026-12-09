import unittest
from itertools import product
from math import lcm,gcd,prod
from random import Random
from sympy import Matrix,eye,zeros
from sympy.matrices.normalforms import hermite_normal_form as hnf
from certified.quotient import preimage,scalar_preimage,contains,invariant_factors,CertifiedState
from certified.hybrid import fib_product
from certified.policy import select,guarded_prefix
from certified.fourier import distribution,candidates
from certified.lattice import proposals
import numpy as np

class QuotientTests(unittest.TestCase):
    def test_random_preimages(self):
        rng=Random(2026);count=0
        for _ in range(60):
            d,e=rng.randint(1,3),rng.randint(1,3);r=rng.randint(0,d+1)
            H=hnf(Matrix(d,r,[rng.randint(-4,4) for _ in range(d*r)]))
            A=Matrix(d,e,[rng.randint(-3,3) for _ in range(d*e)])
            K=preimage(H,A)
            for tup in product(range(-2,3),repeat=e):
                z=Matrix(tup);self.assertEqual(contains(K,z),contains(H,A*z));count+=1
            m,s=rng.randint(1,10),rng.randint(1,10)
            self.assertEqual(scalar_preimage(H,m),preimage(H,m*eye(d)))
            self.assertEqual(scalar_preimage(scalar_preimage(H,m),s),scalar_preimage(H,m*s))
            self.assertEqual(invariant_factors(scalar_preimage(H,m)),tuple(t//gcd(t,m) for t in invariant_factors(H)))
        print('Exact preimage membership comparisons:',count)
    def test_composition_and_rank_deficiency(self):
        H=Matrix([[4,0],[0,6],[0,0]]);A=Matrix([[1,2],[2,0],[0,0]]);B=Matrix([[2],[3]])
        self.assertEqual(preimage(preimage(H,A),B),preimage(H,A*B))
        self.assertEqual(scalar_preimage(H,2),Matrix([[2,0],[0,3],[0,0]]))
        self.assertEqual(preimage(zeros(2,0),Matrix([[1,1],[2,2]])),Matrix([[-1],[1]]))
    def test_lifting_and_rejection(self):
        st=CertifiedState(35,[2,3]);self.assertTrue(st.add([1,1]));self.assertIn(st.factor,(5,7))
        old=st.H.copy();self.assertFalse(st.add([1,0]));self.assertEqual(st.H,old)
        st.extend([11]);self.assertTrue(contains(st.H,Matrix([1,1,0])))
        A=Matrix([[2,0],[2,0],[0,1]])
        self.assertTrue(st.add([1,0],A));self.assertTrue(contains(st.view(A),Matrix([1,0])))
    def test_deficient_axis_compaction(self):
        st=CertifiedState(1067,[2,3,5]);self.assertTrue(st.add([840,0,0]));out=st.compact()
        self.assertEqual(out['rank'],1);self.assertGreater(out['M_after'],1)
        self.assertEqual(240%st.M,0);self.assertLess(out['B_after'],out['B_before'])
        self.assertEqual(st.compact()['s'],1)
    def test_compressed_view(self):
        N=1067;st=CertifiedState(N,[2,3,5]);st.add([210,210,0]);st.compact()
        self.assertEqual(st.tighten(),[(210,30)])
        A,periods,U=st.compressed_view();self.assertEqual(A.cols,2)
        g=[x*x%N for x in st.roots_for_view(A)]
        for i,b in enumerate(st.roots):
            v=1
            for a,e in zip(g,U[:,i]):v=v*pow(a,int(e),N)%N
            self.assertEqual(v,pow(b,2*st.M,N))
        self.assertEqual(len(periods),2)
    def test_mixed_rank_one(self):
        st=CertifiedState(1067,[2,3]);self.assertTrue(st.add([210,210]))
        self.assertFalse(contains(st.H,Matrix([210,0])))
        self.assertFalse(contains(st.H,Matrix([0,210])))
        out=st.compact();self.assertEqual(out['rank'],1)
        self.assertEqual(st.M,30);self.assertEqual(out['B_after'],17)
        self.assertEqual(st.compact()['s'],1)
    def test_partial_gcd(self):
        st=CertifiedState(21,[2]);self.assertFalse(st.add([1]));self.assertEqual(st.factor,3);self.assertEqual(st.H.cols,0)
    def test_certified_invariant(self):
        count=0
        for p,q in ((5,7),(5,13),(11,97),(13,17),(17,23),(23,47)):
            E=lcm((p-1)//2,(q-1)//2);N=p*q
            roots=[b for b in (2,3,5,7,11) if gcd(b,N)==1];st=CertifiedState(N,roots)
            for i in range(len(roots)):
                z=[0]*len(roots);z[i]=7*E;st.add(z)
                out=st.compact();self.assertEqual(E%st.M,0);self.assertEqual(out['M_after']%out['M_before'],0)
                if st.factor:self.assertTrue(1<st.factor<N and N%st.factor==0)
                count+=1
        print('Verified incremental scalar certificate checks:',count)
    def test_fibonacci(self):
        rng=Random(2026)
        for _ in range(1000):
            es=[rng.randrange(1024) for _ in range(3)]
            a,clean,_=fib_product(1067,[2,3,5],es)
            self.assertEqual(a,prod(pow(b,e,1067) for b,e in zip([2,3,5],es))%1067)
            self.assertEqual(clean,(1,1))
    def test_guard(self):
        baseline=dict(gates=20,width=10,all_to_all_depth=12)
        self.assertEqual(select(baseline,{'fast':dict(gates=10,width=11,all_to_all_depth=8)}),'baseline')
        self.assertEqual(select(baseline,{'fast':dict(gates=19,width=10,all_to_all_depth=11)}),'fast')
        seen=[]
        def fallback(N):seen.append(N);return 5
        self.assertEqual(guarded_prefix(35,lambda N:3,fallback),5)
        self.assertEqual(guarded_prefix(35,lambda N:7,fallback),7)
        self.assertEqual(seen,[35])
    def test_fourier(self):
        Q=8;p=distribution(35,[4,9],Q);self.assertAlmostEqual(p.sum(),1)
        y=(1,2);f={}
        for x in np.ndindex(Q,Q):
            v=pow(4,x[0],35)*pow(9,x[1],35)%35
            f[v]=f.get(v,0)+np.exp(-2j*np.pi*(x[0]*y[0]+x[1]*y[1])/Q)
        self.assertAlmostEqual(p[y],sum(abs(a)**2 for a in f.values())/Q**4)
    def test_lll_proposals(self):
        for N in (35,77,143,1067):
            p=distribution(N,[4,9],64);rng=np.random.default_rng(2026)
            ys=[np.unravel_index(i,p.shape) for i in rng.choice(p.size,8,p=p.ravel()/p.sum())]
            zz=proposals(ys,64,2,cap=16)
            self.assertLessEqual(len(zz),16)
            st=CertifiedState(N,[2,3])
            for z in zz:
                st.add(z)
                if st.factor:break
            st.compact()
            self.assertTrue(st.factor is not None and 1<st.factor<N and N%st.factor==0)

    def test_certified_initialization(self):
        from unittest.mock import patch
        from certified.controller import split_from_relations
        from fractions import Fraction
        with patch('certified.controller._split_from_module',return_value=(5,[])) as fallback:
            factor,trace,info=split_from_relations(35,[11],[[3]],seed=2)
            self.assertEqual(info['certified_M'],3)
            self.assertEqual(info['initial_bound'],5)
            fallback.assert_called_once_with(35,2,Fraction(1,10),None,3)
            self.assertEqual(factor,5)
        factor,trace,info=split_from_relations(35,[11],[[3]],seed=2)
        self.assertEqual(info['certified_M'],3)
        self.assertTrue(factor is None or 1<factor<35 and 35%factor==0)
        # False relation cannot introduce a false exponent certificate.
        with patch('certified.controller._split_from_module',return_value=(None,[])) as fallback:
            factor,trace,info=split_from_relations(35,[11],[[1]])
            self.assertEqual(info['certified_M'],1)
