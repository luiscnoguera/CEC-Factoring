"""Optional IBM Quantum adapter. No credentials in source; no automatic jobs."""
import os
from fractions import Fraction
from .quantum import qasm,circuit,ideal_segment


def majority(counts, agreement=Fraction(1,2)):
    agreement=Fraction(agreement)
    if not Fraction(1,2)<=agreement<=1:raise ValueError('invalid agreement')
    if any(k not in ('0','1') or type(v) is not int or v<0 for k,v in counts.items()):raise ValueError('invalid counts')
    a,b=counts.get('0',0),counts.get('1',0);n=a+b
    if not n:raise ValueError('empty counts')
    return None if a==b or Fraction(max(a,b),n)<agreement else int(b>a)


class IBM:
    def __init__(self,backend=None,shots=100,max_jobs=20,agreement=Fraction(1,2)):
        if shots<1 or max_jobs<1:raise ValueError('positive limits required')
        from qiskit_ibm_runtime import QiskitRuntimeService
        from qiskit_ibm_runtime.executor_sampler import Sampler as SamplerV2
        from qiskit.transpiler.preset_passmanagers import generate_preset_pass_manager
        token=os.environ.get('IBM_QUANTUM_API_KEY')
        kwargs={'channel':'ibm_quantum_platform','token':token} if token else {}
        instance=os.environ.get('IBM_QUANTUM_INSTANCE')
        if instance:kwargs['instance']=instance
        self.service=QiskitRuntimeService(**kwargs)
        self.backend=self.service.backend(backend) if backend else self.service.least_busy(operational=True,simulator=False,min_num_qubits=9)
        self.pm=generate_preset_pass_manager(backend=self.backend,optimization_level=2)
        self.sampler=SamplerV2(mode=self.backend)
        self.shots,self.max_jobs,self.agreement=shots,max_jobs,Fraction(agreement)
        self.jobs=[]

    def __call__(self,seg):
        if len(self.jobs)>=self.max_jobs:return None
        from qiskit import qasm2
        qc=qasm2.loads(qasm(circuit(seg)))
        isa=self.pm.run(qc)
        job=self.sampler.run([isa],shots=self.shots)
        self.jobs.append(job.job_id())
        counts=job.result()[0].data.result.get_counts()
        if sum(counts.values())!=self.shots:raise RuntimeError('unexpected number of readouts')
        return majority(counts,self.agreement)
