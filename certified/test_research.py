from fractions import Fraction
from random import Random
from unittest import TestCase
from unittest.mock import patch

import numpy as np
from sympy import Matrix, eye, zeros
from sympy.matrices.normalforms import hermite_normal_form, smith_normal_decomp

from certified.controller import planned_split
from certified.fourier import _fiber_distribution, distribution
from certified.hermite import insert_column
from certified.observations import ObservationPool
from certified.quotient import CertifiedState
from recursive.general import split_composite
from recursive.orden import budgets, optimized_budgets, saturation_tail
from cec_factor.phase_feedback import feedback_word, retention


class ResearchTests(TestCase):
    def test_incremental_exact_hnf(self):
        rng = Random(29)
        for d in range(1, 8):
            for _ in range(25):
                H = zeros(d, 0)
                for _ in range(8):
                    z = Matrix([rng.randrange(-100, 100) for _ in range(d)])
                    expected = hermite_normal_form(H.row_join(z))
                    H = insert_column(H, z)
                    self.assertEqual(H, expected)
                self.assertIs(insert_column(H, H * Matrix([1]*H.cols)), H)

    def test_cached_smith_and_iterables(self):
        st = CertifiedState(1067, iter([2, 3, 5]))
        st.add([210, 210, 0])
        with patch('certified.quotient.smith_normal_decomp', wraps=smith_normal_decomp) as smith:
            st.compact(primes=iter([2, 3, 5]))
            self.assertEqual(st.M, 30)
            st.add([420, 420, 0])
            st.compact()
            st.compressed_view()
            self.assertEqual(smith.call_count, 1)
            st.tighten()
            st.compressed_view()
            self.assertEqual(smith.call_count, 2)
        st.extend(iter([7]))
        self.assertEqual(st.H.rows, 4)

    def test_exact_fourier_law_and_nonidentifiability(self):
        for N, bases, Q in ((35, [4, 9], 5), (77, [4, 9], 16), (35, [4, 9, 11], 4)):
            np.testing.assert_allclose(distribution(N, bases, Q),
                                       _fiber_distribution(N, bases, Q), atol=2e-15)
        for unit in (2, 4):
            np.testing.assert_array_equal(distribution(35, [unit], 4), [0.25]*4)
        self.assertFalse(np.allclose(distribution(35, [4], 8), [0.125]*8))

    def test_recycled_grid_matches_exact_joint_law(self):
        N, Q, bases = 35, 8, (4, 9)
        start = np.zeros(N, dtype=complex)
        start[1] = 1
        all_axes = {(): start}
        indices = np.arange(N)
        for element in bases:
            # Unnormalized post-measurement states retain their joint probabilities.
            words = {(prior, 0): state for prior, state in all_axes.items()}
            for bit in range(3):
                rotate = pow(element, 1 << (2 - bit), N)
                next_words = {}
                for (prior, y), state in words.items():
                    rotated = np.empty_like(state)
                    rotated[indices * rotate % N] = state
                    rotated *= np.exp(-2j * np.pi * y / (1 << (bit+1)))
                    next_words[prior, y] = (state + rotated) / 2
                    next_words[prior, y | (1 << bit)] = (state - rotated) / 2
                words = next_words
            all_axes = {(*prior, y): state for (prior, y), state in words.items()}
        measured = np.zeros((Q, Q))
        for position, state in all_axes.items():
            measured[position] = np.vdot(state, state).real
        np.testing.assert_allclose(measured, distribution(N, bases, Q), atol=2e-15)

    def test_retained_evidence_and_corruption_are_bounded(self):
        st = CertifiedState(91, [16])
        pool = ObservationPool(st, eye(1), 16, max_samples=4, max_proposals=3)
        with patch('certified.observations.proposals', return_value=[(1,), (3,)]) as propose:
            pool.add([(5,), (11,)])
            self.assertEqual(pool.recover(), (2, 1))
            before = st.H
            pool.add([(0,), (15,)])  # adversarial or uniform observations
            self.assertEqual(pool.recover(), (0, 0))
            self.assertEqual(st.H, before)
            self.assertEqual(propose.call_args.args[0], [(5,), (11,), (0,), (15,)])
            with self.assertRaises(ValueError):
                pool.add([(3,)])
        st.compact()
        self.assertEqual(st.M, 3)

    def test_planned_adaptive_controller(self):
        result, stats = planned_split(35, seed=2, limits={'width': 200})
        self.assertEqual(35 % result, 0)
        self.assertEqual(stats['sessions'], 1)
        self.assertEqual(stats['plans'][0]['backend'], 'narrow')
        self.assertLessEqual(stats['width'], 200)
        result, stats = planned_split(35, seed=2, limits={'width': 100})
        self.assertIsNone(result)
        self.assertEqual(stats['status'], 'constraints_infeasible')
        self.assertEqual(stats['sessions'], 0)

    def test_general_and_adversarial_readouts(self):
        for N in (35, 8051, 1067, 385, 315, 81, 84):
            f, _ = split_composite(N, seed=2026, fourier_error=Fraction(1, 100))
            self.assertTrue(1 < f < N and N % f == 0)
            for source in (lambda N, a, b, rng: (1 << b) - 1,
                           lambda N, a, b, rng: int(rng.integers(1 << b))):
                f, trace = split_composite(N, seed=2026, sample=source)
                self.assertTrue(f is None or (1 < f < N and N % f == 0))
                for shot in trace:
                    if shot['bits']:
                        self.assertIn('measurement', shot)

    def test_tighter_exact_budgets(self):
        for delta in (Fraction(1, 2), Fraction(1, 10), Fraction(1, 20), Fraction(1, 10**8)):
            k, t = optimized_budgets(delta)
            self.assertLess(k, budgets(delta)[0])
            self.assertLessEqual(saturation_tail(k), delta/2)
            self.assertGreater(saturation_tail(k-1), delta/2)
            self.assertLessEqual(Fraction(k, 2*((1 << (t-1))-1)), delta/2)

    def test_truncation_angle_bound(self):
        bits, error = 120, Fraction(1, 100)
        keep = retention(bits, error)
        self.assertLess(keep, bits - 1)
        self.assertLessEqual(Fraction(4*bits, 1 << keep), error)
        for h in range(bits):
            y = (1 << h) - 1
            self.assertLessEqual(y - feedback_word(y, h, keep), (1 << max(0, h-keep))-1)
