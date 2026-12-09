"""Exact binary convolution via NTT; reversible Boolean synthesis, not native routing."""
from math import gcd, isqrt
from arithmetic.circuit import Builder, resources

def isprime(p):
    # Deterministic reference compiler, polynomial but potentially expensive.
    return p>=2 and all(p%d for d in range(2,isqrt(p)+1))

def parameters(n,b):
    L=1 << (2*n-1).bit_length()
    bound=n*((1<<b)-1)**2
    step=1 << max(L.bit_length()-1,bound.bit_length())
    p=step+1
    while not isprime(p): p+=step
    for g in range(2,p):
        w=pow(g,(p-1)//L,p)
        if pow(w,L//2,p)==p-1: return L,p,w
    raise AssertionError('root must exist')


def public_spectrum(value,count,chunk,length,prime,root):
    mask=(1<<chunk)-1
    digits=[(value>>(i*chunk))&mask for i in range(count)]
    spectrum=[]
    for j in range(length):
        point=pow(root,j,prime)
        residue=0
        for digit in reversed(digits):
            residue=(residue*point+digit)%prime
        spectrum.append(residue)
    return spectrum


class Fast(Builder):
    def smallmul(self,a,b):
        n=max(len(a),len(b));z=[None]*(2*n)
        for i,y in enumerate(b):z=self.add(z,[None]*i+[self.land(x,y) for x in a],2*n)
        return z
    def reduce(self,z,p):
        k=p.bit_length();v=(1<<(2*k))//p
        q=self.smallmul(z,self.const(v,v.bit_length()))[2*k:]
        rem=self.sub(z,self.smallmul(q,self.const(p,k)),k+1)
        diff=self.sub(rem,self.const(p,k),k+2)
        return self.select(diff[-1],diff[:k],rem[:k])
    def modmul(self,a,b,p):return self.reduce(self.smallmul(a,b),p)
    def scale(self,a,constant,p):
        if constant==0:return [None]*p.bit_length()
        if constant==1:return a
        return self.modmul(a,self.const(constant,p.bit_length()),p)
    def modadd(self,a,b,p):
        k=p.bit_length();z=self.add(a,b,k+1);d=self.sub(z,self.const(p,k),k+2)
        return self.select(d[-1],d[:k],z[:k])
    def modsub(self,a,b,p):
        k=p.bit_length();z=self.sub(self.add(a,self.const(p,k),k+1),b,k+1)
        d=self.sub(z,self.const(p,k),k+2)
        return self.select(d[-1],d[:k],z[:k])
    def fft(self,A,p,w):
        L=len(A);bits=L.bit_length()-1;k=p.bit_length()
        A=[A[int(f'{i:0{bits}b}'[::-1],2)] for i in range(L)]
        h=2
        while h<=L:
            for i in range(0,L,h):
                for j in range(h//2):
                    u=A[i+j];v=self.modmul(A[i+j+h//2],self.const(pow(w,j*L//h,p),k),p)
                    A[i+j]=self.modadd(u,v,p);A[i+j+h//2]=self.modsub(u,v,p)
            h*=2
        return A
    def convolution(self,a,b,chunk):
        n=max(len(a),len(b));L,p,w=parameters(n,chunk);k=p.bit_length()
        def pad(a):return [x+[None]*(k-len(x)) for x in a]+[[None]*k for _ in range(L-len(a))]
        A=self.fft(pad(a),p,w);B=self.fft(pad(b),p,w)
        return self.inverse_convolution(A,B,p,w,2*n-1)
    def inverse_convolution(self,A,B,p,w,count):
        L=len(A);k=p.bit_length()
        C=self.fft([self.modmul(x,y,p) for x,y in zip(A,B)],p,pow(w,-1,p))
        inv=self.const(pow(L,-1,p),k)
        return [self.modmul(c,inv,p) for c in C[:count]]
    def carry_product(self,coeff,chunk,n):
        k=len(coeff[0]);carry=[None]*(k+1);out=[]
        for c in coeff+[[None]*k]:
            z=self.add(c,carry,k+1);out.extend(z[:chunk]);carry=z[chunk:]+[None]*chunk
        return out[:2*n]

    def mul(self,a,b):
        n=max(len(a),len(b))
        if n<=0:return []
        chunk=n.bit_length()
        def split(a):return [list(a[i:i+chunk]) for i in range(0,len(a),chunk)]
        return self.carry_product(self.convolution(split(a),split(b),chunk),chunk,n)

    def constant_mul(self,a,value,width):
        return self.mul(a,self.const(value,width))


class PreparedFast(Fast):
    """Specialize the public side of each large convolution before synthesis."""

    def smallmul(self,a,b):
        if max(len(a),len(b)) < 192:
            return super().smallmul(a,b)
        return self.karatsuba(a,b)

    def constant_mul(self,a,value,width):
        n=max(len(a),width)
        if not value:
            return [None]*(2*n)
        if value==1:
            return list(a)+[None]*(2*n-len(a))
        chunk=n.bit_length()
        digits=(n+chunk-1)//chunk
        L,p,w=parameters(digits,chunk)
        k=p.bit_length()
        A=[list(a[i:i+chunk]) for i in range(0,len(a),chunk)]
        A=[word+[None]*(k-len(word)) for word in A]+[[None]*k for _ in range(L-len(A))]
        spectrum=[self.const(word,k) for word in public_spectrum(value,digits,chunk,L,p,w)]
        coeff=self.inverse_convolution(self.fft(A,p,w),spectrum,p,w,2*digits-1)
        return self.carry_product(coeff,chunk,n)

def integer_plan(n):
    if n<1:raise ValueError('positive width required')
    b=Fast(4*n);z=b.mul(list(range(n)),list(range(n,2*n)))
    f=list(b.gates);b.copy(z,range(2*n,4*n));b.gates.extend(reversed(f))
    return b.width,b.gates

def accumulator(N,c,kind=Fast):
    n=N.bit_length();b=kind(2*n+1);x=list(range(1,n+1));y=list(range(n+1,2*n+1))
    z=b.constant_mul(x,c,n);v=(1<<(2*n))//N
    q=b.constant_mul(z,v,v.bit_length())[2*n:]
    rem=b.sub(z,b.constant_mul(q,N,n),n+1);d=b.sub(rem,b.const(N,n),n+2)
    reduced=b.select(d[-1],d[:n],rem[:n]);active=b.land(0,b.sub(x,b.const(N,n),n+1)[-1]);answer=b.select(active,x,reduced)
    f=list(b.gates);b.copy(answer,y);b.gates.extend(reversed(f))
    return b.peak_width,b.gates

def modular_plan(N,c,kind=Fast):
    if N<2 or not 0<c<N or gcd(c,N)!=1:raise ValueError('unit required')
    n=N.bit_length();w,g=accumulator(N,c,kind);v,h=accumulator(N,pow(c,-1,N),kind)
    for a,b in zip(range(1,n+1),range(n+1,2*n+1)):g.extend([(a,b),(b,a),(a,b)])
    return max(w,v),g+h

def apply(width,gates,word):
    state=bytearray(width)
    for i in range(word.bit_length()):state[i]=(word>>i)&1
    for g in gates:
        if len(g)==1:state[g[0]]^=1
        elif len(g)==2:state[g[1]]^=state[g[0]]
        else:state[g[2]]^=state[g[0]]&state[g[1]]
    return state

def stats(plan):
    w,g=plan
    return resources(w,((['x','cx','ccx'][len(t)-1],*t) for t in g))

if __name__=='__main__':
    import argparse,json
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('N',type=int);p.add_argument('c',type=int)
    a=p.parse_args();print(json.dumps(stats(modular_plan(a.N,a.c)),indent=2))
