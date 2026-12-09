"""Uniform multidimensional Fourier acquisition using one recycled control."""

from dataclasses import dataclass
from fractions import Fraction

from certified.policy import pareto_select

from .phase_plan import candidates


@dataclass
class GridPlan:
    axes: list
    cost: dict

    def to_qiskit(self):
        from qiskit import QuantumCircuit

        total_bits = sum(plan.bits for plan in self.axes)
        circuit = QuantumCircuit(self.cost['width'], total_bits)
        circuit.x(1)
        offset = 0
        for plan in self.axes:
            plan.append(circuit, offset)
            offset += plan.bits
        return circuit


def prepare(N, bases, bits, *, backends=None, limits=None, fourier_error=0):
    """Build one shot for a product exponent grid with a common axis precision.

    Bases label the actual homomorphism. Square the unit roots first when
    acquiring relations for a CertifiedState.
    """
    bases = tuple(bases)
    if not bases or bits < 1:
        raise ValueError("nonempty bases and positive precision required")
    error = Fraction(fourier_error)
    if not 0 <= error < 1:
        raise ValueError("invalid full-shot Fourier error budget")
    limits = dict(limits or {})
    objective = ('gates', 'depth', 'width')
    empty = {'width': 0, 'gates': 1, 'depth': 1, 'sessions': 1, 'fourier_error': error}
    states = {(): ([], empty)}
    per_axis = []
    for element in bases:
        options, generation_ns = candidates(N, element, bits, backends=backends,
                                            fourier_error=error / len(bases))
        per_axis.append({'generation_ns': generation_ns,
                         'costs': {name: p.cost for name, p in options.items()}})
        extended = {}
        seen = set()
        for names, (axes, cost) in states.items():
            for name, plan in options.items():
                updated = dict(cost, width=max(cost['width'], plan.cost['width']),
                               gates=cost['gates']+plan.cost['gates']-1,
                               depth=cost['depth']+plan.cost['depth']-1)
                signature = tuple(updated[key] for key in objective)
                if signature not in seen:
                    seen.add(signature)
                    extended[(*names, name)] = ([*axes, plan], updated)

        _, frontier = pareto_select({name: c for name, (_, c) in extended.items()},
                                    limits, objective)
        states = {name: extended[name] for name in frontier}
        if not states:
            return None, per_axis
    selected = min(states, key=lambda name: (tuple(states[name][1][k] for k in objective), name))
    axes, cost = states[selected]
    for report, name in zip(per_axis, selected):
        report['backend'] = name
    return GridPlan(axes, cost), per_axis
