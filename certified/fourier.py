"""Small finite-grid Fourier distribution; exponential classical reference."""
import numpy as np
from itertools import product
from math import gcd
from .hybrid import value

def distribution(N,bases,Q):
    d=len(bases)
    if not d or Q<2 or Q**d>262144 or any(gcd(b,N)!=1 for b in bases):raise ValueError('small unit-grid reference only')
    fibers={}
    for x in product(range(Q),repeat=d):
        f=value(N,bases,x);fibers.setdefault(f,[]).append(x)
    shape=(Q,)*d;prob=np.zeros(shape)
    for indices in fibers.values():
        a=np.zeros(shape);a[tuple(np.array(indices).T)]=1
        prob+=abs(np.fft.fftn(a))**2/Q**(2*d)
    return prob

def candidates(samples,Q,d,radius,keep=128):
    """Exhaustive toy baseline, not a polynomial decoder."""
    def score(z):
        vals=[sum(a*b for a,b in zip(y,z))%Q for y in samples]
        return sum(min(v,Q-v)**2 for v in vals)
    zz=[z for z in product(range(-radius,radius+1),repeat=d) if any(z) and next(x for x in z if x)>0]
    return sorted(zz,key=lambda z:(score(z),sum(x*x for x in z),z))[:keep]
