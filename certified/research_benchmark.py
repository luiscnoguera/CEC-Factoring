"""Deterministic resource and acquisition controls for the modular pipeline."""

import argparse
import json
from fractions import Fraction

import numpy as np
from sympy import eye

from arithmetic import circuit, montgomery, narrow, ntt
from arithmetic.streamed_ntt import StreamedFast
from certified.fourier import distribution
from certified.observations import ObservationPool
from certified.quotient import CertifiedState
from recursive.general import split_composite
from recursive.orden import budgets, optimized_budgets


def relation_controls(N, trials, grid=64):
    """Run identical verification on ideal, corrupted, uniform and classical proposals."""
    p = distribution(N, [4, 9], grid).ravel()
    probabilities = p / p.sum()
    results = {}
    for mode in ('ideal', 'corrupt', 'uniform', 'classical'):
        splits = tested = accepted = readouts = 0
        for seed in range(trials):
            rng = np.random.default_rng(seed)
            state = CertifiedState(N, [2, 3])
            if mode == 'classical':
                seen = set()
                while len(seen) < 16 and state.factor is None:
                    z = tuple(map(int, rng.integers(-8, 9, size=2)))
                    if z == (0, 0):
                        continue
                    if next(x for x in z if x) < 0:
                        z = tuple(-x for x in z)
                    if z not in seen:
                        seen.add(z)
                        accepted += state.add(z)
                        tested += 1
            else:
                pool = ObservationPool(state, eye(2), grid, max_samples=8, max_proposals=16)
                for _ in range(2):
                    batch = []
                    for _ in range(4):
                        if mode == 'uniform' or (mode == 'corrupt' and rng.random() < 0.25):
                            row = rng.integers(grid, size=2)
                        else:
                            idx = rng.choice(p.size, p=probabilities)
                            row = np.unravel_index(idx, (grid, grid))
                        batch.append(row)
                    pool.add(batch)
                    readouts += len(batch)
                    new, good = pool.recover(cap=16)
                    tested += new
                    accepted += good
                    if state.factor:
                        break
            factor = state.factor
            if not factor:
                factor = state.compact()['factor']
            if factor:
                assert 1 < factor < N and N % factor == 0
                splits += 1
        results[mode] = dict(splits=splits, trials=trials, proposals=tested,
                             accepted=accepted, readouts=readouts)
    return results


def spectral_controls(N, trials):
    results = {}
    for mode in ('ideal', 'uniform', 'zero'):
        verified = sessions = phase_bits = 0
        for seed in range(trials):
            def noise(N, element, bits, rng):
                return int(rng.integers(1 << bits)) if mode == 'uniform' else 0

            f, trace = split_composite(N, seed=seed, sample=None if mode == 'ideal' else noise)
            if f is not None:
                assert 1 < f < N and N % f == 0
                verified += 1
            sessions += sum(row['bits'] > 0 for row in trace)
            phase_bits += sum(row['bits'] for row in trace)
        results[mode] = dict(verified=verified, trials=trials, sessions=sessions, phase_bits=phase_bits)
    return results


def benchmark(trials):
    arithmetic = {}
    for N in (3, 5, 35, 1067, 10001):
        for label, planner in (('karatsuba', circuit.plan), ('narrow', narrow.plan),
                               ('montgomery', montgomery.plan)):
            arithmetic[f'{N}/{label}'] = ntt.stats(planner(N, 2))
        if N <= 5:
            for kind in (ntt.Fast, ntt.PreparedFast, StreamedFast):
                arithmetic[f'{N}/{kind.__name__}'] = ntt.stats(ntt.modular_plan(N, 2, kind))
    width, gates = circuit.plan(35, 2)
    exact = circuit.resources(width, circuit.clifford_t(gates))
    width, gates = circuit.paired_plan(35, 2)
    paired = circuit.resources(width, gates)
    return {
        'arithmetic': arithmetic,
        'clifford_t_35': {'exact': exact, 'paired': paired},
        'relation_controls': {N: relation_controls(N, trials) for N in (35, 77, 143, 1067)},
        'spectral_controls': {N: spectral_controls(N, trials) for N in (35, 385, 1067)},
        'general_acquisition_budget_at_delta_0.1': {
            'legacy': budgets(Fraction(1, 20)),
            'optimized': optimized_budgets(Fraction(1, 20)),
        },
    }


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--trials', type=int, default=30)
    args = parser.parse_args()
    if args.trials < 1:
        parser.error('supply a positive trial count')
    print(json.dumps(benchmark(args.trials), indent=2))
