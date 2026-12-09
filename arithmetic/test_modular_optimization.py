"""Independent basis, inverse, phase and resource regressions."""
import unittest

from arithmetic import circuit, montgomery, narrow, ntt
from arithmetic.phase_plan import choose
from arithmetic.streamed_ntt import StreamedFast


class ModularOptimizationTests(unittest.TestCase):
    def check_plan(self, N, c, plan, inputs):
        width, gates = plan
        inverse = list(reversed(gates))
        for ctrl in (0, 1):
            for x in inputs:
                start = (x << 1) | ctrl
                y = c*x % N if ctrl and x < N else x
                state = ntt.apply(width, gates, start)
                self.assertEqual(int.from_bytes(self.pack(state), 'little'), (y << 1) | ctrl)
                state = ntt.apply(width, inverse, (y << 1) | ctrl)
                self.assertEqual(int.from_bytes(self.pack(state), 'little'), start)

    @staticmethod
    def pack(state):
        word = bytearray((len(state)+7)//8)
        for i, bit in enumerate(state):
            word[i//8] |= bit << (i % 8)
        return word

    def test_narrow_exact_action(self):
        for N, c in ((2, 1), (4, 3), (5, 2), (9, 8), (21, 4), (35, 11)):
            self.check_plan(N, c, narrow.plan(N, c), range(1 << N.bit_length()))
        self.assertLess(narrow.plan(1067, 2)[0], circuit.plan(1067, 2)[0] // 30)

    def test_montgomery_with_padded_and_nonunit_inputs(self):
        for N in (3, 5, 9, 15, 21, 33):
            for c in (2, N-1):
                self.check_plan(N, c, montgomery.plan(N, c), range(1 << N.bit_length()))
        with self.assertRaises(ValueError):
            montgomery.plan(10, 3)

    def test_constant_ntts(self):
        for N, c, inputs in ((3, 2, range(4)), (5, 3, (0, 2, 4, 5, 7))):
            base = ntt.modular_plan(N, c, ntt.Fast)
            prepared = ntt.modular_plan(N, c, ntt.PreparedFast)
            streamed = ntt.modular_plan(N, c, StreamedFast)
            self.assertLess(len(prepared[1]), len(base[1]))
            self.assertLess(streamed[0], prepared[0] // 5)
            self.check_plan(N, c, prepared, inputs)
            self.check_plan(N, c, streamed, inputs)

    def test_selector_limits(self):
        chosen, report = choose(35, 4, 10, limits={'width': 180})
        self.assertEqual(report['backend'], 'narrow')
        self.assertEqual(chosen.cost['sessions'], 1)
        self.assertGreater(report['generation_ns'], 0)
        chosen, _ = choose(35, 4, 10, limits={'width': 10})
        self.assertIsNone(chosen)
        chosen, report = choose(35, 4, 10, limits={'physical_runtime': 100})
        self.assertIsNone(chosen)
        chosen, report = choose(35, 4, 10)
        self.assertEqual(report['backend'], 'montgomery')
        self.assertEqual(set(report['frontier']), {'montgomery', 'narrow'})
