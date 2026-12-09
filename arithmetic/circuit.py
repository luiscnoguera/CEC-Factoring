"""Clean reversible Karatsuba/reciprocal synthesis in X, CX, CCX.
Bennett compilation uses O(n**log2(3)) scratch, not linear workspace.
"""
from math import gcd

class Builder:
    def __init__(self, n):
        self.width=n; self.gates=[]
    @property
    def peak_width(self):
        return self.width
    def fresh(self):
        w=self.width; self.width+=1; return w
    def emit(self,*gate):
        assert len(set(gate))==len(gate)
        self.gates.append(gate)
    def xor(self,a,b):
        if a is None:return b
        if b is None:return a
        if a==b:return None
        t=self.fresh();self.emit(a,t);self.emit(b,t);return t
    def land(self,a,b):
        if a is None or b is None:return None
        if a==b:return a
        t=self.fresh();self.emit(a,b,t);return t
    def inv(self,a):
        t=self.fresh();self.emit(t)
        if a is not None:self.emit(a,t)
        return t
    def const(self,x,n):
        return [self.inv(None) if (x>>i)&1 else None for i in range(n)]
    def add(self,a,b,n,carry=None):
        out=[]
        for i in range(n):
            x=a[i] if i<len(a) else None;y=b[i] if i<len(b) else None
            p=self.xor(x,y);out.append(self.xor(p,carry))
            carry=self.xor(self.land(x,y),self.land(p,carry))
        return out
    def sub(self,a,b,n):
        return self.add(a,[self.inv(b[i] if i<len(b) else None) for i in range(n)],n,self.inv(None))
    def mul(self,a,b):
        return self.karatsuba(a,b)
    def karatsuba(self,a,b):
        n=max(len(a),len(b));a=list(a)+[None]*(n-len(a));b=list(b)+[None]*(n-len(b))
        if n<=4:
            z=[None]*(2*n)
            for i,y in enumerate(b):
                z=self.add(z,[None]*i+[self.land(x,y) for x in a],2*n)
            return z
        k=(n+1)//2
        z0=self.karatsuba(a[:k],b[:k]);z2=self.karatsuba(a[k:],b[k:])
        z1=self.karatsuba(self.add(a[:k],a[k:],k+1),self.add(b[:k],b[k:],k+1))
        cross=self.sub(self.sub(z1,z0,len(z1)),z2,len(z1))
        return self.add(self.add(z0,[None]*k+cross,2*n),[None]*(2*k)+z2,2*n)
    def select(self,c,a,b):
        return [self.xor(x,self.land(c,self.xor(x,y))) for x,y in zip(a,b)]
    def copy(self,a,y):
        for x,t in zip(a,y):
            if x is not None:self.emit(x,t)

def _accumulator_parts(N,c):
    n=N.bit_length();x=list(range(1,n+1));y=list(range(n+1,2*n+1));b=Builder(2*n+1)
    z=b.mul(x,b.const(c,n));v=(1<<(2*n))//N
    q=b.mul(z,b.const(v,v.bit_length()))[2*n:]
    qN=b.mul(q,b.const(N,n));rem=b.sub(z,qN,n+1)
    diff=b.sub(rem,b.const(N,n),n+2)
    reduced=b.select(diff[-1],diff[:n],rem[:n])
    active=b.land(0,b.sub(x,b.const(N,n),n+1)[-1])
    answer=b.select(active,x,reduced)
    boundary=len(b.gates)
    b.copy(answer,y)
    return b.width,b.gates[:boundary],b.gates[boundary:]

def accumulator(N,c):
    """(ctl,x,y,0)->(ctl,x,y XOR f_ctl,c(x),0), all n-bit x,y."""
    width,compute,copy=_accumulator_parts(N,c)
    return width,compute+copy+list(reversed(compute))

def plan(N,c):
    """Qubit 0 control, 1..n work, n+1..2n clean output; rest scratch."""
    if N<2 or not 0<c<N or gcd(c,N)!=1:raise ValueError('unit required')
    n=N.bit_length();w,g=accumulator(N,c);v,h=accumulator(N,pow(c,-1,N))
    for a,b in zip(range(1,n+1),range(n+1,2*n+1)):g.extend([(a,b),(b,a),(a,b)])
    return max(w,v),g+h

def compile_masks(gates):
    return [(sum(1<<i for i in g[:-1]),1<<g[-1]) for g in gates]

def apply(masks,word):
    for mask,target in masks:
        if word&mask==mask:word^=target
    return word

def qiskit_circuit(N,c):
    """Logical gate circuit; transpile against a backend separately."""
    from qiskit import QuantumCircuit
    w,g=plan(N,c);qc=QuantumCircuit(w,name='controlled_modmul')
    for gate in g:
        if len(gate)==1:qc.x(*gate)
        elif len(gate)==2:qc.cx(*gate)
        else:qc.ccx(*gate)
    return qc

def clifford_t(gates):
    """Exact CCX expansion, including phases (not a relative-phase Toffoli)."""
    for g in gates:
        if len(g)==1:yield ('x',*g)
        elif len(g)==2:yield ('cx',*g)
        else:
            a,b,t=g
            yield from [('h',t),('cx',b,t),('tdg',t),('cx',a,t),('t',t),
                        ('cx',b,t),('tdg',t),('cx',a,t),('t',b),('t',t),
                        ('h',t),('cx',a,b),('t',a),('tdg',b),('cx',a,b)]


def paired_clifford_t(compute,copy):
    """Lower U, XOR-copy, U inverse using phase-paired relative Toffolis."""
    targets={gate[-1] for gate in copy}
    if (any(targets.intersection(gate) for gate in compute)
            or any(gate[:-1] and targets.intersection(gate[:-1]) for gate in copy)):
        raise ValueError("copy targets must be disjoint from computed wires and copy controls")

    def relative(gate):
        if len(gate)<3:
            return list(clifford_t([gate]))
        a,b,t=gate
        return [('h',t),('t',t),('cx',b,t),('tdg',t),('cx',a,t),
                ('t',t),('cx',b,t),('tdg',t),('h',t)]

    for gate in compute:
        yield from relative(gate)
    yield from clifford_t(copy)
    inverse={'t':'tdg','tdg':'t'}
    for gate in reversed(compute):
        for name,*wires in reversed(relative(gate)):
            yield (inverse.get(name,name),*wires)


def paired_plan(N,c):
    """Exact net Clifford+T plan applying phase pairing inside both accumulators."""
    if N<2 or not 0<c<N or gcd(c,N)!=1:
        raise ValueError('unit required')
    n=N.bit_length()
    w,compute,copy=_accumulator_parts(N,c)
    v,back,back_copy=_accumulator_parts(N,pow(c,-1,N))
    swap=[(a,b) for a,b in zip(range(1,n+1),range(n+1,2*n+1))]
    swaps=[('cx',x,y) for a,b in swap for x,y in ((a,b),(b,a),(a,b))]
    return max(w,v),[*paired_clifford_t(compute,copy),*swaps,*paired_clifford_t(back,back_copy)]

def resources(width,ops):
    from collections import Counter
    count=Counter();last=[0]*width
    for name,*qs in ops:
        count[name]+=1;d=1+max(last[i] for i in qs)
        for i in qs:last[i]=d
    return dict(width=width,gates=sum(count.values()),operations=dict(count),all_to_all_depth=max(last,default=0))

def main():
    import argparse,json
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('N',type=int);p.add_argument('c',type=int)
    p.add_argument('--compile',action='store_true',help='Qiskit translation to rz/sx/x/cx without device routing')
    a=p.parse_args();w,g=plan(a.N,a.c)
    out={'N':a.N,'constant':a.c,'logical':resources(w,((['x','cx','ccx'][len(t)-1],*t) for t in g)),
         'clifford_t':resources(w,clifford_t(g))}
    paired_width,paired_ops=paired_plan(a.N,a.c)
    out['paired_clifford_t']=resources(paired_width,paired_ops)
    if a.compile:
        from qiskit import transpile
        qc=transpile(qiskit_circuit(a.N,a.c),basis_gates=['rz','sx','x','cx'],optimization_level=0)
        out['unrouted_ibm_style_basis']=dict(width=qc.num_qubits,depth=qc.depth(),gates=qc.size(),operations=dict(qc.count_ops()))
    print(json.dumps(out,indent=2))

if __name__=='__main__':main()
