"""CRT segments for an existential divisor interval, and bisection controller.
No final divisor truth table is compiled. Integer division in preparation
makes a classical trial-division solution cheap; no quantum speedup is claimed.
"""
from dataclasses import dataclass
from math import isqrt
from functools import lru_cache
from .quantum import Feature, prime_stream, anchors, ideal_segment


@lru_cache(maxsize=64)
def moduli(N):
    if N < 4:
        raise ValueError('N must be >= 4')
    M = 1; qs = []
    for p in prime_stream():
        qs.append(p); M *= p
        if M > N+4:
            return tuple(qs), M


def features(N, lo, hi):
    """Half-open block of 1..4 candidate divisors. Target-free deduplication.
    Real candidate products are represented only as CRT residue words.
    Duplicate or unused slots are replaced by distinct values N+j+1.
    """
    if not 2 <= lo < hi <= isqrt(N)+1 or hi-lo > 4:
        raise ValueError('invalid block')
    qs,M = moduli(N)
    words = []
    seen = set()
    for j in range(4):
        d = lo+j
        if d < hi:
            q = N//d
            w = tuple(((d%p)*(q%p))%p for p in qs)
            if w not in seen:
                seen.add(w); words.append(w); continue
        words.append(tuple((N+j+1)%p for p in qs))
    assert len(set(words)) == 4
    fs = []
    for r,p in enumerate(qs):
        t=N%p
        for k in range((p-1).bit_length()):
            fs.append(Feature(tuple((w[r]>>k)&1 for w in words),(t>>k)&1,f'{p}:{k}'))
    return tuple(fs)


def segments(N, lo, hi):
    fs=features(N,lo,hi); A=anchors(fs)
    return tuple(A+(f,) for f in fs if f not in A) or (A,)


@dataclass
class Search:
    N: int
    evaluator: object = ideal_segment
    max_segments: int | None = 100000
    queries: int = 0
    blocks: int = 0
    executions: int = 0

    def __post_init__(self):
        if self.N<4 or (self.max_segments is not None and self.max_segments<0):
            raise ValueError('invalid input/budget')

    def block(self,lo,hi):
        self.blocks+=1
        unknown=False
        for s in segments(self.N,lo,hi):
            if self.max_segments is not None and self.executions>=self.max_segments:
                return None
            self.executions+=1
            bit=self.evaluator(s)
            if bit==0:return 0
            if bit is None:unknown=True
            elif bit!=1:raise ValueError('invalid evaluator bit')
        return None if unknown else 1

    def interval(self,lo,hi):
        if not 2<=lo<=hi<=isqrt(self.N)+1:raise ValueError('invalid interval')
        self.queries+=1; unknown=False
        for a in range(lo,hi,4):
            if self.max_segments is not None and self.executions>=self.max_segments:
                return None
            b=self.block(a,min(a+4,hi))
            if b==1:return 1
            if b is None:unknown=True
        return None if unknown else 0

    def locate(self,lo=2,hi=None,known_composite=False):
        if hi is None:hi=isqrt(self.N)+1
        if not 2<=lo<hi<=isqrt(self.N)+1:raise ValueError('invalid interval')
        if known_composite and (lo,hi)!=(2,isqrt(self.N)+1):
            raise ValueError('composite promise only guarantees full domain')
        trace=[]; initial=1 if known_composite else self.interval(lo,hi)
        if initial!=1:return {'decision':initial,'factor':None,'trace':trace}
        while hi-lo>1:
            mid=(lo+hi)//2; bit=self.interval(lo,mid)
            trace.append({'interval':[lo,mid], 'decision':bit,'executions_total':self.executions})
            if bit is None:return {'decision':None,'factor':None,'trace':trace}
            if bit:hi=mid
            else:lo=mid
        # Verify only the candidate recovered after bisection.
        q,r=divmod(self.N,lo)
        return {'decision':1 if r==0 else None,'factor':[lo,q] if r==0 else None,'trace':trace}
