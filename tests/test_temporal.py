import unittest
from math import isqrt
from random import Random
from cec_factor.temporal import Temporal, wheel, W, MODS, rank_bounds, fermat_segments
from cec_factor.quantum import circuit, exact_probability, oracle, apply_basis, PRED
from cec_factor.factor import Search

class TemporalTests(unittest.TestCase):
    def test_even_restricted_calls_share_budget(self):
        search = Temporal(30, max_segments=1)
        search.locate(lo=3, hi=5)
        search.locate(lo=3, hi=5)
        self.assertEqual(search.executions, 1)

    def test_wheel_and_intervals(self):
        checks=0
        for N in range(5,160,2):
            w=wheel(N%W)
            squares=[{x*x%m for x in range(m)} for m in MODS]
            for a in range(100):
                self.assertEqual(w.rank(a+1)-w.rank(a),int(all((a*a-N)%m in sq for m,sq in zip(MODS,squares))))
                if w.rank(a+1)>w.rank(a):self.assertEqual(w.value(w.rank(a)),a)
            for lo in range(2,isqrt(N)+2):
                for hi in range(lo,isqrt(N)+2):
                    l,r=rank_bounds(N,lo,hi)
                    got=[]
                    for i in range(l,r):
                        a=w.value(i);b=isqrt(a*a-N)
                        if a*a-b*b==N:got.append(a-b)
                    self.assertEqual(sorted(got),[d for d in range(lo,hi) if N%d==0])
                    checks+=1
        print(f'{checks} exact divisor-interval mapping checks; 7800 local wheel checks.')

    def test_circuits(self):
        checks=bits=basis=0; maxg=0
        for N in range(9,250,2):
            l,r=rank_bounds(N,2,isqrt(N)+1);w=wheel(N%W)
            for i in range(l,r,4):
                aa=[w.value(t) for t in range(i,min(i+4,r))];hits=[]
                for seg in fermat_segments(N,aa):
                    mark=[int(all(f.bits[j]==f.target for f in seg)) for j in range(4)]
                    self.assertLessEqual(sum(mark),1);gs=circuit(seg);maxg=max(maxg,len(gs));self.assertLessEqual(len(gs),125)
                    U=oracle(seg)
                    for j in range(4):
                        for t in range(2):
                            self.assertEqual(apply_basis(U,j|(t<<PRED)),j|((t^mark[j])<<PRED));basis+=1
                    p=exact_probability(gs);self.assertEqual(p,sum(mark));hits.append(int(p));bits+=1
                self.assertEqual(all(hits),any(isqrt(a*a-N)**2==a*a-N for a in aa));checks+=1
        print(f'{checks} Fermat blocks; {bits} exact segments; {basis} clean oracle inputs; max {maxg} gates.')

    def test_locate(self):
        for N in range(4,301):
            ref=[d for d in range(2,isqrt(N)+1) if N%d==0]
            t=Temporal(N);r=t.locate(bool(ref))
            self.assertEqual(r['decision'],int(bool(ref)))
            if ref:self.assertIn(r['factor'][0],ref);self.assertEqual(r['factor'][0]*r['factor'][1],N)
        self.assertIsNone(Temporal(5959,max_segments=0).locate(True)['decision'])
        self.assertIsNone(Temporal(5959,evaluator=lambda s:None).locate(True)['decision'])
        print('297 complete searches; budget and unknown propagation passed.')

    def test_close_family(self):
        for n in (64,128,256,512,1024,2048):
            p=(1<<(n//2))-159;q=p+2;N=p*q
            t=Temporal(N);r=t.locate(True)
            self.assertEqual(r['factor'],[p,q]);self.assertLessEqual(t.queries,3);self.assertLessEqual(t.blocks,3)
            print(f'{N.bit_length()}-bit close-factor synthetic full-domain input: {t.queries} queries, {t.blocks} blocks, {t.executions} segments.')

if __name__=='__main__':unittest.main(verbosity=2)
