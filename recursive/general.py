"""Verified splitting for arbitrary odd composites using reset order samples."""
from fractions import Fraction
from math import gcd

import numpy as np

if __package__:
    from .congruencias import decode_first, phase
    from .orden import budgets
else:
    from congruencias import decode_first, phase
    from orden import budgets


def power_base(N):
    """Return a proper exact root if N is a perfect power."""
    for exponent in range(2, N.bit_length()):
        lo, hi = 1, 1 << ((N.bit_length() + exponent - 1) // exponent)
        while lo + 1 < hi:
            mid = (lo + hi) // 2
            if mid**exponent < N:
                lo = mid
            else:
                hi = mid
        if hi**exponent == N:
            return hi
    return None


def split_trial(N, exponent, base):
    """Always return a proper divisor or None, even for a false exponent."""
    if N < 3 or exponent < 1 or not 1 <= base < N:
        raise ValueError("positive exponent and base in [1, N) required")
    d = gcd(base, N)
    if 1 < d < N:
        return d
    odd = exponent
    while odd % 2 == 0:
        odd //= 2
    x = pow(base, odd, N)
    for _ in range((exponent // odd).bit_length()):
        d = gcd(x - 1, N)
        if 1 < d < N:
            return d
        if x == 1:
            break
        x = x*x % N
    return None


def split_composite(N, seed=0, delta=Fraction(1, 10), sample=None):
    """Input is promised composite. An inconclusive run returns None."""
    return _split_from_module(N, seed, delta, sample, 1)


def _split_from_module(N, seed, delta, sample, initial_M):
    """Internal route: initial_M must divide the square-group exponent for odd N.

    The certified wrapper establishes this precondition by exact relation tests.
    """
    if not isinstance(initial_M, int) or initial_M < 1:
        raise ValueError('positive initial module required')
    if N < 4:
        raise ValueError("expected N >= 4")
    delta = Fraction(delta)
    if not 0 < delta < 1:
        raise ValueError("delta must lie between zero and one")
    if N % 2 == 0:
        return 2, []
    root = power_base(N)
    if root is not None:
        return root, []
    rng = np.random.default_rng(seed)
    def base():
        size = (N.bit_length()+7)//8
        while True:
            value = int.from_bytes(rng.bytes(size), 'big') % (1 << N.bit_length())
            if 0 < value < N:
                return value
    k, t = budgets(delta/2)
    M = initial_M
    trace = []
    for _ in range(k):
        g = base()
        d = gcd(g, N)
        if d > 1:
            return d, trace
        B = (N-1)//(2*M)
        if B <= 1:
            break
        element = pow(g, 2*M, N)
        if element == 1:
            trace.append(dict(bound=B, denominator=1, bits=0))
            continue
        bits = (B*B-1).bit_length()+t
        if sample is None:
            state = np.zeros(N, dtype=np.complex128)
            state[1] = 1
            y, _ = phase(N, element, bits, state, rng)
        else:
            y = sample(N, element, bits, rng)
        if not isinstance(y, (int, np.integer)) or not 0 <= y < 1 << bits:
            raise ValueError("invalid phase measurement")
        _, s = decode_first(int(y), bits, B)
        M *= s
        trace.append(dict(bound=B, denominator=s, bits=bits))
    trials = 0
    while Fraction(1, 1 << trials) > delta/2:
        trials += 1
    for _ in range(trials):
        d = split_trial(N, 2*M, base())
        if d is not None:
            return d, trace
    return None, trace
