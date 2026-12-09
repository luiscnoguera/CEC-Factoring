"""Toy bounded CEC demo: exact ideal or explicit IBM Quantum experiment."""
import argparse
import getpass
import hashlib
import json
import os
from math import isqrt
from pathlib import Path
from time import perf_counter
from fractions import Fraction

from cec_factor.factor import segments
from cec_factor.temporal import rank_bounds, wheel, W, fermat_segments
from cec_factor.quantum import Feature, circuit, qasm, ideal_segment
from cec_factor.ibm import majority


class Runner:
    def __init__(self, shots=101, max_jobs=40, max_segments=400, agreement='0.65', submit=None):
        if shots < 1 or max_jobs < 1 or max_segments < 1:
            raise ValueError('positive limits required')
        self.shots, self.max_jobs, self.max_segments = shots, max_jobs, max_segments
        self.agreement = Fraction(agreement)
        if not Fraction(1,2) <= self.agreement <= 1:
            raise ValueError('agreement must be between 1/2 and 1')
        self.submit, self.records = submit, []
        self.jobs = self.nsegments = 0

    def evaluate(self, group, label):
        group = tuple(group)
        if not group:
            raise ValueError('empty group')
        if self.jobs >= self.max_jobs or self.nsegments + len(group) > self.max_segments:
            return None
        programs = [qasm(circuit(s)) for s in group]
        start = perf_counter()
        self.jobs += 1
        self.nsegments += len(group)
        if self.submit is None:
            bits = [ideal_segment(s) for s in group]
            counts, job_id, native = None, None, None
        else:
            counts, job_id, native = self.submit(programs, self.shots)
            if len(counts) != len(group) or any(sum(c.values()) != self.shots for c in counts):
                raise RuntimeError('unexpected sampler result size')
            bits = [majority(c, self.agreement) for c in counts]
        self.records.append(dict(label=label, segments=len(group), bits=bits,
            counts=counts, job_id=job_id, native=native,
            abstract_gates=[len(circuit(s)) for s in group],
            qasm_sha256=[hashlib.sha256(p.encode()).hexdigest() for p in programs],
            elapsed_s=perf_counter()-start))
        return bits

    def controls(self):
        # Known no-mark and unique-mark predicates; exercise the same interference kernel.
        a = (Feature((0,0,0,0),1,'control-zero'),)
        b = (Feature((0,1,0,0),1,'control-one'),)
        return self.evaluate((a,b),'controls') == [0,1]


def decide(N, lo, hi, runner):
    """Half-open divisor interval. Return only 0,1,None and resource metadata."""
    direct = hi-lo
    route, first, last = 'direct', lo, hi
    if N % 2 and N >= 5:
        l,r = rank_bounds(N,lo,hi)
        if r-l < direct:
            route,first,last = 'fermat',l,r
    data = dict(interval=[lo,hi], route=route, candidates=last-first,
                direct_candidates=direct, blocks=0)
    unknown=False
    for i in range(first,last,4):
        j=min(i+4,last)
        ss = (segments(N,i,j) if route=='direct' else
              fermat_segments(N,[wheel(N%W).value(t) for t in range(i,j)]))
        data['blocks']+=1
        bits=runner.evaluate(ss,dict(interval=[lo,hi],route=route,block=[i,j]))
        if bits is None:
            return None,data
        if all(b==1 for b in bits):
            return 1,data
        if 0 not in bits:
            unknown=True
    return (None if unknown else 0),data


def locate(N, runner, known_composite=False):
    if not 4 <= N <= 20000:
        raise ValueError('demo accepts integers 4..20000 only')
    lo,hi=2,isqrt(N)+1
    trace=[]
    def ask(l,h):
        before=runner.nsegments
        b,d=decide(N,l,h,runner)
        trace.append(dict(d,bit=b,segments=runner.nsegments-before))
        return b
    def result(status,factors=None):
        return dict(N=N,status=status,factors=factors,trace=trace,
                    bisection_bound=(isqrt(N)-2).bit_length(),
                    composite_promise=known_composite)
    if not runner.controls():
        return result('inconclusive_controls')
    if not known_composite:
        bit=ask(lo,hi)
        if bit!=1:
            return result('no_factor_ideal' if bit==0 and runner.submit is None else 'inconclusive_or_statistical_negative')
    while hi-lo>1:
        mid=(lo+hi)//2
        bit=ask(lo,mid)
        if bit is None:return result('inconclusive')
        if bit:hi=mid
        else:lo=mid
    q,r=divmod(N,lo)  # only final recovery: target never prevalidated by trial division
    return result('verified_factor',[lo,q]) if not r and 1<lo<=q<N else result('inconclusive_verification')


def ibm_submit(backend_name, token, instance):
    from qiskit import qasm2
    from qiskit.transpiler.preset_passmanagers import generate_preset_pass_manager
    from qiskit_ibm_runtime import QiskitRuntimeService
    from qiskit_ibm_runtime.executor_sampler import Sampler as SamplerV2
    kwargs = {'channel':'ibm_quantum_platform','token':token} if token else {}
    if instance:kwargs['instance']=instance
    service=QiskitRuntimeService(**kwargs)
    backend=service.backend(backend_name) if backend_name else service.least_busy(operational=True,simulator=False,min_num_qubits=9)
    if backend.num_qubits<9 or getattr(backend.configuration(),'simulator',False):
        raise ValueError('a real backend with at least nine qubits is required')
    pm=generate_preset_pass_manager(backend=backend,optimization_level=1)
    sampler=SamplerV2(mode=backend)
    def submit(programs,shots):
        circuits=[pm.run(qasm2.loads(p)) for p in programs]
        native=[dict(depth=c.depth(),two_qubit_gates=sum(len(i.qubits)==2 for i in c.data)) for c in circuits]
        job=sampler.run(circuits,shots=shots)
        print('IBM job:',job.job_id(),flush=True)
        results=job.result()
        return [r.data.result.get_counts() for r in results],job.job_id(),native
    return submit,backend.name


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('N',type=int,nargs='?',default=10001)
    p.add_argument('--ibm',action='store_true');p.add_argument('--backend')
    p.add_argument('--saved-account',action='store_true',help='use previously configured IBM account')
    p.add_argument('--known-composite',action='store_true')
    p.add_argument('--shots',type=int,default=101);p.add_argument('--max-jobs',type=int,default=40)
    p.add_argument('--max-segments',type=int,default=400);p.add_argument('--agreement',default='0.65')
    p.add_argument('--output',type=Path,default=Path('demo_result.json'))
    a=p.parse_args()
    if not 4<=a.N<=20000:p.error('demo accepts integers 4..20000 only')
    runner=Runner(a.shots,a.max_jobs,a.max_segments,a.agreement)
    backend=None
    if a.ibm:
        token=None if a.saved_account else (os.getenv('IBM_QUANTUM_API_KEY') or getpass.getpass('IBM API key (hidden): '))
        if not token and not a.saved_account:p.error('API key required')
        try:
            runner.submit,backend=ibm_submit(a.backend,token,os.getenv('IBM_QUANTUM_INSTANCE'))
        except ImportError:
            p.error('install IBM dependencies: python -m pip install -r requirements-ibm.txt')
        except Exception as e:
            p.error('IBM connection failed: '+type(e).__name__+'. Check account, instance and backend.')
        finally:
            del token
        print(f'Backend {backend}. Budget: {a.max_jobs} jobs / {a.max_segments} circuits, {a.shots} shots per circuit.')
    start=perf_counter()
    try:
        out=locate(a.N,runner,a.known_composite)
    except Exception as e:
        # Keep completed experiment data without serializing credentials or exception payloads.
        out=dict(N=a.N,status='execution_error',error_type=type(e).__name__,factors=None)
    out.update(mode='ibm_hardware' if a.ibm else 'exact_ideal_simulator',backend=backend,
               circuits=runner.nsegments,groups=runner.jobs,hardware_job_attempts=runner.jobs if a.ibm else 0,
               hardware_shots_requested=runner.nsegments*a.shots if a.ibm else 0,
               hardware_shots_returned=sum(sum(c.values()) for rec in runner.records for c in (rec['counts'] or [])),
               requested_shots_per_circuit=a.shots,agreement=str(runner.agreement),
               elapsed_s=perf_counter()-start,records=runner.records)
    a.output.write_text(json.dumps(out,indent=2)+'\n',encoding='utf8')
    print(json.dumps({k:v for k,v in out.items() if k!='records'},indent=2))
    print('Full report:',a.output)
    return 1 if out['status']=='execution_error' else 0


if __name__=='__main__':
    raise SystemExit(main())
