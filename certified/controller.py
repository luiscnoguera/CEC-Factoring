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
