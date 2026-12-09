"""Bridge exact relation certificates to the existing spectral splitter."""
from fractions import Fraction
from .quotient import CertifiedState
from recursive.general import _split_from_module

def split_from_relations(N, roots, relations, seed=0, delta=Fraction(1,10), sample=None):
    """Rebuild a certificate from raw supplied relations, never trust a supplied M.

    Relation acquisition and verification costs are separate. For promised odd
    composite N, the ideal spectral guarantee applies on the certified state.
    Invalid relation proposals are not inserted, but proper gcds can terminate.
    The sample argument, if supplied, must implement the intended phase law for
    the ideal guarantee. Inconclusive outcomes remain possible.
    """
    if N<4 or N%2==0 or not 0<Fraction(delta)<1:
        raise ValueError('odd composite promise and valid delta required')
    state=CertifiedState(N,roots)
    for z in relations:
        state.add(z)
        if state.factor:break
    if not state.factor:
        state.tighten()
        state.compact()
    M=state.M
    factor,trace=(state.factor,[]) if state.factor else _split_from_module(N,seed,delta,sample,M)
    if factor is not None and not (1<factor<N and N%factor==0):
        raise AssertionError('invalid factor')
    return factor,trace,{'certified_M':M,'relation_rank':state.H.cols,
                         'proposals':state.proposals,'initial_bound':(N-1)//(2*M)}


def planned_split(N, *, roots=None, relations=(), seed=0, delta=Fraction(1, 10),
                  fourier_error=0, limits=None, objective=('gates', 'depth', 'width'),
                  backends=None, execute=None):
    """Select a logical backend for each requested phase, then acquire and verify.

    execute(plan, N, element, rng) can supply the readout. Its deviations beyond
    the planned Fourier truncation require a separate physical error budget.
    """
    from time import perf_counter_ns

    import numpy as np

    from arithmetic.phase_plan import choose
    from recursive.congruencias import phase
    from recursive.orden import optimized_budgets

    error, delta = Fraction(fourier_error), Fraction(delta)
    if N < 4 or not 0 <= error < delta < 1:
        raise ValueError("composite input and valid budgets required")
    exact_budget = delta - error
    cap, _ = optimized_budgets(exact_budget / 2)
    reports = []

    class InfeasiblePhase(Exception):
        pass

    def sample(N, element, bits, rng):
        plan, report = choose(N, element, bits, limits=limits, objective=objective,
                              backends=backends, fourier_error=error / cap)
        record = dict(element=element, bits=bits, **report)
        reports.append(record)
        if plan is None:
            raise InfeasiblePhase
        start = perf_counter_ns()
        if execute is None:
            vector = np.zeros(N, dtype=np.complex128)
            vector[1] = 1
            y, _ = phase(N, element, bits, vector, rng, keep=plan.keep)
        else:
            y = execute(plan, N, element, rng)
        record.update(acquisition_ns=perf_counter_ns() - start, measurement=y)
        return y

    start = perf_counter_ns()
    try:
        if roots is None:
            factor, trace = _split_from_module(N, seed, exact_budget, sample, 1)
            certificate = None
        else:
            factor, trace, certificate = split_from_relations(
                N, roots, relations, seed=seed, delta=exact_budget, sample=sample,
            )
    except InfeasiblePhase:
        factor, trace, certificate = None, None, None
    elapsed = perf_counter_ns() - start
    executed = [r['costs'][r['backend']] for r in reports if 'measurement' in r]
    return factor, {
        'trace': trace,
        'certificate': certificate,
        'plans': reports,
        'sessions': len(executed),
        'gates': sum(c['gates'] for c in executed),
        'width': max((c['width'] for c in executed), default=0),
        'depth': max((c['depth'] for c in executed), default=0),
        'elapsed_ns': elapsed,
        'status': ('verified' if factor else
                   'constraints_infeasible' if trace is None else 'inconclusive'),
    }
