"""Finite-grid pooling experiment; no Gaussian Regev sampler."""
import numpy as np
from sympy import Matrix
from .quotient import CertifiedState
from .fourier import distribution
from .lattice import proposals

def batch(state,A,Q,shots,rng,uniform=False,cap=32):
    roots=state.roots_for_view(A);d=len(roots)
    if not d:return {'tested':0,'accepted':0,'factor':state.factor,'M_after':state.M}
    if uniform:ys=rng.integers(Q,size=(shots,d)).tolist()
    else:
        p=distribution(state.N,[b*b%state.N for b in roots],Q)
        ys=[np.unravel_index(i,p.shape) for i in rng.choice(p.size,shots,p=p.ravel()/p.sum())]
    accepted=tested=0
    try: zz=proposals(ys,Q,d,cap=cap)
    except (AssertionError,ZeroDivisionError): zz=[]
    for z in zz:
        tested+=1;accepted+=state.add(z,A)
        if state.factor:break
    tightened=state.tighten();out=state.compact()
    return {'tested':tested,'accepted':accepted,'tightened':tightened,**out}

def run(N=1067,seed=2026,uniform=False):
    st=CertifiedState(N,[2,3,5]);rng=np.random.default_rng(seed);history=[]
    for A in (Matrix([[1,0],[0,1],[0,0]]),Matrix([[0,0],[1,0],[0,1]])):
        history.append(batch(st,A,64,8,rng,uniform,cap=8))
        if st.factor:break
    return st,history

if __name__=='__main__':
    for uniform in (False,True):
        successes=probes=rounds=0
        for seed in range(30):
            s,h=run(seed=seed,uniform=uniform);successes+=s.factor is not None
            probes+=sum(a['tested'] for a in h);rounds+=len(h)
        print(dict(source='uniform' if uniform else 'ideal finite-grid',N=1067,successes=successes,trials=30,proposals=probes,batches=rounds))
