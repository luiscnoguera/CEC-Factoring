"""Trajectory simulator: abstract modular-block Pauli noise; not calibrated hardware."""
import numpy as np
from spectral import IterativePhase, parameters, recover
from arith import stages,verify,small_stages,verify_small

class NoisyPhase(IterativePhase):
    def __init__(self,N,u,m,block_error,readout,reset):
        super().__init__(N,u,m); self.pe=block_error;self.pr=readout;self.ps=reset
        self.ids=np.arange(self.D);self.n=self.width-1
    def sample(self,rng):
        state=self.initial(); y=0
        for j in range(self.m):
            rotated=np.empty_like(state);rotated[self.perms[j]]=state
            rotated*=np.exp(-2j*np.pi*y/(1<<(j+1)))
            if rng.random()<self.ps:rotated*=-1
            if rng.random()<self.pe:rotated*=-1
            if rng.random()<self.pe:
                mask=1<<int(rng.integers(self.n));pauli=int(rng.integers(3))
                if pauli in (1,2):
                    sign=1-2*((self.ids&mask)!=0);state*=sign;rotated*=sign
                if pauli in (0,2):state=state[self.ids^mask];rotated=rotated[self.ids^mask]
            a=(state+rotated)/2;b=(state-rotated)/2
            p=float(np.sum(abs(a)**2));q=float(np.sum(abs(b)**2))
            bit=int(rng.random()>=p/(p+q));state=b/np.sqrt(q) if bit else a/np.sqrt(p)
            y|=(bit^int(rng.random()<self.pr))<<j
        return y

class GateNoise:
    """Statevector trajectories, Pauli fault on one operand after each abstract MCX."""
    def __init__(self,N,u,m,p,readout,reset,small=False):
        self.n=N.bit_length(); self.w=self.n+1 if small else 2*self.n+2;self.ctl=self.n if small else 2*self.n;self.m=m
        self.D=1<<self.w; self.ids=np.arange(self.D); self.p=p;self.pr=readout;self.ps=reset
        self.low=self.ids[(self.ids&(1<<self.ctl))==0];self.high=self.low|(1<<self.ctl)
        self.gs=[]
        for block in (small_stages if small else stages)(N,u,m):
            compiled=[]
            for cs,t in block:
                mask=sum(1<<c for c in cs);ix=self.ids[(self.ids&mask)==mask]
                lo=ix[(ix&(1<<t))==0];hi=lo|(1<<t)
                compiled.append((lo,hi,cs+(t,)))
            self.gs.append(compiled)
    def pauli(self,v,rng,qs):
        mask=1<<int(rng.choice(qs));p=int(rng.integers(3))
        if p in (1,2):v*=1-2*((self.ids&mask)!=0)
        return v[self.ids^mask] if p in (0,2) else v
    def H(self,v):
        a=v[self.low].copy();b=v[self.high].copy();v[self.low]=(a+b)/np.sqrt(2);v[self.high]=(a-b)/np.sqrt(2)
    def sample(self,rng):
        v=np.zeros(self.D,complex);v[1]=1;y=0
        for j,block in enumerate(self.gs):
            if rng.random()<self.ps:v=v[self.ids^(1<<self.ctl)]
            self.H(v)
            for lo,hi,qs in block:
                v[lo],v[hi]=v[hi].copy(),v[lo].copy()
                if rng.random()<self.p:v=self.pauli(v,rng,qs)
            v[self.high]*=np.exp(-2j*np.pi*y/(1<<(j+1)));self.H(v)
            p=float(np.sum(abs(v[self.high])**2));q=float(np.sum(abs(v[self.low])**2));bit=int(rng.random()<p/(p+q))
            if bit:v[self.low]=v[self.high]/np.sqrt(p);v[self.high]=0
            else:v[self.high]=0;v[self.low]/=np.sqrt(q)
            y|=(bit^int(rng.random()<self.pr))<<j
        return y

def trials(N,base,shots,trials,seed,noise,gate=False,uniform=False,small=False):
    B,m,_=parameters(N,2,True);rng=np.random.default_rng(seed)
    phase=(GateNoise(N,pow(base,2,N),m,*noise,small=small) if gate else NoisyPhase(N,pow(base,2,N),m,*noise)) if not uniform else None
    good=0;used=[]
    for _ in range(trials):
        sample=(lambda:int(rng.integers(1<<m))) if uniform else (lambda:phase.sample(rng))
        f,k,R=recover(N,base,2,B,m,sample,shots)
        if f is not None:
            assert 1<f[0]<N and f[0]*f[1]==N;good+=1
        used.append(k)
    return {'N':N,'mode':'uniform' if uniform else ('small_gate' if small else 'logical_gate') if gate else 'block','noise':noise,'trials':trials,'shot_cap':shots,'success':good,'mean_used':round(float(np.mean(used)),2)}
if __name__=='__main__':
    import json
    print('Basis-state reversible checks:',verify(),flush=True)
    for noise in ((0,0,0),(.01,.01,.005),(.05,.03,.02),(.15,.08,.04)):
        print(json.dumps(trials(10001,2,12,30,2026,noise)),flush=True)
    print(json.dumps(trials(10001,2,12,30,2026,(0,0,0),uniform=True)),flush=True)
    for noise in ((0,0,0),(.001,.01,.005),(.005,.03,.02)):
        print(json.dumps(trials(21,2,8,20,2026,noise,gate=True)),flush=True)
    print(json.dumps(trials(21,2,8,20,2026,(0,0,0),uniform=True)),flush=True)
    print('Small-circuit complete basis checks:',verify_small(),flush=True)
    for N in (15,21):
        B,m,_=parameters(N,2,True)
        print('Small plan:',N,'width',N.bit_length()+1,'phase bits',m,'MCX/X',sum(map(len,small_stages(N,4,m))),flush=True)
        for noise in ((0,0,0),(.001,.01,.005),(.005,.03,.02)):
            print(json.dumps(trials(N,2,8,30,2026,noise,gate=True,small=True)),flush=True)
        print(json.dumps(trials(N,2,8,30,2026,(0,0,0),uniform=True)),flush=True)
