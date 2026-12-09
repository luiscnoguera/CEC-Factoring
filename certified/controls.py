"""Reproduce ideal versus uniform controls with identical classical verification."""
import numpy as np
from .fourier import distribution,candidates
from .lattice import proposals
from .quotient import CertifiedState

def run(N,seed,uniform,method):
    st=CertifiedState(N,[2,3]);Q=64;shots=8
    rng=np.random.default_rng(seed)
    if uniform: ys=rng.integers(Q,size=(shots,2)).tolist()
    else:
        p=distribution(N,[4,9],Q)
        ys=[np.unravel_index(i,p.shape) for i in rng.choice(p.size,shots,p=p.ravel()/p.sum())]
    zz=(candidates(ys,Q,2,8,keep=1) if method=='one' else proposals(ys,Q,2,cap=128))
    for z in zz:
        st.add(z)
        if st.factor:break
    st.compact()
    return st.factor,st.proposals

if __name__=='__main__':
    for method in ('one','lll'):
        for N in (35,77,143,1067):
            for uniform in (False,True):
                runs=[run(N,i,uniform,method) for i in range(30)]
                print(dict(method=method,N=N,uniform=uniform,success=sum(f is not None for f,_ in runs),proposals=sum(k for _,k in runs)))
