import unittest
from random import Random
from arithmetic.ntt import integer_plan,modular_plan,apply,stats
from arithmetic.circuit import plan

class NTTTests(unittest.TestCase):
    def test_ntt_integer(self):
        rng=Random(2026);count=0
        for n in (1,2,3,5,8,16):
            w,g=integer_plan(n);mask=(1<<n)-1
            pairs=[(x,y) for x in range(1<<n) for y in range(1<<n)] if n<=3 else [(0,mask),(mask,mask)]+[(rng.randrange(1<<n),rng.randrange(1<<n)) for _ in range(8)]
            for x,y in pairs:
                word=x+(y<<n);s=apply(w,g,word);exp=word+((x*y)<<(2*n))
                self.assertEqual(sum(int(v)<<i for i,v in enumerate(s[:4*n])),exp)
                self.assertFalse(any(s[4*n:]));count+=1
        print('integer clean circuit cases',count)
    def test_modular(self):
        N,c=5,2;n=N.bit_length();w,g=modular_plan(N,c)
        for x in range(1<<n):
            for ctl in (0,1):
                word=2*x+ctl;expected=2*(x*c%N if ctl and x<N else x)+ctl;s=apply(w,g,word)
                self.assertEqual(sum(int(v)<<i for i,v in enumerate(s[:n+1])),expected);self.assertFalse(any(s[n+1:]))
                s=apply(w,reversed(g),expected)
                self.assertEqual(sum(int(v)<<i for i,v in enumerate(s[:n+1])),word);self.assertFalse(any(s[n+1:]))
        print('modular clean forward and inverse cases',2*(1<<n))
        print('NTT modular metrics',stats((w,g)));print('Karatsuba modular metrics',stats(plan(N,c)))
