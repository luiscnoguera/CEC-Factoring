"""Generate a complete reset phase circuit from selectable exact multipliers."""

from dataclasses import dataclass
from fractions import Fraction
from math import gcd, pi
from time import perf_counter_ns

from certified.policy import pareto_select
from cec_factor.phase_feedback import retained_positions, retention

from . import circuit, montgomery, narrow, ntt
from .streamed_ntt import StreamedFast


BACKENDS = {
    'karatsuba': circuit.plan,
    'narrow': narrow.plan,
    'montgomery': montgomery.plan,
    'ntt': ntt.modular_plan,
    'streamed-ntt': lambda modulus, constant: ntt.modular_plan(modulus, constant, StreamedFast),
    'prepared-ntt': lambda modulus, constant: ntt.modular_plan(modulus, constant, ntt.PreparedFast),
}


@dataclass
class PhasePlan:
    bits: int
    keep: int
    blocks: list
    cost: dict

    def to_qiskit(self):
        """Emit the dynamic logical circuit, with a classical predicate per rotation."""
        from qiskit import QuantumCircuit
        qc = QuantumCircuit(self.cost['width'], self.bits)
        qc.x(1)
        self.append(qc)
        return qc

    def append(self, qc, offset=0):
        """Append to a prepared work register, reserving bits at the supplied offset."""
        for step, (_, gates) in enumerate(self.blocks):
            qc.reset(0)
            qc.h(0)
            for gate in gates:
                (qc.x, qc.cx, qc.ccx)[len(gate) - 1](*gate)
            for previous in retained_positions(step, self.keep):
                with qc.if_test((qc.clbits[offset + previous], True)):
                    qc.p(-pi / (1 << (step - previous)), 0)
            qc.h(0)
            qc.measure(0, offset + step)


def candidates(N, element, bits, *, backends=None, fourier_error=0):
    """Return generated candidates and the elapsed classical generation time."""
    error = Fraction(fourier_error)
    if N < 2 or gcd(N, element) != 1 or bits < 1 or not 0 <= error < 1:
        raise ValueError("unit, positive precision and error in [0, 1) required")
    if backends is None:
        backends = ('karatsuba', 'narrow', 'montgomery') if N % 2 else ('karatsuba', 'narrow')
    names = tuple(dict.fromkeys(backends))
    if not names or any(name not in BACKENDS for name in names):
        raise ValueError("supply known arithmetic backends")
    if N % 2 == 0 and 'montgomery' in names:
        raise ValueError("Montgomery arithmetic requires an odd modulus")
    start = perf_counter_ns()
    keep = retention(bits, error) if error else bits - 1
    constants = [element % N]
    for _ in range(1, bits):
        constants.append(constants[-1] ** 2 % N)
    overhead = 1 + 4 * bits + sum(len(retained_positions(step, keep)) for step in range(bits))
    plans = {}
    for name in names:
        cache = {}
        blocks = []
        for constant in reversed(constants):
            if constant not in cache:
                plan = (2 * N.bit_length() + 1, []) if constant == 1 else BACKENDS[name](N, constant)
                cache[constant] = plan, ntt.stats(plan)
            blocks.append(cache[constant][0])
        counts = [cache[c][1] for c in constants]
        plans[name] = PhasePlan(bits, keep, blocks, {
            'width': max(c['width'] for c in counts),
            'gates': overhead + sum(c['gates'] for c in counts),
            'depth': overhead + sum(c['all_to_all_depth'] for c in counts),
            'sessions': 1,
            'fourier_error': error,
        })
    return plans, perf_counter_ns() - start


def choose(N, element, bits, *, limits=None, objective=('gates', 'depth', 'width'), **options):
    """Select a verified logical schedule for one acquisition action."""
    plans, generation_ns = candidates(N, element, bits, **options)
    start = perf_counter_ns()
    name, frontier = pareto_select(
        {name: plan.cost for name, plan in plans.items()}, limits or {}, objective,
    )
    return (plans[name] if name is not None else None), {
        'backend': name,
        'frontier': frontier,
        'costs': {name: p.cost for name, p in plans.items()},
        'generation_ns': generation_ns,
        'selection_ns': perf_counter_ns() - start,
    }
