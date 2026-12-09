"""Single-column update for an existing column Hermite basis."""

from sympy import Matrix


def _bezout(a, b):
    """Return positive gcd and integral coefficients, with a positive."""
    r, s = a, b
    x, y = 1, 0
    while s:
        q, t = divmod(r, s)
        r, s = s, t
        x, y = y, x - q * y
    if r < 0:
        r, x = -r, -x
    return r, x, (r - x * a) // b


def insert_column(basis, column):
    """Return the canonical basis of the enlarged lattice, reusing its pivots."""
    pivots = {}
    for j in range(basis.cols):
        values = tuple(map(int, basis[:, j]))
        pivot = max(i for i, value in enumerate(values) if value)
        pivots[pivot] = values

    pending = tuple(map(int, column))
    changed = False
    for i in reversed(range(basis.rows)):
        b = pending[i]
        if not b:
            continue
        previous = pivots.get(i)
        if previous is None:
            pivots[i] = pending if b > 0 else tuple(-v for v in pending)
            changed = True
            break
        a = previous[i]
        if b % a == 0:
            pending = tuple(y - (b // a) * x for x, y in zip(previous, pending))
        else:
            g, u, v = _bezout(a, b)
            pivots[i] = tuple(u * x + v * y for x, y in zip(previous, pending))
            pending = tuple((a // g) * y - (b // g) * x for x, y in zip(previous, pending))
            changed = True

    if not changed:
        return basis
    ordered = sorted(pivots)
    # Lower pivot rows reduce entries in columns to their right.
    reduced = []
    for j, i in enumerate(ordered):
        column = pivots[i]
        for k in reversed(ordered[:j]):
            pivot = pivots[k]
            q = column[k] // pivot[k]
            if q:
                column = tuple(y - q * x for x, y in zip(pivot, column))
        reduced.append(Matrix(column))
    return Matrix.hstack(*reduced)
