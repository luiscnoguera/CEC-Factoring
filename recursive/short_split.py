"""Verified splitting with fresh short Fourier batches and a public error cap."""
from fractions import Fraction
from math import gcd
import argparse
import numpy as np
from .general import power_base, split_trial
from .short_phase import sample_batch


def split(N, delta=Fraction(1,10), seed=2026, batch=sample_batch):
    delta = Fraction(delta)
    if N < 4 or not 0 < delta < 1:
        raise ValueError("invalid input or error tolerance")
    if N % 2 == 0:
        return 2, []
    root = power_base(N)
    if root:
        return root, []
    rng = np.random.default_rng(seed)
    trace = []
    miss = Fraction(1)
    while miss > delta:
        miss *= Fraction(3,4)
        n = N.bit_length()
        while True:
            base = int.from_bytes(rng.bytes((n+7)//8),'little') & ((1<<n)-1)
            if 0 < base < N:
                break
        d = gcd(base,N)
        if d > 1:
            trace.append(dict(base=base, source="gcd"))
            return d, trace
        u = base*base % N
        if u == 1:
            r, ys = 1, []
        else:
            r, ys = batch(N,u,(N-1)//2,rng)
        trace.append(dict(base=base, readouts=ys, estimate=r))
        if r and pow(u,r,N)==1:
            divisor = split_trial(N,2*r,base)
            if divisor:
                return divisor, trace
    return None, trace


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('N',type=int)
    parser.add_argument('--seed',type=int,default=2026)
    args=parser.parse_args()
    print(split(args.N,seed=args.seed))
