"""Exact Montgomery reduction for a public multiplier and an odd modulus."""

from math import gcd

from .circuit import Builder
from .narrow import _swap


def low_product(builder, word, constant, n):
    """Low n bits, omitting partial products that are multiples of 2**n."""
    if n > 32:
        return builder.mul(word[:n], builder.const(constant, n))[:n]
    result = [None] * n
    for bit in range(n):
        if (constant >> bit) & 1:
            result = builder.add(result, [None]*bit + word[:n-bit], n)
    return result


def accumulator(N, c):
    n = N.bit_length()
    R = 1 << n
    data = list(range(1, n+1))
    target = list(range(n+1, 2*n+1))
    builder = Builder(2*n+1)
    product = builder.mul(data, builder.const(c*R % N, n))
    correction = low_product(builder, product, -pow(N, -1, R) % R, n)
    offset = builder.mul(correction, builder.const(N, n))
    # The sum is a multiple of R, but its high bits include the low carry.
    quotient = builder.add(product, offset, 2*n+1)[n:]
    difference = builder.sub(quotient, builder.const(N, n), n+2)
    reduced = builder.select(difference[-1], difference[:n], quotient[:n])
    valid = builder.sub(data, builder.const(N, n), n+1)[-1]
    output = builder.select(builder.land(0, valid), data, reduced)
    computation = list(builder.gates)
    builder.copy(output, target)
    builder.gates.extend(reversed(computation))
    return builder.width, builder.gates


def plan(N, c):
    if N < 3 or N % 2 == 0 or not 0 < c < N or gcd(c, N) != 1:
        raise ValueError("odd modulus and unit required")
    n = N.bit_length()
    if c == 1:
        return 2*n+1, []
    w, forward = accumulator(N, c)
    v, inverse = accumulator(N, pow(c, -1, N))
    swap = _swap(range(1, n+1), range(n+1, 2*n+1))
    return max(w, v), forward + swap + inverse
