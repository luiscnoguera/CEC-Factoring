# State, terminal certificates and resource optimization

## A public totient quotient replaces the balance promise

Let the input be a product of any two distinct odd primes. Write A=p−1, B=q−1, λ=lcm(A,B), E=λ/2 and let M divide E on a correctly decoded history. Set x=2M, h=gcd(x,N−1), D=xh. Then D divides φ(N). Indeed for each prime, if the valuations of A and B differ then the valuation of A+B+AB=N−1 is their minimum. If they agree, the valuation of x is at most that common value. This proves h divides gcd(A,B). Moreover at x=λ the valuation minimum is attained in *both* cases, so h=gcd(A,B) and D=φ(N). This equality at saturation removes the need for a balance promise, even when the initial Fermat interval is huge. Divisor amplification and recovery of an interval multiple of φ are prior art; the controller uses the accumulated divisors from independent bases. [Dieulefait–Jiménez Urroz](https://doi.org/10.1007/s11128-025-05008-w)

The unknown integer is now z=φ/D. Since 3≤p≤√N, monotonicity of p+N/p gives the public bounds

~~~math
\left\lceil 2N/3\right\rceil-2 \le \varphi(N)
\le N+1-2\lceil\sqrt N\rceil.
~~~

Divide the endpoints by D, rounding inward, to get integers l through u. The single integer u is simultaneously the largest candidate quotient and an upper bound for E/M, because E/M=φ/(x gcd(A,B))≤φ/D. Testing z requires just a quadratic discriminant and an exact product check. At saturation D=φ>N/2 (the smallest ratio occurs at 3 and 5), hence l=u=1. Before saturation, checking the largest quotient succeeds whenever the upper totient bound exceeds φ by less than D; a scan of b quotients succeeds whenever that difference is less than bD. Charge every discriminant. A failed prefix of this scan on the descending quotient interval excludes the tested candidates permanently on a correct history; the simple reference conservatively recomputes them after new evidence.

An exact new denominator s from a fresh base updates M to Ms. Then D'/D=s·gcd(2Ms,N−1)/h is an integer multiple of s. All three quantities contract: the number of candidate positions becomes at most ceil(C/s), E/M divides by s, and u'≤floor(u/s). The potential log₂(E/M) decreases by exactly log₂(s), including zero for an uninformative shot. It is an analysis variable, never a controller input. The audited saturation and Fourier-tail proof therefore extends unchanged to these semiprimes, including a fixed global confidence cap. Wrong readouts can cause abstention; the product verification is exact. With the default constant scan the additional classical work is polynomial. Exhaustively increasing the scan budget to the width of the interval incurs its full cardinality. For N=1067 and seed 2026 the reference considered 73 initial quotient positions, used one 25-bit measurement, recovered denominator 15 and verified 11 times 97. Here q/p exceeds eight. The ideal statevector remains exponential in bit length.

## Choosing an action from classical history

Existence of a factor in an interval is a Boolean predicate on the input; a congruence restricts an explicit *superset* of possible witnesses. Its cardinality is a count of represented positions. Since the factorization is determined by N, log C is not Shannon uncertainty conditional on N. If a prior over a hidden label and an observation channel are specified, Shannon information and Fano bounds apply to that experiment. Without a computational restriction or oracle model there is no positive information-theoretic lower bound on the quantum gates for factoring: exhaustive classical division uses zero.

For the quotient route the arithmetic state (N,M) determines D, the interval and the bound. It suffices for the indicated correct-history Markov policy. Raw readouts, rejected candidates and bases belong to the state whenever a decoder reuses them or adapts to observed noise. M alone does not summarize the likelihood of a mistaken reconstruction. In particular two different raw phase words may decode to the same denominator yet have different Fourier likelihoods.

Fix a finite action library, horizon, and transition kernel conditional on the full history H (or a proven sufficient statistic). Actions include verified classical scans, a fresh phase sample with chosen arithmetic/width/precision, independent parallel batches and abstention. Each verified terminal result has failure indicator zero; abstention has indicator one. For each action and successor policy compose the labels by

~~~math
\begin{aligned}
(T,G,K,C_{\rm cl}) &= c(H,a)+\sum_y P(y\mid H,a)V_{\rm add}(Hy),\\
F &= \sum_y P(y\mid H,a)F(Hy),\\
(D,W)&=\max\bigl((D_a,W_a),\max_{y:P(y\mid H,a)>0}(D_y,W_y)\bigr).
\end{aligned}
~~~

The first line uses expected elapsed duration, gates, sessions and classical work. The last maximum is componentwise over a serial sequence; a parallel batch must first be scheduled for its actual combined width and dependency-aware critical path. The number of shots in the batch is charged even when gates run simultaneously. Keep nondominated achievable labels; at the root select a label with F≤δ and the actual width/depth budgets, minimizing the desired cost. Induction from terminal histories proves the recursion for deterministic policies; allowing randomized policy choices gives mixtures of expected coordinates with worst-case peaks over their support. For worst-case performance over inputs optimize a common policy with per-input constraints, not a policy secretly indexed by the factors. This is an exact optimization specification, not a claim that the transition probabilities are publicly computable in polynomial time or that the entire policy tree is small.

A conditional per-shot TV discrepancy η perturbs failure by at most the sum of trajectory budgets along a bounded run (take the supremum over trajectories). On both models bounded costs in [0,L] then change in expectation by at most L times that discrepancy. Marginal hardware error rates alone do not specify such a kernel. Candidate count, residual exponent and sample width guide the actions rather than act as independent additive costs. A zero-shot classical scan and a narrow long circuit illustrate why a single simultaneous minimum of every coordinate need not exist.

## Certified relation state

The policy may retain a fixed dictionary of unit roots and a verified column lattice of relations in addition to raw observations. Exact integer preimage transports relations to any compatible integer coordinate map. A rank-deficient relation can certify selected prime components of the residual exponent. The deterministic certificate accumulator is distinct from the tentative spectral accumulator. See [the proofs of transport, dimension reduction and bounded fallback](certified/README.md). A new policy enlarges the feasible library only when the existing policies remain available; searching the frontier and acquiring the new certificates have costs of their own.

## Executable phase policy

The [planned splitter](certified/controller.py) selects a measured logical resource vector for each requested phase at its actual residual precision. It can initialize from the certified lattice, record all generated backends and charges every generation, selection and completed acquisition. Infeasibility produces explicit abstention. Logical gate counts and allocated width do not determine physical elapsed time, so absent physical coordinates cannot satisfy constraints. See the [review](RESEARCH.md) for the restricted scope of this implementation.
