import unittest
from math import isqrt
from unittest.mock import patch,MagicMock
import sys,types
from demo.run import Runner,decide,locate,ibm_submit
from cec_factor.quantum import ideal_segment


class DemoTests(unittest.TestCase):
    def test_full_range(self):
        for n in (4,9,15,97,9991,9997,10000,10001,10007,10403,19999):
            r=Runner(max_jobs=1000,max_segments=10000)
            out=locate(n,r)
            exists=any(n%d==0 for d in range(2,isqrt(n)+1))
            self.assertEqual(out['status'],'verified_factor' if exists else 'no_factor_ideal')
            if exists:
                a,b=out['factors'];self.assertEqual(a*b,n)
                self.assertLessEqual(len(out['trace']),out['bisection_bound']+1)
        print('11 full-domain controls, including primes and even composites')

    def test_intervals(self):
        count=0
        for n in range(4,80):
            runner=Runner(max_jobs=100000,max_segments=1000000)
            for lo in range(2,isqrt(n)+2):
                for hi in range(lo,isqrt(n)+2):
                    bit,d=decide(n,lo,hi,runner)
                    self.assertEqual(bit,int(any(n%k==0 for k in range(lo,hi))))
                    self.assertLessEqual(d['candidates'],hi-lo)
                    count+=1
        print('Exact adaptive interval comparisons:',count)

    def test_default(self):
        r=Runner();out=locate(10001,r,True)
        self.assertEqual(out['factors'],[73,137])
        self.assertEqual([x['bit'] for x in out['trace']],[0,1,0,0,0,1,0])
        self.assertEqual((r.nsegments,r.jobs),(28,4))
        self.assertTrue(all(len(h)==64 for rec in r.records for h in rec['qasm_sha256']))

    def test_unknown_and_budget(self):
        self.assertEqual(locate(10001,Runner(max_jobs=1),True)['status'],'inconclusive')
        self.assertEqual(locate(10001,Runner(max_segments=1),True)['status'],'inconclusive_controls')
        def tie(programs,shots):return ([{'0':50,'1':50}]*len(programs),'mock',[])
        self.assertEqual(locate(10001,Runner(shots=100,submit=tie),True)['status'],'inconclusive_controls')
        # Even if a noisy decision points to a wrong candidate, never report a false factor.
        r=Runner();self.assertEqual(locate(10007,r,True)['status'],'inconclusive_verification')

    def test_ibm_adapter_mock(self):
        q=types.ModuleType('qiskit');q.qasm2=types.SimpleNamespace(loads=MagicMock(return_value='parsed'))
        tr=types.ModuleType('qiskit.transpiler');pm=types.ModuleType('qiskit.transpiler.preset_passmanagers')
        isa=MagicMock();isa.depth.return_value=42;isa.data=[]
        manager=MagicMock();manager.run.return_value=isa;pm.generate_preset_pass_manager=MagicMock(return_value=manager)
        rt=types.ModuleType('qiskit_ibm_runtime');ex=types.ModuleType('qiskit_ibm_runtime.executor_sampler')
        backend=MagicMock();backend.name='mock_backend';backend.num_qubits=127;backend.configuration.return_value.simulator=False
        service=MagicMock();service.least_busy.return_value=backend;rt.QiskitRuntimeService=MagicMock(return_value=service)
        sampler=MagicMock();ex.Sampler=MagicMock(return_value=sampler)
        job=MagicMock();job.job_id.return_value='mock-job';job.result.return_value=[types.SimpleNamespace(data=types.SimpleNamespace(result=types.SimpleNamespace(get_counts=lambda:{'0':101}))) for _ in range(2)]
        sampler.run.return_value=job
        with patch.dict(sys.modules,{'qiskit':q,'qiskit.transpiler':tr,'qiskit.transpiler.preset_passmanagers':pm,'qiskit_ibm_runtime':rt,'qiskit_ibm_runtime.executor_sampler':ex}):
            submit,name=ibm_submit(None,'mock-token','mock-instance')
            counts,jid,native=submit(['dummy1','dummy2'],101)
            self.assertEqual(name,'mock_backend');self.assertEqual(jid,'mock-job')
            self.assertEqual(counts,[{'0':101}]*2);self.assertEqual(native[0]['depth'],42)
            sampler.run.assert_called_once_with([isa,isa],shots=101)
            rt.QiskitRuntimeService.assert_called_once_with(channel='ibm_quantum_platform',token='mock-token',instance='mock-instance')

if __name__=='__main__':unittest.main(verbosity=2)
