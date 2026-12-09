"""Nine-qubit exact ideal CRT segments; no final-solution table is synthesized."""
from dataclasses import dataclass
from math import isqrt
from collections import defaultdict
from fractions import Fraction

QUBITS=9
PRED=8
I=(0,1)
WORK=(6,7)

@dataclass(frozen=True)
class Feature:
    bits: tuple
    target: int
    name: str


def prime_stream():
    yield 2
    ps=[2]; n=3
    while True:
        if all(n%p for p in ps if p<=isqrt(n)):
            ps.append(n);yield n
        n+=2


def anchors(fs):
    """Greedy partition refinement: at most 3 binary coordinates for 4 distinct words."""
    chosen=[]; keys=[()]*4
    while len(set(keys))<4:
        f=next(f for f in fs if len({keys[i]+(f.bits[i],) for i in range(4)})>len(set(keys)))
        chosen.append(f);keys=[keys[i]+(f.bits[i],) for i in range(4)]
    assert len(chosen)<=3
    return tuple(chosen)


def mcx(controls,t):
    cs=tuple(controls)
    if not cs:return [('x',t)]
    if len(cs)==1:return [('cx',cs[0],t)]
    if len(cs)==2:return [('ccx',*cs,t)]
    assert 3<=len(cs)<=4
    chain=[('ccx',cs[0],cs[1],WORK[0])]
    if len(cs)==4:chain.append(('ccx',WORK[0],cs[2],WORK[1]))
    return chain+[('ccx',WORK[len(cs)-3],cs[-1],t)]+chain[::-1]


def load(f,t):
    """Reversible two-input Boolean ANF of one local equality bit."""
    a,b,c,d=(x ^ (1-f.target) for x in f.bits)
    gs=[]
    if a:gs.append(('x',t))
    if a^b:gs.append(('cx',0,t))
    if a^c:gs.append(('cx',1,t))
    if a^b^c^d:gs.append(('ccx',0,1,t))
    return gs


def oracle(seg):
    assert 1<=len(seg)<=4
    flags=tuple(range(2,2+len(seg)))
    prep=[]
    for f,t in zip(seg,flags):
        prep+=load(f,t)
    return prep+mcx(flags,PRED)+prep[::-1]


def circuit(seg):
    U=oracle(seg); H=[('h',0),('h',1)]
    # H X CZ X H = reflection about uniform, up to global phase.
    D=H+[('x',0),('x',1),('h',1),('cx',0,1),('h',1),('x',0),('x',1)]+H
    return H+U+[('z',PRED)]+U+D+U


def apply_basis(gs,state):
    for op,*r in gs:
        if op=='x': state^=1<<r[0]
        elif op in ('cx','ccx'):
            if all(state&(1<<c) for c in r[:-1]):state^=1<<r[-1]
        else:raise ValueError(op)
    return state


def exact_probability(gs):
    """Sparse exact simulator for H/Z/X/CX/CCX. No floating rotations."""
    s={0:1}; hs=0
    for op,*r in gs:
        if op=='h':
            hs+=1;out=defaultdict(int);mask=1<<r[0]
            for j,a in s.items():
                out[j&~mask]+=a;out[j|mask]+=a if not j&mask else -a
            s={j:a for j,a in out.items() if a}
        elif op=='z':s={j:(-a if j&(1<<r[0]) else a) for j,a in s.items()}
        else:s={apply_basis([(op,*r)],j):a for j,a in s.items()}
    assert sum(a*a for a in s.values())==1<<hs
    return Fraction(sum(a*a for j,a in s.items() if j&(1<<PRED)),1<<hs)


def qasm(gs,copies=1):
    if copies<1:raise ValueError('copies must be positive')
    out=['OPENQASM 2.0;','include "qelib1.inc";',f'qreg q[{QUBITS+copies-1}];',f'creg result[{copies}];']
    out += [op+' '+','.join(f'q[{r}]' for r in rs)+';' for op,*rs in gs]
    out += [f'cx q[{PRED}],q[{QUBITS+i}];' for i in range(copies-1)]
    out += [f'measure q[{PRED}] -> result[0];']+[f'measure q[{QUBITS+i}] -> result[{i+1}];' for i in range(copies-1)]
    return '\n'.join(out)+'\n'


def ideal_segment(seg):
    p=exact_probability(circuit(seg))
    if p not in (0,1):raise ArithmeticError('non-deterministic ideal segment')
    return int(p)
