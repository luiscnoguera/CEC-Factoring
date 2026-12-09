"""Independent short Fourier shots, fixed-dimensional exact LLL decoding."""
from fractions import Fraction
from math import isqrt


def phase_plan(bound, shots=3):
    if bound < 1 or shots < 3:
        raise ValueError("positive order bound and at least three shots required")
    scale = 8 * shots
    stretch = 1 + isqrt((2**shots) * (shots+1) - 1)
    size = stretch * bound
    low, high = 1, 1 << ((size.bit_length()+shots-1)//shots)
    while low < high:
        mid = (low+high)//2
        if mid**shots < size:
            low = mid + 1
        else:
            high = mid
    bits = (12*stretch*scale*bound*low-1).bit_length()
    return bits, scale


def _dot(a, b):
    return sum(x*y for x,y in zip(a,b))


def _orthogonal(rows):
    stars, norms, coeffs = [], [], []
    for row in rows:
        mu = [Fraction(_dot(row, u), n) for u,n in zip(stars,norms)]
        v = [x-sum(m*u[i] for m,u in zip(mu,stars)) for i,x in enumerate(row)]
        stars.append(v)
        norms.append(_dot(v,v))
        coeffs.append(mu)
    return norms, coeffs


def _lll(rows):
    k = 1
    while k < len(rows):
        for j in reversed(range(k)):
            _, mu = _orthogonal(rows)
            m = round(mu[k][j])
            if m:
                rows[k] = [x-m*y for x,y in zip(rows[k],rows[j])]
        norms, mu = _orthogonal(rows)
        if norms[k] >= (Fraction(3,4)-mu[k][k-1]**2)*norms[k-1]:
            k += 1
        else:
            rows[k],rows[k-1] = rows[k-1],rows[k]
            k = max(1,k-1)
    return rows[0]


def decode(bound, ys):
    bits, scale = phase_plan(bound, len(ys))
    Q = 1 << bits
    if any(not isinstance(y,int) or not 0 <= y < Q for y in ys):
        raise ValueError("invalid measured integer")
    rows = [[scale, *ys]]
    for i in range(len(ys)):
        row = [0] * (len(ys)+1)
        row[i+1] = Q
        rows.append(row)
    result = abs(_lll(rows)[0])//scale
    return result if 1 <= result <= bound else None


def sample_batch(N, element, bound, rng, shots=3):
    """Statevector reference. A new work state starts each complete shot."""
    import numpy as np
    try:
        from .congruencias import phase
    except ImportError:
        from congruencias import phase
    from math import gcd
    if N < 2 or gcd(N, element) != 1:
        raise ValueError("a modular unit is required")
    bits, _ = phase_plan(bound,shots)
    ys = []
    for _ in range(shots):
        state = np.zeros(N, dtype=np.complex128)
        state[1] = 1
        y, _ = phase(N, element, bits, state, rng)
        ys.append(int(y))
    return decode(bound, ys), ys


def recover_order(N, element, bound, rng, shots=3, batches=1):
    """Return a strict-majority estimate or None, counting all attempted batches."""
    from collections import Counter
    if batches < 1:
        raise ValueError("positive batch budget required")
    votes = Counter()
    for _ in range(batches):
        result, _ = sample_batch(N, element, bound, rng, shots)
        if result is not None:
            votes[result] += 1
    return next((v for v, count in votes.items()
                 if 2*count > batches and pow(element, v, N) == 1), None)
