"""Exact controlled modular multiplication with reusable linear scratch."""

from math import gcd

from .circuit import Builder


def _xor_translation(N, delta, control, source, target, scratch):
    """XOR a controlled modular translation of a canonical source into target."""
    n = len(source)
    builder = Builder(scratch)
    total = builder.add(source, builder.const(delta, n), n + 1)
    difference = builder.sub(total, builder.const(N, n), n + 2)
    reduced = builder.select(difference[-1], difference[:n], total[:n])
    answer = builder.select(control, source, reduced)
    compute = list(builder.gates)
    builder.copy(answer, target)
    builder.gates.extend(reversed(compute))
    return builder.width, builder.gates


def _swap(a, b):
    return [gate for x, y in zip(a, b) for gate in ((x, y), (y, x), (x, y))]


def _accumulator(N, constant):
    n = N.bit_length()
    source = list(range(1, n + 1))
    target = list(range(n + 1, 2 * n + 1))
    residue = list(range(2 * n + 1, 3 * n + 1))
    spare = list(range(3 * n + 1, 4 * n + 1))
    active, select = 4 * n + 1, 4 * n + 2
    scratch = select + 1

    # Retain just the predicate that the control is on and the input is canonical.
    predicate = Builder(scratch)
    valid = predicate.sub(source, predicate.const(N, n), n + 1)[-1]
    prefix = predicate.gates + [(0, valid, active)] + list(reversed(predicate.gates))
    width = predicate.width
    core = []
    for i, bit in enumerate(source):
        delta = (constant << i) % N
        if delta == 0:
            continue
        flag = (active, bit, select)
        fw, forward = _xor_translation(N, delta, select, residue, spare, scratch)
        bw, backward = _xor_translation(N, -delta % N, select, residue, spare, scratch)
        width = max(width, fw, bw)
        core.extend([flag, *forward, *_swap(residue, spare), *backward, flag])

    copy = []
    for x, r, y in zip(source, residue, target):
        copy.extend([(x, y), (active, x, y), (active, r, y)])
    return width, prefix + core + copy + list(reversed(core)) + list(reversed(prefix))


def plan(N, constant):
    """Use the same wire layout as arithmetic.circuit.plan, with O(n) scratch."""
    if N < 2 or not 0 < constant < N or gcd(constant, N) != 1:
        raise ValueError("unit required")
    n = N.bit_length()
    if constant == 1:
        return 2 * n + 1, []
    width, gates = _accumulator(N, constant)
    inverse_width, inverse = _accumulator(N, pow(constant, -1, N))
    swap = _swap(range(1, n + 1), range(n + 1, 2 * n + 1))
    return max(width, inverse_width), gates + swap + inverse
