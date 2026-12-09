"""Small finite-grid Fourier distribution; exponential classical reference."""
import numpy as np
from itertools import product
from math import gcd

def distribution(N,bases,Q, *, max_differences=4_000_000):
    d=len(bases)
    if not d or Q<2 or Q**d>262144 or any(gcd(b,N)!=1 for b in bases):raise ValueError('small unit-grid reference only')
    if (2*Q-1)**d > max_differences:
        # Preserve the original finite-grid domain and choose the previous algorithm
        # when the difference box would exceed its work cap.
        return _fiber_distribution(N,bases,Q)
    # Enumerate only difference vectors; their exact weight counts all
    # pairs in the original exponent box with that difference.
    powers = [[pow(b, t, N) for t in range(1-Q, Q)] for b in bases]
    counts = np.zeros((Q,)*d, dtype=np.int64)
    coordinates = range(1-Q, Q)

    def visit(axis, residue, weight, index):
        if axis == d:
            if residue == 1:
                counts[index] += weight
            return
        for t, power in zip(coordinates, powers[axis]):
            visit(axis+1, residue*power % N, weight*(Q-abs(t)), index+(t % Q,))

    visit(0, 1, 1, ())
    probabilities = np.fft.fftn(counts).real / Q**(2*d)
    # The exact transform is nonnegative. Clip floating-point roundoff.
    return np.maximum(probabilities, 0)


def _fiber_distribution(N,bases,Q):
    from .hybrid import value

    fibers={}
    for x in product(range(Q),repeat=len(bases)):
        f=value(N,bases,x)
        fibers.setdefault(f,[]).append(x)
    shape=(Q,)*len(bases)
    prob=np.zeros(shape)
    for indices in fibers.values():
        a=np.zeros(shape)
        a[tuple(np.array(indices).T)]=1
        prob+=abs(np.fft.fftn(a))**2/Q**(2*len(bases))
    return prob


def candidates(samples,Q,d,radius,keep=128):
    """Exhaustive toy baseline, not a polynomial decoder."""
    def score(z):
        vals=[sum(a*b for a,b in zip(y,z))%Q for y in samples]
        return sum(min(v,Q-v)**2 for v in vals)
    zz=[z for z in product(range(-radius,radius+1),repeat=d) if any(z) and next(x for x in z if x)>0]
    return sorted(zz,key=lambda z:(score(z),sum(x*x for x in z),z))[:keep]
