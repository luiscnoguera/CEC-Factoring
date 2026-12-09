"""Exact divisor intervals using integer linear forms on d*(N/d)=N."""
from dataclasses import dataclass
from fractions import Fraction
from math import isqrt


def slope(numerator, denominator, cap):
    """Last regular continued-fraction convergent of denominator at most cap."""
    p0, q0, p1, q1 = 0, 1, 1, 0
    while denominator:
        a, rem = divmod(numerator, denominator)
        p, q = a*p1 + p0, a*q1 + q0
        if q > cap:
            break
        p0, q0, p1, q1 = p1, q1, p, q
        numerator, denominator = denominator, rem
    return p1, q1


@dataclass(frozen=True)
class Window:
    s: int
    r: int
    first: int
    last: int

    @property
    def cost(self):
        return max(0, self.last - self.first + 1)


def window(N, left, right, s, r):
    """Closed divisor interval; exact integer hull of s*x+r*N/x."""
    endpoints = [Fraction(s*x*x+r*N, x) for x in (left, right)]
    high = max(endpoints)
    if s*left*left <= r*N <= s*right*right:
        first = isqrt(4*s*r*N-1) + 1
    else:
        low = min(endpoints)
        first = -(-low.numerator // low.denominator)
    return Window(s, r, first, high.numerator // high.denominator)


def decide(N, lo, hi, budget=None):
    """Return (divisor, tests, route). 0 = certified absent; None = budget exhausted."""
    if N < 4 or not 2 <= lo <= hi <= isqrt(N)+1 or (budget is not None and budget < 0):
        raise ValueError("invalid half-open divisor interval or budget")
    length = hi-lo
    if not length:
        return 0, 0, "empty"
    width = length-1
    s, r = slope(N, lo*lo, max(1, width))
    windows = [window(N, lo, hi-1, s, r), window(N, lo, hi-1, 1, 1)]
    best = min(windows, key=lambda w: w.cost)
    tested = 0
    if length <= best.cost:
        for d in range(lo, hi):
            if tested == budget:
                return None, tested, "direct"
            tested += 1
            if N % d == 0:
                return d, tested, "direct"
        return 0, tested, "direct"
    for a in range(best.first, best.last+1):
        if tested == budget:
            return None, tested, "linear"
        tested += 1
        z = a*a-4*best.s*best.r*N
        b = isqrt(z)
        if b*b == z:
            for root in (a-b, a+b):
                d, rem = divmod(root, 2*best.s)
                if rem == 0 and lo <= d < hi and N % d == 0:
                    return d, tested, "linear"
    return 0, tested, "linear"
