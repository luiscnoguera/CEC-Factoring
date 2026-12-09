import random, unittest
from itertools import product
from math import isqrt
from fractions import Fraction
from cec_factor.factor import Search, features, segments
from cec_factor.quantum import circuit,oracle,apply_basis,exact_probability,ideal_segment,PRED,QUBITS
from cec_factor.ibm import majority

class TestFactor(unittest.TestCase):
    def test_exhaustive_blocks(self):
        blocks=bits=basis=collisions=0;maxg=0;maxs=0
        for N in range(4,301):
            for lo in range(2,isqrt(N)+1):
                for hi in range(lo+1,min(lo+4,isqrt(N)+1)+1):
                    vals=[d*(N//d) for d in range(lo,hi)]
                    collisions+=int(len(vals)!=len(set(vals)))
                    ss=segments(N,lo,hi);hits=[];maxs=max(maxs,len(ss))
                    for s in ss:
                        marks=[int(all(f.bits[j]==f.target for f in s)) for j in range(4)]
                        self.assertLessEqual(sum(marks),1)
                        U=oracle(s);gs=circuit(s);maxg=max(maxg,len(gs));self.assertLessEqual(len(gs),125)
                        self.assertTrue(all(max(r)<QUBITS for _,*r in gs))
                        for j,t in product(range(4),(0,1)):
                            self.assertEqual(apply_basis(U,j|(t<<PRED)),j|((t^marks[j])<<PRED));basis+=1
                        p=exact_probability(gs);self.assertEqual(p,sum(marks));hits.append(int(p));bits+=1
                    self.assertEqual(all(hits),any(N%d==0 for d in range(lo,hi)))
                    blocks+=1
        print(f'Exhaustive: {blocks} blocks; {collisions} with duplicate products; {bits} exact segments; {basis} reversible inputs; max {maxg} gates, {maxs} segments/block.')

    def test_search(self):
        for N in range(4,301):
            ref=next((d for d in range(2,isqrt(N)+1) if N%d==0),None)
            s=Search(N);r=s.locate(known_composite=ref is not None)
            self.assertEqual(r['decision'],int(ref is not None))
            self.assertEqual(r['factor'],[ref,N//ref] if ref else None)
            self.assertLessEqual(s.queries,(isqrt(N)-2).bit_length()+(ref is None))
        print('297 complete small-integer searches compared with trial division.')

    def test_large_controls(self):
        # Construct known composites, evaluate only narrow intervals near a supplied divisor.
        # This is NOT factoring an unknown large input over its full domain.
        rng=random.Random(2026)
        for n in (32,64,128,256,512,1024):
            p=(1<<(n//2-1))|rng.getrandbits(n//2-1)|1
            q=p+2*rng.randrange(1,100000);N=p*q
            s=Search(N);r=s.locate(max(2,p-5),min(isqrt(N)+1,p+6))
            self.assertEqual(r['decision'],1);self.assertEqual(r['factor'][0]*r['factor'][1],N)
            print(f'{N.bit_length()}-bit known composite, narrow interval: {s.queries} queries, {s.executions} segments, verified.')

    def test_limits_and_readout(self):
        self.assertIsNone(Search(5959,max_segments=0).locate(known_composite=True)['decision'])
        self.assertIsNone(Search(5959,evaluator=lambda s:None).locate(known_composite=True)['decision'])
        self.assertIsNone(Search(97).locate(known_composite=True)['decision'])
        self.assertEqual(majority({'0':3,'1':97},Fraction(97,100)),1)
        self.assertIsNone(majority({'0':50,'1':50}))
        self.assertIsNone(majority({'0':4,'1':96},Fraction(97,100)))

if __name__=='__main__':unittest.main(verbosity=2)
