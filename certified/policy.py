"""Conservative policy helpers. Compilation/selection costs are not free."""
def select(baseline,alternatives):
    keys=('gates','width','all_to_all_depth')
    feasible=[(name,r) for name,r in alternatives.items() if all(r[k]<=baseline[k] for k in keys)]
    if not feasible:return 'baseline'
    return min([('baseline',baseline)]+feasible,key=lambda a:tuple(a[1][k] for k in keys))[0]

def guarded_prefix(N,prefix,fallback):
    """Caller must bound prefix costs and supply independent fallback randomness."""
    factor=prefix(N)
    if isinstance(factor,int) and 1<factor<N and N%factor==0:return factor
    return fallback(N)
