"""Controlled modular multiplication, valid x<N, clean scratch, no order/factors."""
from math import gcd

def plan(N,c):
    n=N.bit_length(); x=list(range(n)); y=list(range(n,2*n)); ctl=2*n; f=ctl+1
    if not 0<c<N or gcd(c,N)!=1: raise ValueError('unit required')
    gates=[]
    def X(target,cs=()):
        assert target not in cs and len(cs)==len(set(cs))
        gates.append((tuple(cs),target))
    def pattern(reg,v,cs,target):
        zeros=[b for i,b in enumerate(reg) if not (v>>i)&1]
        for b in zeros:X(b)
        X(target,tuple(cs)+tuple(reg))
        for b in reversed(zeros):X(b)
    def ge(reg,t,cs,target):
        if t==0:X(target,cs);return
        if t>=1<<len(reg):return
        for i in range(len(reg)):
            if not (t>>i)&1:pattern(reg[i:],(t>>i)|1,cs,target)
        pattern(reg,t,cs,target)
    def add(reg,k,cs):
        k%=1<<len(reg)
        for i in range(len(reg)):
            if (k>>i)&1:
                for j in range(len(reg)-1,i,-1):X(reg[j],tuple(cs)+tuple(reg[i:j]))
                X(reg[i],cs)
    def modadd(k,cs):
        k%=N
        if not k:return
        ge(y,N-k,cs,f);add(y,k,cs);add(y,-N,(f,))
        X(f,cs);ge(y,k,cs,f)
    if c==1:return gates
    for i,b in enumerate(x):modadd(c*(1<<i),(ctl,b))
    for a,b in zip(x,y):
        X(b,(a,));X(a,(ctl,b));X(b,(a,))
    inv=pow(c,-1,N)
    for i,b in enumerate(x):modadd(-inv*(1<<i),(ctl,b))
    return gates

def stages(N,u,m):return [plan(N,pow(u,1<<(m-1-j),N)) for j in range(m)]

def verify():
    import numpy as np
    checked=0
    for N in (15,21,35,77,10001):
        n=N.bit_length(); inputs=np.arange(N,dtype=np.int64); ctl=1<<(2*n)
        for c in (2,4,8,N-1):
            if gcd(c,N)!=1:continue
            gs=plan(N,c)
            for active in (0,1):
                words=inputs+active*ctl
                for cs,t in gs:
                    mask=sum(1<<c for c in cs);words ^= ((words&mask)==mask).astype(np.int64)<<t
                expected=(inputs*c%N if active else inputs)+active*ctl
                assert np.array_equal(words,expected),(N,c,active)
                checked+=N
    return checked

def small_plan(N,c):
    """Explicit small permutation; exponential synthesis, for hardware smoke test only."""
    n=N.bit_length(); ctl=n; gates=[]
    if gcd(c,N)!=1:raise ValueError('unit required')
    if c==1:return gates
    def edge(a,b):
        t=(a^b).bit_length()-1
        cs=[i for i in range(n) if i!=t];zero=[i for i in cs if not (a>>i)&1]
        for i in zero:gates.append(((),i))
        gates.append((tuple(cs+[ctl]),t))
        for i in reversed(zero):gates.append(((),i))
    def swap(a,b):
        path=[a]
        for i in range(n):
            if ((a^b)>>i)&1:path.append(path[-1]^(1<<i))
        edges=list(zip(path,path[1:]))
        for x,y in edges+edges[-2::-1]:edge(x,y)
    # Optimized exact rotation for Mersenne moduli and powers of two.
    if N==(1<<n)-1 and c&(c-1)==0:
        for _ in range(c.bit_length()-1):
            for a in range(n-1,0,-1):
                b=a-1;gates.extend([((a,),b),((ctl,b),a),((a,),b)])
        return gates
    visited=set()
    for x in range(N):
        if x in visited:continue
        cycle=[];y=x
        while y not in visited:
            visited.add(y);cycle.append(y);y=c*y%N
        for y in cycle[1:]:swap(cycle[0],y)
    return gates

def small_stages(N,u,m):return [small_plan(N,pow(u,1<<(m-1-j),N)) for j in range(m)]

def verify_small():
    count=0
    for N in (15,21,35):
        n=N.bit_length()
        for c in range(1,N):
            if gcd(c,N)!=1:continue
            gates=small_plan(N,c)
            for x in range(1<<n):
                for a in (0,1):
                    word=x+(a<<n)
                    for cs,t in gates:
                        mask=sum(1<<i for i in cs)
                        if word&mask==mask:word^=1<<t
                    assert word==(x*c%N if a and x<N else x)+(a<<n),(N,c,x,a)
                    count+=1
    return count
