"""Seeded measurement controls for the order-only NumPy reference."""
from collections import Counter

import numpy as np

if __package__:
    from .orden import phase, solve_order
else:
    from orden import phase, solve_order


def flipped(N, element, bits, rng):
    # Flips after the completed shot. Feedback within the shot is ideal.
    state = np.zeros(N, dtype=np.complex128)
    state[1] = 1
    y, _ = phase(N, element, bits, state, rng)
    for bit in range(bits):
        if rng.random() < 0.03:
            y ^= 1 << bit
    return y


if __name__ == '__main__':
    N = 31877
    for label, sampler in [('ideal', None), ('readout_3pct', flipped),
                           ('uniform', lambda n, u, m, rng: int(rng.integers(1 << m))),
                           ('zero', lambda *args: 0)]:
        outcomes = Counter()
        phases = []
        for seed in range(32):
            f, trace = solve_order(N, seed, sample=sampler)
            if f:
                assert 1 < f[0] <= f[1] < N and f[0]*f[1] == N
            outcomes[trace[-1]['source'] if f and trace else 'inconclusive'] += 1
            phases.append(sum(row['source'] == 'order_phase' for row in trace))
        print(label, dict(outcomes), 'phase_shots', sum(phases), 'max', max(phases))
