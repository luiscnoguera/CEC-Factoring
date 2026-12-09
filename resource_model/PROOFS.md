# Modelo de recursos y demostraciones

El [dictamen unificado](../AUDITORIA.md) contiene la revisión de estas demostraciones y sus hipótesis.

**Scope.** This is an analytical extension of V0.2, not a new general factoring algorithm. Its circuit kernel remains nine wires; the resource accounting admits variable width, without claiming that a wider circuit has been built. All times and noise guarantees are conditional on explicit assumptions. No hardware measurements or RSA-2048 factorization are claimed.

## 1. Exact arithmetic domain and modular families

Let N be an odd composite, n = bit_length(N), and D = [2, floor(sqrt(N))] in integer coordinates. At least one nontrivial divisor belongs to D. The size is L = floor(sqrt(N))-1. Since N < 2^n, L < 2^(n/2).

For odd divisors d, the Fermat coordinate is a = (d+N/d)/2, with b = (N/d-d)/2. Its inverse on a valid square difference is d = a-b. The map g(d)=(d+N/d)/2 is strictly decreasing on (0,sqrt(N)], because for 0<d1<d2<=sqrt(N), g(d1)-g(d2)=(d2-d1)(N/(d1*d2)-1)/2>0. Thus for an integer interval [lo,hi) with smallest and largest odd members l,u, the corresponding exact Fermat interval is [max(ceil(sqrt(N)),ceil(g(u))),floor(g(l))+1). If no odd members exist, it is empty. Only actual square differences count as witnesses. This is the V0.2 interval equivalence.

For an odd prime ell not dividing N, define A_ell={a mod ell : a^2-N is a square mod ell (including zero)}. The invertible linear transformation (a,b) -> (a-b,a+b) over F_ell turns a^2-b^2=N into uv=N. Every nonzero u determines exactly one v, giving ell-1 ordered pairs. There are 1+chi pairs with b=0, where chi is the Legendre symbol (N/ell). Every other admissible a has precisely two roots b and -b. Therefore
$$|A_\ell|=(\ell+\chi)/2.$$
If ell divides N the hypothesis fails; in integer factoring it may already give a small divisor. Modulo 9 the square residues are 0,1,4,7. Direct enumeration gives these allowed a classes:

| N mod 9 | a mod 9 |
|---|---|
|0|0,1,2,3,4,5,6,7,8|
|1|1,8|
|2|0,3,6|
|3|1,2,4,5,7,8|
|4|2,7|
|5|0,3,6|
|6|1,2,4,5,7,8|
|7|4,5|
|8|0,3,6|

For pairwise coprime moduli m_i, let W=product(m_i) and A be the set of CRT combinations of local allowed classes. CRT is a bijection, hence R=|A|=product(|A_i|), and the exact full-period density is rho=R/W. Every true square difference survives every modular test; the converse need not hold. In particular, digital roots are a necessary filter, not a factorization certificate.

If A is represented by sorted residues, the rank function is
$$F(t)=\lfloor t/W\rfloor R + |\{a\in A:a<t\bmod W\}|.$$
The exact number C of surviving nonnegative coordinates in [lo,hi) is F(hi)-F(lo). To prove it, partition [0,t) into complete periods and a remainder. Writing the interval length as kW+s, it contains k complete cyclic periods and a partial period of length s<W. Consequently |C-rho*(hi-lo)| <= R. On complete periods equality C=rho*(hi-lo) is exact. The approximation may be poor on short intervals. For N=5959 and moduli (64,9,5,7,11,13,17,19), rho=324/323323, approximately 0.1002094 percent.

For a given divisor interval, the direct and the filtered Fermat representations preserve precisely the existence predicate. Therefore choosing the smaller exact candidate count preserves existence, with C_adapt=min(C_direct,C_Fermat). This is a theorem about candidate counts, not a claim that the selection minimizes actual execution time. In particular the cost of building the representation must be charged. Explicit CRT lists have R entries; for k odd primes not dividing N, R is a product of factors at least (ell-1)/2. Increasing k can increase preprocessing and memory enormously. A fixed wheel reduces density, not the worst-case exponential dependence on n. The V0.3 resource code computes exact counts for explicitly represented small wheels; it does not implement a new adaptive interval engine or implicit large-wheel index.

## 2. Bisection theorem

Let a finite ordered domain of C>=1 candidates contain a witness. Assume an exact existence oracle for each rank interval. Query the left half; retain it if positive, otherwise retain the right half. A retained interval always contains a witness, by induction. If its current size is t, the next size is at most ceil(t/2). After k steps the size is at most ceil(C/2^k), hence a singleton is reached in at most
$$K=\lceil\log_2 C\rceil.$$
A positive initial domain is essential; if unknown, include an initial existence query. For C=1, K=0, and C=0 has no positive promise. A nontrivial factor must be verified by exact multiplication at recovery. The direct domain for a known n-bit composite yields K<=ceil(n/2), but the Fermat domain may be much larger. The count C must refer to the domain actually indexed, not a density from another representation.

The theorem counts *interval decisions*, not quantum circuits. If a decision scans blocks, the number of circuit segments can be large. A positive subblock of size at most four can shorten a search, but finding that block costs its actual scan. No worst-case poly(n) interval decision is established here.

## 3. Physical-resource accounting

Let Q be the usable physical-qubit budget, w the width of an independent circuit including all ancillas, Q>=w, and P=floor(Q/w). P is only a nominal upper bound on the number of disjoint circuits. Connectivity, routing, crosstalk and calibration may reduce usable parallelism. The current nine-wire abstract kernel is not a certification that nine physical qubits suffice after mapping.

Partition actual segment decisions into sequential stages j=1,...,J. Within each stage s_j independent circuits have equal shot duration tau; all dependences are between stages. Include any initial query, retries or extra confirmation in the workload. Every segment decision uses r fresh shots. Under ideal packing and no overhead:
$$M=\sum_j s_j,\qquad A=rM,\qquad B=\sum_j\lceil s_j/P\rceil,$$
$$T_q=r\tau B,\qquad T_{\rm model}=T_q+T_{\rm classical}.$$
Here M is the number of segment decisions, A the number of individual circuit repetitions, and B the number of parallel batches. Proof: a stage needs at least ceil(s_j/P) batches and achieves it by grouping at most P independent circuits per batch. Stages are sequential; multiply by r*tau and sum. For K identical stages of S independent segments this reduces to K*ceil(S/P)*r*tau. If segments within a query depend on earlier results, split the query into stages; one cannot generally parallelize the entire query. If Q<w the configuration is infeasible.

The equality is exact in this ideal scheduling model, not a bound on real elapsed time. Real estimates must include transpilation, classical synthesis, data transfers, readout/reset, queueing, hardware control, error mitigation and actual concurrency. If classical work overlaps quantum work, replace the additive model by the appropriate critical-path schedule. Variable-width or unequal-duration circuits require explicit scheduling; the model evaluates one common width per configuration.

## 4. Imperfect qubits: conditional reliability theorem

Suppose each segment has a deterministic ideal bit. Condition on the history before each decision, and assume the r fresh shot errors are independent Bernoulli variables with individual error probabilities <=p<1/2. Here p is the error of the complete measured segment relative to its ideal bit, not the error of one physical gate. Let ties count as failures. Coupling to independent Bernoulli(p) variables gives
$$\Pr(\text{wrong or tied decision}\mid\text{history})\le
\sum_{h=\lceil r/2\rceil}^r {r\choose h}p^h(1-p)^{r-h}.$$
Hoeffding also bounds this by exp(-2r(1/2-p)^2): the average expected error is at most p, while failure requires the average error to reach 1/2.

If the adaptive run attempts at most M_max decisions on every execution path, the union bound gives
$$\Pr(\text{any wrong or tied decision})\le M_{\max}e^{-2r(1/2-p)^2}.$$
Independence between segment decisions is not needed if the conditional assumption holds. For M_max>=1 and 0<delta<1, the sufficient integer shot count is
$$r\ge\left\lceil\frac{\ln(M_{\max}/\delta)}{2(1/2-p)^2}\right\rceil.$$
Round upward to an odd integer to avoid ties. This is sufficient, not necessary. If p=0 one shot suffices; if M_max=0 there are no errors to budget. If r shots are not independent or errors can be correlated with a shared source, this proof does not apply. For stochastic ideal outcomes, first establish an appropriate success margin or a valid estimation procedure; this bit-flip model does not automatically apply. If an agreement threshold beyond strict majority is used, abstention needs separate accounting. Observed shot agreement alone does not establish p. The software uses a conservative exact rational bound by replacing ln(x) with ceil(log2(x)); it separately computes the binomial tail with exact fractions. No uncalibrated physical reliability claim is made.

## 5. Example and limitations

Assume, solely to illustrate the model, K=1024 stages, S=3 decisions per stage, Q=144, w=9, tau=0.001 s, p=0.03 and delta=10^-9. Then P=16, M=3072 and the conservative rational implementation chooses r=97. It computes 297984 individual shots and 99.328 seconds of ideal parallel quantum time. The exact binomial union bound is approximately 2.237e-44 under the stated assumptions. These are not measurements or predictions for factoring a generic 2048-bit number: the assumed three decisions per interval have not been demonstrated, nor have p, tau or simultaneous execution. Without parallel packing the same assumed workload takes 297.984 seconds plus overhead. With 100 shots instead the ideal parallel time is 102.4 seconds.

A fixed-width circuit family using a fixed finite gate set can be simulated classically with O(g*2^w) arithmetic operations for g local gates. With the existing H/X/Z/CX/CCX kernel, integer amplitudes scaled by powers of sqrt(2) give exact simulation with polynomial bit overhead in g. Thus fixed w, polynomially many gates and calls, and polynomial classical compilation/control would give a polynomial classical algorithm too. For variable w the bound is exponential in w and does not rule out a genuine quantum advantage. Width, depth, preparation, total calls, and calibrated error must all be evaluated jointly. There is no established general polynomial-time classical or small-width quantum factoring algorithm here.

## 6. Reproduce

From the repository root, using Python 3.10+ and no external SDK:
```sh
python -m unittest resource_model.test_model -v
python -m resource_model.model
```

The tests check 1,034 nonzero prime-residue identities, all nine digital-root classes, 195 exact CRT interval counts, 125,250 bisection target cases, 24 independent-error budgets using exact binomial arithmetic, and six schedule checks. These are unit tests of the resource model, not full-domain factoring experiments. The existing factoring tests and IBM adapter are preserved.

The remaining open question is to prove and implement an efficient general interval oracle, accounting for its entire classical and quantum cost. This document does not resolve that question.
