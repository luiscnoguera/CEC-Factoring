"""Variable-width ideal iterative phase estimation; NumPy simulation, not hardware."""
from fractions import Fraction
from math import gcd, lcm, isqrt
import numpy as np

if not __package__:
    import sys
    from pathlib import Path
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from cec_factor.phase_feedback import feedback_word


def parameters(N, K=2, semiprime=False, bound=None):
    """semiprime promises N=p*q with distinct odd primes; bound is optional external promise."""
    if N < 3 or K < 1:
        raise ValueError('N>=3, K>=1 required')
    if semiprime and N % 2 == 0:
        raise ValueError('odd semiprime required')
    B = (N-1)//4 if semiprime and K % 2 == 0 else N-1
    if bound is not None:
        if not 1 <= bound <= B:
            raise ValueError('invalid external order bound')
        B = bound
    m = max(1, (B*B-1).bit_length())
    return B, m, N.bit_length()+1


class IterativePhase:
    """Simulates a work register and a measured/recycled control, no known order.

    Multiplication by a classical constant is an abstract reversible permutation.
    Mapping to elementary gates and ancillas is NOT included. Simulation costs
    exponential memory in bit length; this is not a large-N classical algorithm.
    """
    def __init__(self, N, u, m, *, keep=None):
        if N < 3 or gcd(N,u)!=1 or m<1:
            raise ValueError('unit, positive phase precision required')
        self.N, self.m, self.keep = N,m,keep
        self.width = N.bit_length()+1
        self.D = 1 << (self.width-1)
        self.perms=[]
        for j in range(m):
            c=pow(u,1 << (m-1-j),N)
            p=np.arange(self.D,dtype=np.int64)
            p[:N]=p[:N]*c % N
            self.perms.append(p)

    def branches(self, state, y, j):
        rotated=np.empty_like(state)
        rotated[self.perms[j]]=state
        rotated *= np.exp(-2j*np.pi*feedback_word(y,j,self.keep)/(1 << (j+1)))
        return (state+rotated)/2,(state-rotated)/2

    def initial(self):
        v=np.zeros(self.D,dtype=complex);v[1]=1
        return v

    def sample(self,rng):
        state=self.initial(); y=0
        for j in range(self.m):
            a,b=self.branches(state,y,j)
            p=float(np.sum(abs(a)**2)); q=float(np.sum(abs(b)**2))
            bit=int(rng.random()>=p/(p+q))
            state=(b/np.sqrt(q)) if bit else (a/np.sqrt(p))
            y |= bit << j
        return y


def split(N,a,E):
    """Accept any verified multiple of the order; return only verified factors."""
    if E<1 or pow(a,E,N)!=1: return None
    while E%2==0: E//=2
    x=pow(a,E,N)
    while x!=1:
        d=gcd(x-1,N)
        if 1<d<N and N%d==0:return d,N//d
        x=x*x%N
    return None


def recover(N,a,K,B,m,sample,max_samples=64):
    """Controller gets measurements only, never the order or factors."""
    if gcd(a,N)!=1 or K<1 or B<1 or m<1 or max_samples<1:
        raise ValueError('invalid recovery inputs')
    R=1;u=pow(a,K,N)
    if u==1: return split(N,a,K),0,R
    for j in range(1,max_samples+1):
        y=int(sample())
        if not 0<=y<1<<m:raise ValueError('invalid measurement')
        R=lcm(R,Fraction(y,1<<m).limit_denominator(B).denominator)
        if pow(u,R,N)==1:return split(N,a,K*R),j,R
    return None,max_samples,R


def factor(N,a=2,K=2,semiprime=False,bound=None,max_samples=64,seed=2026):
    d=gcd(a,N)
    if 1<d<N:return (d,N//d),0,0
    B,m,w=parameters(N,K,semiprime,bound)
    phase=IterativePhase(N,pow(a,K,N),m)
    rng=np.random.default_rng(seed)
    return recover(N,a,K,B,m,lambda:phase.sample(rng),max_samples)


if __name__=='__main__':
    for N in (10001,10403,9797,9991):
        B,m,w=parameters(N,2,True)
        print(N,'K=2','B',B,'phase bits',m,'register wires',w,'result',factor(N,semiprime=True))
