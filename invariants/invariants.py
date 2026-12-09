"""Exact interval and multiplicative-order invariants, classical reference only.

The block-product algorithm uses monic polynomial arithmetic over Z/NZ;
no assumption that this ring is a field. No quantum speedup is claimed.
"""
from math import gcd, isqrt, lcm
from fractions import Fraction


def trim(a):
    a = list(a)
    while a and a[-1] == 0:
        a.pop()
    return a


def mul(a, b, N):
    """Kronecker substitution: carry-free integer convolution modulo N."""
    if not a or not b:
        return []
    width = ((min(len(a), len(b)) * (N-1)**2).bit_length()+7)//8 or 1
    pack = lambda x: int.from_bytes(b''.join((v % N).to_bytes(width,'little') for v in x),'little')
    raw = (pack(a)*pack(b)).to_bytes(width*(len(a)+len(b)-1),'little')
    return trim([int.from_bytes(raw[i:i+width],'little') % N for i in range(0,len(raw),width)])


def inverse_series(f, k, N):
    """Inverse modulo x**k, for f[0]==1; Newton iteration over any ring."""
    assert k>=1 and f[0]==1
    g=[1]; m=1
    while m<k:
        m=min(2*m,k)
        h=mul(f[:m],g,N)[:m]
        h += [0]*(m-len(h))
        h=[(-v)%N for v in h]; h[0]=(h[0]+2)%N
        g=mul(g,h,N)[:m]
        g += [0]*(m-len(g))
    return g[:k]


def rem(f, g, N):
    """Remainder by a monic g; division uses no inverses of nonunits."""
    f=trim(f); g=trim(g)
    assert g and g[-1]==1
    if len(f)<len(g): return f
    k=len(f)-len(g)+1
    revq=mul(f[::-1][:k],inverse_series(g[::-1],k,N),N)[:k]
    revq += [0]*(k-len(revq))
    qg=mul(revq[::-1],g,N)
    qg += [0]*(len(f)-len(qg))
    r=[(x-y)%N for x,y in zip(f,qg)]
    assert not any(r[len(g)-1:])
    return trim(r[:len(g)-1])


def product_tree(points, N):
    """Tree of monic factors x-point; leaves preserve input order."""
    if len(points)==1: return ([(-points[0])%N,1],None,None)
    m=len(points)//2
    a=product_tree(points[:m],N); b=product_tree(points[m:],N)
    return (mul(a[0],b[0],N),a,b)


def evaluate(f, tree, N):
    g,a,b=tree
    r=rem(f,g,N)
    if a is None: return [r[0] if r else 0]
    return evaluate(r,a,N)+evaluate(r,b,N)


def interval_product(N,L,U):
    """Product over inclusive [L,U] mod N, via sqrt-length blocks."""
    if N<2 or L<1 or U<L-1: raise ValueError('invalid interval')
    D=U-L+1
    if D==0: return 1%N
    m=isqrt(D); k,tail=divmod(D,m)
    poly=product_tree(list(range(-1,-m-1,-1)),N)[0]
    points=[(L-1+j*m)%N for j in range(k)]
    values=evaluate(poly,product_tree(points,N),N)
    result=1
    for v in values: result=result*v%N
    for v in range(L+k*m,U+1): result=result*v%N
    return result


def interval_bit(N,L,U):
    return int(gcd(N,interval_product(N,L,U))>1)


def least_factor(N,known_composite=False):
    """Bisection on exact prefix nonunit predicate, not arbitrary divisor predicate."""
    if N<4: raise ValueError('N must be >=4')
    lo,hi=2,isqrt(N); trace=[]
    if not known_composite and not interval_bit(N,2,hi): return None,trace
    while lo<hi:
        mid=(lo+hi)//2; bit=interval_bit(N,2,mid)
        trace.append((mid,bit))
        if bit: hi=mid
        else: lo=mid+1
    return (lo if N%lo==0 else None),trace


def group_gcd(N,a,B):
    """LCM exponent reference; O(B) updates, not a polylog(B) method."""
    if N<2 or gcd(a,N)!=1 or B<1: raise ValueError('need a unit and B>=1')
    E=1
    for j in range(2,B+1): E=lcm(E,j)
    return gcd(pow(a,E,N)-1,N)


def first_group_event(N,a,B):
    """Find first nontrivial gcd event, not necessarily a proper divisor."""
    if group_gcd(N,a,B)==1: return None,[]
    lo,hi=1,B; trace=[]
    while lo<hi:
        mid=(lo+hi)//2; bit=int(group_gcd(N,a,mid)>1)
        trace.append((mid,bit))
        if bit:hi=mid
        else:lo=mid+1
    return (lo,group_gcd(N,a,lo)),trace


def trace_probability(N,u):
    """Analytical Hadamard-test probability for padded modular multiplication.
    Not a gate synthesis or a hardware execution."""
    if N<2 or gcd(N,u)!=1: raise ValueError('unit required')
    D=1<<N.bit_length()
    return Fraction(1,2)+Fraction(gcd(u-1,N)+D-N,2*D)


if __name__=='__main__':
    N=10001
    p,trace=least_factor(N,True)
    print('Prefix invariant:',trace,'factor pair:',(p,N//p))
    event,trace=first_group_event(N,2,16)
    print('Group invariant:',trace,'first event:',event)
    print('Counterexample base -1:',first_group_event(N,N-1,16)[0])
