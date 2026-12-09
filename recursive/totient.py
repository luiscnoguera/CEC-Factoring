"""Verified totient reconstruction for any two distinct odd primes."""
import argparse
from fractions import Fraction
from math import gcd, isqrt
import numpy as np

from .congruencias import decode_first, phase
from .orden import optimized_budgets, uniform_base


def quotient_interval(N, M):
    scale = 2*M*gcd(2*M, N-1)
    # Extremes of p + N/p on [3, sqrt(N)]. phi is even.
    low = (2*N+2)//3-2
    high = N+1-2*(isqrt(N-1)+1)
    return scale, max(1, -(-low//scale)), high//scale


def verify(N, phi):
    total = N+1-phi
    disc = total*total-4*N
    if total <= 0 or disc < 0:
        return None
    gap = isqrt(disc)
    p = (total-gap)//2
    q = total-p
    if gap*gap == disc and 1 < p < q and p*q == N:
        return p, q
    return None


def factor(N, seed=2026, delta=Fraction(1,10), scan=1, sampler=None):
    if N < 15 or N%2 == 0 or scan < 1:
        raise ValueError("expected an odd semiprime and a positive scan budget")
    rng = np.random.default_rng(seed)
    cap, padding = optimized_budgets(delta)
    M = 1
    trace = []
    for step in range(cap+1):
        scale, lo, hi = quotient_interval(N, M)
        for z in range(hi, max(lo-1, hi-scan), -1):
            factors = verify(N, z*scale)
            if factors:
                return factors, trace
        if step == cap or hi-lo+1 <= scan:
            break
        base = uniform_base(N, rng)
        d = gcd(N, base)
        if d > 1:
            trace.append(dict(source="gcd", base=base))
            return tuple(sorted((d,N//d))), trace
        bits = (hi*hi-1).bit_length()+padding
        element = pow(base, 2*M, N)
        if sampler is None:
            state = np.zeros(N, dtype=complex)
            state[1] = 1
            y, _ = phase(N, element, bits, state, rng)
        else:
            y = sampler(N, element, bits, rng)
        if not isinstance(y,(int,np.integer)) or not 0 <= y < 1 << bits:
            raise ValueError("invalid readout")
        _, s = decode_first(int(y), bits, hi)
        trace.append(dict(source="phase", M=M, count=hi-lo+1, bits=bits, denominator=s, base=base, element=element, measurement=int(y)))
        M *= s
    return None, trace


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("N", type=int)
    parser.add_argument("--seed", type=int, default=2026)
    parser.add_argument("--scan", type=int, default=1)
    args = parser.parse_args()
    print(factor(args.N, args.seed, scan=args.scan))
