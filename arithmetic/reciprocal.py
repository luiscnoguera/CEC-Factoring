"""Exact classical basis specification of a controlled modular multiply.

This evaluates a map on bit strings. It does not compile a reversible circuit.
"""
from math import gcd


def residue(x, c, modulus):
    n = modulus.bit_length()
    scale = 1 << (2*n)
    product = x*c
    quotient = (product * (scale // modulus)) >> (2*n)
    remainder = product - quotient*modulus
    return remainder - modulus if remainder >= modulus else remainder


def controlled(control, x, c, modulus):
    if modulus < 2 or not 0 <= x < 1 << modulus.bit_length():
        raise ValueError("invalid modulus or work register")
    if control not in (0, 1) or not 0 < c < modulus or gcd(c, modulus) != 1:
        raise ValueError("invalid control or multiplier")
    if not control or x >= modulus:
        return x
    return residue(x, c, modulus)
