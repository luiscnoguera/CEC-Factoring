"""Ideal adaptive joint phase estimation; not physical hardware."""
from fractions import Fraction
from math import gcd, isqrt, lcm
import argparse
import numpy as np
if not __package__:
    import sys
    from pathlib import Path
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from cec_factor.phase_feedback import feedback_word

def domain(N):
    if N < 15 or N % 2 == 0:
        raise ValueError('Requires promised N=p*q, odd distinct primes p<q<2p')
    return isqrt(N-1)+1,isqrt(9*N//8)

def combine(c,M,b,s):
    h=gcd(M,s)
    if (b-c)%h:return None
    t=s//h
    k=0 if t==1 else ((b-c)//h)*pow(M//h,-1,t)%t
    return (c+M*k)%(M*t),M*t

def rank_count(c,M,C):
    return 0 if c>=C else (C-1-c)//M+1

def verify_coordinate(N,a):
    z=a*a-N
    if z<0:return None
    b=isqrt(z);p=a-b;q=a+b
    return (p,q) if b*b==z and 1<p<q<N and p*q==N else None

def phase(N,u,m,state,rng,keep=None):
    y=0;ids=np.arange(N,dtype=np.int64)
    powers = [u % N]
    for _ in range(1, m):
        powers.append(powers[-1] ** 2 % N)
    for h, c in enumerate(reversed(powers)):
        rotated=np.empty_like(state);rotated[(ids*c)%N]=state
        rotated*=np.exp(-2j*np.pi*feedback_word(y,h,keep)/(1<<(h+1)))
        a=(state+rotated)/2;b=(state-rotated)/2
        pa=float(np.vdot(a,a).real);pb=float(np.vdot(b,b).real)
        if rng.random()<pa/(pa+pb):state=a/np.sqrt(pa)
        else:state=b/np.sqrt(pb);y|=1<<h
    return y,state

def decode_first(y,m,B):
    f=Fraction(y,1<<m).limit_denominator(B)
    return f.numerator%f.denominator,f.denominator

def decode_second(u,s,y,m):
    if s==1:return 0
    Q=1<<m;v=((2*s*y+Q)//(2*Q))%s
    return v*pow(u,-1,s)%s

def joint_sample(N,g,L,c,M,padding,rng):
    B=max(1,(N-1)//(4*M));G=pow(g,2*M,N);H=pow(g,N+1-2*(L+c),N)
    m1=max(1,(B*B-1).bit_length()+padding)
    state=np.zeros(N,dtype=np.complex128);state[1]=1
    y,state=phase(N,G,m1,state,rng)
    u,s=decode_first(y,m1,B)
    if s==1:return 0,1,m1,0
    m2=s.bit_length()+padding
    z,_=phase(N,H,m2,state,rng)
    return decode_second(u,s,z,m2),s,m1,m2

def solve(N,seed=2026,padding=6,max_sessions=16):
    L,U=domain(N);C=U-L+1
    if C<=0:return None,[]
    rng=np.random.default_rng(seed);c,M=0,1;trace=[]
    if C==1:return verify_coordinate(N,L),trace
    for i in range(max_sessions):
        g=int(rng.integers(1,N));f=gcd(g,N)
        if 1<f<N:
            trace.append(dict(session=i+1,source='classical_gcd',base=g))
            return (min(f,N//f),max(f,N//f)),trace
        b,s,m1,m2=joint_sample(N,g,L,c,M,padding,rng)
        merged=(c+M*b,M*s);status='accumulated'
        if rank_count(*merged,C)==0:
            c,M=0,1;status='restart'
        else:c,M=merged
        count=rank_count(c,M,C)
        trace.append(dict(session=i+1,source='joint_phase',base=g,quotient_residue=b,quotient_modulus=s,
                          combined_residue=c,combined_modulus=M,remaining=count,
                          phase_bits_G=m1,phase_bits_H=m2,status=status))
        if count==1:
            f=verify_coordinate(N,L+c)
            if f:return f,trace
            c,M=0,1;trace[-1]['status']='failed_verification_restart'
    return None,trace

if __name__=='__main__':
    import json
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('N',type=int,nargs='?',default=10001)
    p.add_argument('--seed',type=int,default=2026)
    p.add_argument('--padding',type=int,default=6)
    p.add_argument('--sessions',type=int,default=16)
    a=p.parse_args()
    if not 0<=a.padding<=16 or a.sessions<1 or a.N>100000:
        p.error('Local simulator safety bound: N<=100000, padding 0..16, sessions>=1')
    f,t=solve(a.N,a.seed,a.padding,a.sessions)
    print(json.dumps(dict(N=a.N,interval=domain(a.N),register_wires=a.N.bit_length()+1,
                          factors=f,trace=t),indent=2))
