"""Exact Fermat interval wheel and rank bisection; nine-qubit CRT kernel."""
from bisect import bisect_left
from dataclasses import dataclass, field
from functools import lru_cache
from math import isqrt, prod
from .factor import moduli, Search
from .quantum import Feature, anchors, ideal_segment

MODS = (64, 3, 5, 7, 11, 13)
W = prod(MODS)


@dataclass(frozen=True)
class Wheel:
    residues: tuple
    def rank(self, x):
        """Number of allowed nonnegative integers strictly below x."""
        if x < 0: raise ValueError('negative coordinate')
        q, r = divmod(x, W)
        return q*len(self.residues)+bisect_left(self.residues,r)

    def value(self, i):
        if i < 0 or not self.residues: raise ValueError('invalid rank')
        q,r = divmod(i,len(self.residues))
        return q*W+self.residues[r]


@lru_cache(maxsize=32)
def wheel(n_mod_w):
    rs=(0,); m=1
    for q in MODS:
        squares={x*x%q for x in range(q)}
        good=[x for x in range(q) if (x*x-n_mod_w)%q in squares]
        inv=pow(m,-1,q)
        rs=tuple(r+m*((g-r)*inv%q) for r in rs for g in good)
        m*=q
    return Wheel(tuple(sorted(rs)))


def a_bounds(N,lo,hi):
    """Exact half-open Fermat interval corresponding to odd d in [lo,hi)."""
    if N<5 or N%2==0 or not 2<=lo<=hi<=isqrt(N)+1:
        raise ValueError('invalid odd-N divisor interval')
    l=lo+(lo%2==0); u=hi-1-((hi-1)%2==0)
    if l>u:return 0,0
    a=max(isqrt(N-1)+1,(u*u+N+2*u-1)//(2*u))
    b=(l*l+N)//(2*l)+1
    return a,max(a,b)


def rank_bounds(N,lo,hi):
    a,b=a_bounds(N,lo,hi); w=wheel(N%W)
    return w.rank(a),w.rank(b)


def fermat_segments(N, values):
    """Up to four a's; floor roots but no perfect-square or final equality test."""
    values=tuple(values)
    if N<5 or not 1<=len(values)<=4 or len(set(values))!=len(values):raise ValueError('invalid block')
    roots=[]
    for a in values:
        if not isqrt(N-1)+1<=a<=(N+9)//6:raise ValueError('outside nontrivial Fermat domain')
        roots.append(isqrt(a*a-N))
    bound=max(4,2*max(roots));qs,_=moduli(bound); words=[]; seen=set()
    for j in range(4):
        if j<len(values):
            a=values[j]
            b=roots[j]
            word=tuple(((a%q)**2-(b%q)**2-N%q)%q for q in qs)
            if word not in seen:
                seen.add(word);words.append(word);continue
        words.append(tuple((bound+j+1)%q for q in qs))
    assert len(set(words))==4
    fs=tuple(Feature(tuple((word[r]>>k)&1 for word in words),0,f'{q}:{k}')
             for r,q in enumerate(qs) for k in range((q-1).bit_length()))
    A=anchors(fs)
    return tuple(A+(f,) for f in fs if f not in A) or (A,)


@dataclass
class Temporal:
    N: int
    evaluator: object = ideal_segment
    max_segments: int | None = 100000
    queries: int = 0
    blocks: int = 0
    executions: int = 0
    positions: int = 0
    cache_hits: int = 0
    cache: dict = field(default_factory=dict)

    def __post_init__(self):
        if self.N<4 or (self.max_segments is not None and self.max_segments<0):raise ValueError('invalid input/budget')

    def block(self,values):
        values=tuple(values)
        if values in self.cache:
            self.cache_hits+=1;return self.cache[values]
        self.blocks+=1;self.positions+=len(values)
        unknown=False
        for seg in fermat_segments(self.N,values):
            if self.max_segments is not None and self.executions>=self.max_segments:return None
            self.executions+=1;bit=self.evaluator(seg)
            if bit==0:self.cache[values]=0;return 0
            if bit is None:unknown=True
            elif bit!=1:raise ValueError('invalid evaluator bit')
        if unknown:return None
        self.cache[values]=1;return 1

    def rank_interval(self,lo,hi):
        """Return decision and positive subblock, not a witness. Empty is exact 0."""
        if not 0<=lo<=hi:raise ValueError('invalid rank range')
        self.queries+=1;w=wheel(self.N%W);unknown=False
        i=lo
        while i<hi:
            if self.max_segments is not None and self.executions>=self.max_segments:return None,None
            j=min(i+(1 if i==lo else 4),hi);bit=self.block(w.value(t) for t in range(i,j))
            if bit==1:return 1,(i,j)
            if bit is None:unknown=True
            i=j
        return (None if unknown else 0),None

    def interval(self,lo,hi):
        if self.N%2==0:raise ValueError('use baseline for restricted even-N intervals')
        return self.rank_interval(*rank_bounds(self.N,lo,hi))[0]

    def locate(self,known_composite=False,lo=2,hi=None):
        N=self.N;end=isqrt(N)+1;hi=end if hi is None else hi
        if not 2<=lo<=hi<=end:raise ValueError('invalid interval')
        if known_composite and (lo,hi)!=(2,end):raise ValueError('promise requires full domain')
        if N%2==0:
            if lo<=2<hi:return {'decision':1,'factor':[2,N//2],'trace':[],'route':'even'}
            remaining = None if self.max_segments is None else max(0, self.max_segments-self.executions)
            s=Search(N,self.evaluator,remaining);r=s.locate(lo,hi) if lo<hi else {'decision':0,'factor':None,'trace':[]}
            self.queries+=s.queries;self.blocks+=s.blocks;self.executions+=s.executions
            return dict(r,route='baseline-even')
        lo,hi=rank_bounds(N,lo,hi);initial=hi-lo;trace=[]
        def out(bit,factor=None):return dict(decision=bit,factor=factor,trace=trace,route='fermat-wheel',initial_ranks=initial)
        if lo==hi:return out(None if known_composite else 0)
        if not known_composite:
            bit,window=self.rank_interval(lo,hi)
            if bit!=1:return out(bit)
            lo,hi=window
        while hi-lo>1:
            mid=(lo+hi)//2;bit,window=self.rank_interval(lo,mid)
            trace.append(dict(interval=[lo,mid],decision=bit,positive_window=window,executions_total=self.executions))
            if bit is None:return out(None)
            if bit:lo,hi=window
            else:lo=mid
        a=wheel(N%W).value(lo);b=isqrt(a*a-N);p,q=a-b,a+b
        return out(1,[p,q]) if p>1 and p*q==N else out(None)
