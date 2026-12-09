"""Classical group adapters; not a compiled Regev circuit."""
from math import gcd, isqrt, prod
from sympy import Matrix, ZZ
from sympy.matrices.normalforms import smith_normal_form

def fib_digits(x):
    if x<0: raise ValueError('nonnegative exponent')
    f=[1,2]
    while f[-1]<=x: f.append(sum(f[-2:]))
    bits=[0]*len(f)
    for i in reversed(range(len(f))):
        if f[i]<=x: bits[i]=1;x-=f[i]
    assert x==0
    return bits

def selected_products(N,bases,exponents):
    if len(bases)!=len(exponents) or not bases or any(gcd(b,N)!=1 for b in bases):
        raise ValueError('matching unit bases required')
    ds=[fib_digits(x) for x in exponents]
    return [prod(b for b,d in zip(bases,ds) if j<len(d) and d[j])%N
            for j in range(max(map(len,ds)))]

def fib_product(N,bases,exponents):
    """Classical simulation of reversible Fibonacci updates, including cleanup."""
    cs=selected_products(N,bases,exponents)
    a=b=1
    for c in reversed(cs): a,b=(a*b*c)%N,a
    a,b=a*b%N,a
    result=a
    a,b=b,a*pow(b,-1,N)%N
    for c in cs: a,b=b,a*pow(b*c,-1,N)%N
    return result,(a,b),len(cs)

def value(N,bases,rel):
    return prod(pow(a,int(e),N) for a,e in zip(bases,rel))%N

def verified_multiple(N,bases,rows):
    d=len(bases)
    if not d or any(gcd(b,N)!=1 for b in bases):raise ValueError('unit bases required')
    if not rows or any(len(row)!=d or any(not isinstance(e,int) for e in row) or value(N,bases,row)!=1 for row in rows):
        raise ValueError('invalid relation')
    A=Matrix(rows)
    if A.rank()!=d:raise ValueError('rank deficient')
    diag=smith_normal_form(A,domain=ZZ)
    factors=[abs(int(diag[i,i])) for i in range(d)]
    T=factors[-1]
    if not all(pow(b,T,N)==1 for b in bases):raise AssertionError('annihilator check')
    return T,factors

def is_small_prime(p):
    return isinstance(p,int) and 2<=p<=10000 and all(p%d for d in range(2,isqrt(p)+1))

def certified_component(N,bases,T,primes=(2,3,5,7,11,13,17,19)):
    """Exact selected prime valuations of an exponent, from an annihilator."""
    if T<1 or any(gcd(b,N)!=1 or pow(b,T,N)!=1 for b in bases):
        raise ValueError('not an annihilator')
    s=1
    for p in set(primes):
        if not is_small_prime(p):raise ValueError('only specified small primes allowed')
        t=T;e=0
        while t%p==0:t//=p;e+=1
        top=0
        for b in bases:
            y=pow(b,t,N);k=0
            while y!=1:
                y=pow(y,p,N);k+=1
                if k>e:raise AssertionError('valuation exceeds multiple')
            top=max(top,k)
        s*=p**top
    return s

def totient_candidate(N,M):
    D=2*M*gcd(2*M,N-1)
    a2=N+1-D;disc=a2*a2-4*N
    if a2<=0 or disc<0:return None
    z=isqrt(disc)
    if z*z!=disc or (a2-z)%2:return None
    p,q=(a2-z)//2,(a2+z)//2
    return (p,q) if 1<p<=q<N and p*q==N else None
