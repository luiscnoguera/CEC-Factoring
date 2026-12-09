"""Bounded raw Fourier evidence for one fixed map and precision."""

from numbers import Integral

from .lattice import proposals
from .quotient import integer_matrix


class ObservationPool:
    def __init__(self, state, view, grid, *, max_samples, max_proposals):
        view = integer_matrix(view)
        if (view.rows != len(state.roots) or not view.cols or grid < 2
                or max_samples < 1 or max_proposals < 1):
            raise ValueError("invalid map or evidence budget")
        self.state = state
        self.view = view
        self.grid = grid
        self.roots = state.roots
        self.max_samples = max_samples
        self.max_proposals = max_proposals
        self.readouts = []
        self.tested = set()

    def add(self, batch):
        if self.state.roots != self.roots:
            raise ValueError("dictionary changed; start a new pool")
        remaining = self.max_samples - len(self.readouts)
        rows = []
        for row in batch:
            row = tuple(row)
            if (len(rows) == remaining or len(row) != self.view.cols
                    or any(not isinstance(y, Integral) or not 0 <= y < self.grid for y in row)):
                raise ValueError("invalid readout or sample budget exceeded")
            rows.append(tuple(map(int, row)))
        self.readouts.extend(rows)

    def recover(self, cap=32):
        """Propose once per distinct vector, using every retained readout."""
        if not self.readouts or self.state.factor or len(self.tested) == self.max_proposals:
            return 0, 0
        try:
            candidates = proposals(self.readouts, self.grid, self.view.cols, cap=cap)
        except (AssertionError, ZeroDivisionError):
            return 0, 0
        accepted = tested = 0
        for z in candidates:
            if z in self.tested:
                continue
            self.tested.add(z)
            tested += 1
            accepted += self.state.add(z, self.view)
            if self.state.factor or len(self.tested) == self.max_proposals:
                break
        return tested, accepted
