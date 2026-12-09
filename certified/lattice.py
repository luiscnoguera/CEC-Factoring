"""Bounded LLL proposals, not a recovery theorem."""
from itertools import combinations
from sympy import Matrix

def proposals(samples,Q,d,scale=1,cap=128):
    if Q<2 or d<1 or scale<1 or cap<1 or not samples or any(len(y)!=d or any(not 0<=int(v)<Q or int(v)!=v for v in y) for y in samples):
        raise ValueError('invalid sample grid')
    m=len(samples)
    rows=[[scale*int(i==j) for j in range(d)]+[int(y[i]) for y in samples] for i in range(d)]
    rows += [[0]*d+[Q*int(i==j) for j in range(m)] for i in range(m)]
    R=Matrix(rows).lll()
    zz=[tuple(int(R[i,j])//scale for j in range(d)) for i in range(d+m)]
    out=set()
    def insert(z):
        if any(z):
            if next(v for v in z if v)<0:z=tuple(-v for v in z)
            out.add(z)
    for z in zz:insert(z)
    for a,b in combinations(zz,2):
        for sign in (-1,1):insert(tuple(x+sign*y for x,y in zip(a,b)))
    def score(z):
        rem=[sum(int(y[i])*z[i] for i in range(d))%Q for y in samples]
        return (scale**2*sum(x*x for x in z)+sum(min(v,Q-v)**2 for v in rem),z)
    return sorted(out,key=score)[:cap]
