"""Exact transport of certified column lattices; no claim of full kernel recovery."""
from math import gcd, prod, lcm
from sympy import ImmutableMatrix, Matrix, zeros, ZZ
from sympy.matrices.normalforms import hermite_normal_form as hnf, smith_normal_decomp
from .hermite import insert_column
from .hybrid import certified_component, totient_candidate, is_small_prime

def integer_matrix(A):
    A=Matrix(A)
    if any(x.is_Integer is not True for x in A): raise ValueError('integer matrix required')
    return A

def preimage(H,A):
    H,A=integer_matrix(H),integer_matrix(A)
    if H.rows!=A.rows: raise ValueError('incompatible dimensions')
    D,U,V=smith_normal_decomp(A.row_join(-H),domain=ZZ)
    rank=sum(D[i,i]!=0 for i in range(min(D.shape)))
    return hnf(V[:A.cols,rank:])

def contains(H,z):
    H,z=integer_matrix(H),integer_matrix(z)
    if z.shape!=(H.rows,1): raise ValueError('column vector required')
    if not H.cols:return not any(z)
    try: v,free=H.gauss_jordan_solve(z)
    except ValueError:return False
    if free.rows:raise ValueError('basis must have independent columns')
    return all(x.is_Integer is True for x in v)

def invariant_factors(H):
    H=integer_matrix(H);D,_,_=smith_normal_decomp(H,domain=ZZ)
    return tuple(abs(int(D[i,i])) for i in range(min(D.shape)) if D[i,i])

def scalar_preimage(H,M):
    if not isinstance(M,int) or M<1:raise ValueError('positive integer M required')
    H=integer_matrix(H);D,U,_=smith_normal_decomp(H,domain=ZZ)
    r=sum(D[i,i]!=0 for i in range(min(D.shape)))
    K=zeros(H.rows,r)
    for i in range(r):
        a=abs(int(D[i,i]));K[i,i]=a//gcd(a,M)
    return hnf(U.inv()*K)

class CertifiedState:
    """M is updated only by exact modular certificates; do not assign it externally."""
    def __init__(self,N,roots):
        roots=tuple(roots)
        if N<3 or N%2==0 or not roots or any(gcd(b,N)!=1 for b in roots):raise ValueError('odd N and unit roots required')
        self.N=N;self.roots=tuple(int(b)%N for b in roots);self.H=ImmutableMatrix(zeros(len(roots),0))
        self._smith_basis=None
        self._smith_data=None
        self.M=1;self.factor=None;self.proposals=0
    def _smith(self):
        if self._smith_basis is not self.H:
            D,U,_=smith_normal_decomp(self.H,domain=ZZ)
            self._smith_data=(D,U,U.inv())
            self._smith_basis=self.H
        return self._smith_data

    def root(self,z):
        z=integer_matrix(z)
        if z.shape!=(len(self.roots),1):raise ValueError('wrong relation dimension')
        return prod(pow(b,int(e),self.N) for b,e in zip(self.roots,z))%self.N
    def extend(self,roots):
        roots=tuple(roots)
        if any(gcd(b,self.N)!=1 for b in roots):raise ValueError('unit roots required')
        if roots:
            self.H=self.H.col_join(zeros(len(roots),self.H.cols))
            self.roots+=tuple(int(b)%self.N for b in roots)
    def add(self,z,A=None):
        z=integer_matrix(z)
        if A is not None:
            A=integer_matrix(A)
            if A.rows!=len(self.roots) or z.shape!=(A.cols,1):raise ValueError('wrong view')
            z=A*z
        x=self.root(z);self.proposals+=1
        for a in (x-1,x+1):
            f=gcd(a,self.N)
            if 1<f<self.N:self.factor=f
        if x*x%self.N!=1:return False
        updated=insert_column(self.H,z)
        if updated is not self.H:
            self.H=ImmutableMatrix(updated)
        return True
    def view(self,A):return preimage(self.H,A)
    def residual(self):return scalar_preimage(self.H,self.M)
    def roots_for_view(self,A):
        A=integer_matrix(A)
        if A.rows!=len(self.roots):raise ValueError('wrong view')
        return [self.root(A[:,i]) for i in range(A.cols)]
    def tighten(self,primes=(2,3,5,7,11,13,17,19)):
        primes=tuple(primes)
        if any(not is_small_prime(p) for p in primes):raise ValueError('small primes required')
        D,_,J=self._smith();additions=[]
        for i in range(self.H.cols):
            T=abs(int(D[i,i]));t=T;z=J[:,i];g=pow(self.root(z),2,self.N)
            for p in set(primes):
                while t%p==0 and pow(g,t//p,self.N)==1:t//=p
            if t!=T:
                if not self.add(t*z):raise AssertionError('invalid tightened period')
                additions.append((T,t))
        return additions
    def compressed_view(self):
        D,U,J=self._smith();r=self.H.cols
        periods=[abs(int(D[i,i])) for i in range(r)]
        periods=[t//gcd(t,self.M) for t in periods]+[None]*(self.H.rows-r)
        keep=[i for i,t in enumerate(periods) if t!=1]
        A=self.M*J[:,keep]
        for i,t in enumerate(periods):
            if t==1:
                x=self.root(self.M*J[:,i])
                if x*x%self.N!=1:raise AssertionError('invalid omitted generator')
                for v in (x-1,x+1):
                    f=gcd(v,self.N)
                    if 1<f<self.N:self.factor=f
        return A,tuple(periods[i] for i in keep),U[keep,:]
    def compact(self,primes=(2,3,5,7,11,13,17,19)):
        old=self.M;known=[];periods=[]
        primes=tuple(primes)
        if any(not is_small_prime(p) for p in primes):raise ValueError('small primes required')
        D,_,J=self._smith()
        for i in range(self.H.cols):
            T=abs(int(D[i,i]));z=J[:,i];b=self.root(z)
            if not T:raise AssertionError('invalid Smith certificate')
            g=pow(b,2*old,self.N);t=T//gcd(T,old)
            if pow(g,t,self.N)!=1:raise AssertionError('bad certificate')
            known.append(certified_component(self.N,[g],t,primes))
            periods.append((tuple(map(int,z)),T,t))
            u=2*T;v=0
            while u%2==0:u//=2;v+=1
            x=pow(b,u,self.N)
            for _ in range(v+1):
                f=gcd(x-1,self.N)
                if 1<f<self.N:self.factor=f;break
                x=x*x%self.N
        s=lcm(*known);self.M*=s
        pair=totient_candidate(self.N,self.M)
        if pair:self.factor=pair[0]
        return {'M_before':old,'M_after':self.M,'s':s,'torsion_periods':periods,'rank':self.H.cols,
                'B_before':(self.N-1)//(2*old),'B_after':(self.N-1)//(2*self.M),'factor':self.factor}
