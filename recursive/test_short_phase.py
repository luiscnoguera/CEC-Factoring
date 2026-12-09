import unittest
import numpy as np
from short_phase import phase_plan, decode, sample_batch, recover_order


class ShortTests(unittest.TestCase):
    def test_primitive_and_ambiguous(self):
        for r in (3, 8, 21, 91, 127):
            Q = 1 << phase_plan(r)[0]
            ys = [(Q*j+r//2)//r for j in (1,2,0)]
            self.assertEqual(decode(r,ys),r)
            self.assertEqual(decode(r,[0,0,0]),1)
        self.assertLess(phase_plan(2**128)[0],256)

    def test_independent_statevectors(self):
        rng = np.random.default_rng(19)
        results = [sample_batch(35,2,34,rng)[0] for _ in range(8)]
        self.assertGreaterEqual(results.count(12), 4)
        for q in results:
            if q and pow(2,q,35)==1:
                self.assertEqual(q%12,0)

    def test_no_aliases_give_exactly_uniform_output(self):
        # The mixture over all eigenindices is independent of the order here.
        Q = 8
        for r in (8, 9, 12, 18):
            times = np.arange(Q)
            probs = [np.mean([abs(np.mean(np.exp(2j*np.pi*times*(j/r-y/Q))))**2
                              for j in range(r)]) for y in range(Q)]
            np.testing.assert_allclose(probs, np.full(Q, 1/Q), atol=1e-13)
        self.assertEqual(recover_order(35,2,34,np.random.default_rng(19),batches=5),12)

    def test_faulty_multiple_is_not_an_order_certificate(self):
        B = 24
        Q = 1 << phase_plan(B)[0]
        ys = [(Q*j+12)//24 for j in (1,2,3)]
        self.assertEqual(decode(B,ys),24)
        self.assertEqual(pow(2,24,35),1)
        self.assertEqual(pow(2,12,35),1)
