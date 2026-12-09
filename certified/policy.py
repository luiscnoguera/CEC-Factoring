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


def pareto_select(costs, limits, objective):
    """Return the feasible frontier and the best named resource vector.

    Coordinates are upper bounds in explicitly shared units. Every objective
    coordinate and every constrained coordinate must be available for a plan.
    """
    axes = tuple(dict.fromkeys((*objective, *limits)))
    if not objective or any(value < 0 for value in limits.values()):
        raise ValueError("a nonempty objective and nonnegative budgets are required")
    feasible = {
        name: tuple(cost[key] for key in axes)
        for name, cost in costs.items()
        if all(key in cost and cost[key] >= 0 for key in axes)
        and all(cost[key] <= bound for key, bound in limits.items())
    }
    frontier = sorted(
        a for a, x in feasible.items()
        if not any(
            x != y and all(v <= u for u, v in zip(x, y))
            for y in feasible.values()
        )
    )
    best = min(frontier, key=lambda name: (feasible[name][:len(objective)], name), default=None)
    return best, frontier
