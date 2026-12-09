"""Truncated semiclassical Fourier feedback, with a per-shot TV budget."""

from fractions import Fraction


def retention(bits, error):
    """Pick k with the conservative bound 4*bits / 2**k <= error."""
    error = Fraction(error)
    if bits < 1 or not 0 < error < 1:
        raise ValueError("positive precision and error in (0, 1) required")
    target = 4 * bits / error
    k = ((target.numerator - 1) // target.denominator).bit_length()
    return min(bits - 1, k)


def retained_positions(step, keep):
    first = 0 if keep is None else max(0, step - keep)
    return range(first, step)


def feedback_word(readout, step, keep):
    first = retained_positions(step, keep).start
    return (readout >> first) << first
