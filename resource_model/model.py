"""Exact arithmetic resource accounting, not a new factoring algorithm."""
from bisect import bisect_left
from fractions import Fraction
from math import comb, gcd, isqrt, prod


def ceil_fraction(x):
    x = Fraction(x)
    return -(-x.numerator // x.denominator)


def bisection_bound(candidates):
    if candidates < 1:
        raise ValueError('a positive domain must be nonempty')
    return (candidates - 1).bit_length()


def divisor_domain(N):
    if N < 4:
        raise ValueError('N must be >= 4')
    return isqrt(N) - 1


def allowed(N, modulus):
    if modulus < 2:
        raise ValueError('modulus must be >= 2')
    squares = {x*x % modulus for x in range(modulus)}
    return tuple(a for a in range(modulus) if (a*a-N) % modulus in squares)


def prime_count(N, ell):
    if ell < 3 or ell % 2 == 0 or any(ell % d == 0 for d in range(3, isqrt(ell)+1, 2)):
        raise ValueError('an odd prime is required')
    if N % ell == 0:
        raise ValueError('formula requires a nonzero residue')
    chi = 1 if pow(N, (ell-1)//2, ell) == 1 else -1
    return (ell+chi)//2


def wheel(N, moduli):
    """Explicit small-modulus control only; size can grow exponentially."""
    m, residues = 1, (0,)
    for q in moduli:
        if q < 2 or gcd(m,q) != 1:
            raise ValueError('pairwise coprime moduli required')
        local = allowed(N,q)
        inv = pow(m,-1,q)
        residues = tuple(sorted(r+m*((a-r)*inv % q) for r in residues for a in local))
        m *= q
    return m,residues


def interval_count(lo, hi, period, residues):
    """Half-open interval of nonnegative coordinates, sorted canonical residues."""
    if not 0 <= lo <= hi or period < 1:
        raise ValueError('invalid interval/period')
    if tuple(sorted(set(residues))) != tuple(residues) or any(not 0 <= r < period for r in residues):
        raise ValueError('invalid residues')
    def rank(x):
        k,r = divmod(x,period)
        return k*len(residues)+bisect_left(residues,r)
    return rank(hi)-rank(lo)


def majority_failure(shots, p):
    """Exact binomial upper bound, including a tie as failure."""
    p = Fraction(p)
    if shots < 1 or not 0 <= p < Fraction(1,2):
        raise ValueError('invalid independent error model')
    return sum((comb(shots,j)*p**j*(1-p)**(shots-j)
                for j in range((shots+1)//2,shots+1)), Fraction(0))


def sufficient_shots(max_decisions, p, delta):
    """Conservative odd integer Hoeffding bound; exact rational arithmetic.
    ln(x) <= log2(x) <= ceil(log2(x)) for x >= 1.
    """
    p,delta = Fraction(p),Fraction(delta)
    if max_decisions < 0 or not 0 <= p < Fraction(1,2) or not 0 < delta < 1:
        raise ValueError('invalid error budget')
    if max_decisions == 0 or p == 0:
        return 1
    exponent = bisection_bound(ceil_fraction(Fraction(max_decisions)/delta))
    r = ceil_fraction(Fraction(exponent)/(2*(Fraction(1,2)-p)**2))
    return max(1,r+(r%2==0))


def schedule(Q, w, stages, shots, shot_seconds, classical_seconds=0):
    """Ideal equal-duration, stage-barrier schedule, not a hardware prediction.
    Each stage contains independent segment decisions of common width w.
    Parallel capacity is nominal; routing and backend scheduling are excluded.
    """
    stages = tuple(stages)
    tau,tc = Fraction(shot_seconds),Fraction(classical_seconds)
    if w < 1 or Q < w or shots < 1 or tau < 0 or tc < 0 or any(s < 0 for s in stages):
        raise ValueError('invalid resource assumptions')
    parallel = Q//w
    batches = sum((s+parallel-1)//parallel for s in stages)
    return dict(parallel=parallel, decisions=sum(stages), batches=batches,
                shots_total=shots*sum(stages), quantum_seconds=batches*shots*tau,
                total_seconds=batches*shots*tau+tc)


if __name__ == '__main__':
    # Illustrative assumed workload; not an actual full-domain factoring run.
    K,S,Q,w = 1024,3,144,9
    p,delta = Fraction(3,100),Fraction(1,10**9)
    r = sufficient_shots(K*S,p,delta)
    out = schedule(Q,w,[S]*K,r,Fraction(1,1000))
    print('Hypothetical schedule:',out,'shots per decision:',r)
    print('Exact union bound <= delta:',K*S*majority_failure(r,p)<=delta)
