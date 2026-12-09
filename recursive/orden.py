"""Order-denominator variant for promised balanced, distinct odd semiprimes."""
import argparse
import json
from fractions import Fraction
from math import gcd

import numpy as np

if __package__:
    from .congruencias import decode_first, domain, phase, rank_count, verify_coordinate
else:
    from congruencias import decode_first, domain, phase, rank_count, verify_coordinate


def uniform_base(N, rng):
    """Preserve small seeded runs and sample arbitrary-size integers exactly."""
    if N < 1 << 63:
        return int(rng.integers(1, N))
    bits = N.bit_length()
    while True:
        value = int.from_bytes(rng.bytes((bits + 7) // 8), 'big') & ((1 << bits) - 1)
        if 0 < value < N:
            return value


def budgets(delta):
    """Conservative pathwise cap and common padding, using exact rationals."""
    delta = Fraction(delta)
    if not 0 < delta < 1:
        raise ValueError("delta must lie strictly between zero and one")
    sessions = 2
    miss = Fraction(4)
    while miss > delta / 2:
        miss *= Fraction(3, 4)
        sessions += 1
    padding = 2
    while Fraction(sessions, 2 * ((1 << (padding - 1)) - 1)) > delta / 2:
        padding += 1
    return sessions, padding


def saturation_tail(sessions):
    if sessions < 2:
        raise ValueError("at least two draws required for a convergent tail bound")
    k = sessions
    return (Fraction(3, 4)**k + Fraction(5, 9)**k
            + Fraction(2, 5)**k * (1 + Fraction(5, 2*(k-1))))


def optimized_budgets(delta):
    """Use separate bounds for the two largest prime failure rates."""
    delta = Fraction(delta)
    if not 0 < delta < 1:
        raise ValueError("delta must lie strictly between zero and one")
    sessions = 2
    while saturation_tail(sessions) > delta / 2:
        sessions += 1
    padding = 2
    while Fraction(sessions, 2 * ((1 << (padding - 1)) - 1)) > delta / 2:
        padding += 1
    return sessions, padding


def plan(N, lower, count, modulus):
    common = gcd(2 * modulus, N - 1)
    stride = modulus * common
    residue = ((N + 1) // 2 - lower) % stride
    remaining = rank_count(residue, stride, count)
    order_bound = (N + 1 - 2 * (lower + residue)) // (2 * stride)
    return residue, remaining, order_bound


def solve_order(N, seed=2026, delta=Fraction(1, 10), sample=None):
    lower, upper = domain(N)
    count = upper - lower + 1
    sessions, padding = budgets(delta)
    rng = np.random.default_rng(seed)
    trace = []
    modulus = 1
    while True:
        residue, remaining, bound = plan(N, lower, count, modulus)
        if remaining <= 1:
            factors = verify_coordinate(N, lower + residue) if remaining else None
            if factors:
                return factors, trace
            if modulus == 1:
                return None, trace
            modulus = 1
            continue
        if len(trace) >= sessions:
            return None, trace
        base = uniform_base(N, rng)
        factor = gcd(base, N)
        if factor > 1:
            trace.append(dict(source="classical_gcd", base=base))
            return tuple(sorted((factor, N // factor))), trace
        bits = max(1, (bound * bound - 1).bit_length() + padding)
        element = pow(base, 2 * modulus, N)
        if sample is None:
            state = np.zeros(N, dtype=np.complex128)
            state[1] = 1
            y, _ = phase(N, element, bits, state, rng)
        else:
            y = sample(N, element, bits, rng)
        if not isinstance(y, (int, np.integer)) or not 0 <= y < 1 << bits:
            raise ValueError("invalid phase measurement")
        _, denominator = decode_first(int(y), bits, bound)
        modulus *= denominator
        trace.append(dict(source="order_phase", base=base, bits=bits, measurement=int(y),
                          denominator=denominator, modulus=modulus, candidates_before=remaining))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("N", type=int)
    parser.add_argument("--seed", type=int, default=2026)
    parser.add_argument("--delta", type=Fraction, default=Fraction(1, 10))
    args = parser.parse_args()
    if args.N > 100000:
        parser.error("statevector simulation limited to N <= 100000")
    factors, trace = solve_order(args.N, args.seed, args.delta)
    print(json.dumps(dict(factors=factors, trace=trace), indent=2))
