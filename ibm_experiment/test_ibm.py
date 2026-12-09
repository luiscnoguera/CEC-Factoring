import unittest
import tempfile
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock
import json
from arith import verify,verify_small
from ejecutar import circuit,layout,read_measurements,submit,decode

class OfflineTests(unittest.TestCase):
    def test_basis(self):
        self.assertEqual(verify(),81192)
        self.assertEqual(verify_small(),4096)
    def test_plans(self):
        for N,w,m,g in ((15,5,4,18),(10001,30,23,190181)):
            B,mm,ww,ctl,gs,method=layout(N,2,2,True,'auto')
            self.assertEqual((ww,mm,sum(map(len,gs))),(w,m,g))
    def test_bitstrings(self):
        pub=SimpleNamespace(data=SimpleNamespace(phase=SimpleNamespace(get_bitstrings=lambda:['1000','0001'])))
        self.assertEqual(read_measurements(pub,4),[8,1])
        self.assertTrue(decode(15,2,2,3,4,[8])['verified'])
    def test_dry_run_not_decoded(self):
        sampler=Mock();job=sampler.run.return_value;job.job_id.return_value='mock-job'
        pub=Mock();pub.metadata={'mock':True};job.result.return_value=[pub]
        with tempfile.TemporaryDirectory() as t:
            path=Path(t)/'out.json'
            data={'phase_bits':4}
            self.assertIsNone(submit(sampler,'isa',4,data,path,True))
            sampler.run.assert_called_once_with(['isa'],shots=4,dry_run=True)
            pub.data.phase.get_bitstrings.assert_not_called()
            saved=json.loads(path.read_text())
            self.assertFalse(saved['verified']);self.assertFalse(saved['physical_measurements'])
            self.assertIsNone(saved['factor_pair'])
    def test_truncated_readout(self):
        sampler = Mock()
        job = sampler.run.return_value
        job.job_id.return_value = 'mock-job'
        job.result.return_value = [SimpleNamespace(data=SimpleNamespace(
            phase=SimpleNamespace(get_bitstrings=lambda: ['0001'])))]
        with tempfile.TemporaryDirectory() as t:
            with self.assertRaisesRegex(ValueError, 'number of phase readouts'):
                submit(sampler, 'isa', 2, {'phase_bits': 4}, Path(t)/'out.json')

    def test_sdk_compile(self):
        from qiskit.providers.fake_provider import GenericBackendV2
        from qiskit.transpiler import generate_preset_pass_manager
        qc,B,m,w,method=circuit(15,2,2,True,'auto')
        self.assertEqual((qc.num_qubits,qc.num_clbits),(5,4))
        self.assertEqual(qc.count_ops()['measure'],4)
        self.assertEqual(qc.count_ops()['reset'],3)
        backend=GenericBackendV2(num_qubits=5,control_flow=True,seed=2026)
        isa=generate_preset_pass_manager(backend=backend,optimization_level=1,seed_transpiler=2026).run(qc)
        self.assertEqual(isa.cregs[0].name,'phase')
        from qiskit_ibm_runtime.executor_sampler import Sampler
        self.assertTrue(callable(Sampler.run))

if __name__=='__main__':unittest.main(verbosity=2)
