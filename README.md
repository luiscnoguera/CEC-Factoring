# CEC-Factoring — Quantum Existential Compaction

CEC studies how much classical information can survive a complete quantum reset during factoring, and how that information changes the cost of the next circuit. The new reference implementations cover arbitrary distinct odd semiprimes and verified splitting of general composites. All numerical runs reported here use classical simulators. No physical advantage over the leading factoring algorithms has been demonstrated.

## Results and executable methods

| Method | Guarantee | Evidence and limits |
|---|---|---|
| Totient quotient | One phase per session. Any distinct odd semiprime, regardless of factor ratio. Constant ideal session cap at fixed error. | [Proof and optimization model](OPTIMIZATION.md) · [Controller](recursive/totient.py) |
| Square-group exponent | A proper divisor of any promised composite with bounded failure. Even inputs and perfect powers admit classical exits. | [General theorem](GENERAL.md) · [Splitter](recursive/general.py). The one-acquisition extension to complete prime factorization is theoretical. |
| Short same-base Fourier shots | Three independent shots per batch with full resets. Exact rational LLL reconstructs the order with probability greater than one half per batch. | [Proof, noise-free sampling obstruction and limits](PHASE.md) · [Verified splitter](recursive/short_split.py) |
| Interval projection | A deterministic exact decision on a supplied public interval using at most a constant times one plus the cube of its width times the local curvature factor. | [Exact bound and comparison with Lehman and Coppersmith](INTERVAL.md) · [Implementation](invariants/interval_linear.py) |
| Fast modular arithmetic | Shared theoretical subcubic and explicit near-quadratic gate bounds, with different workspace tradeoffs. | [Reversible construction and scientific baselines](COMPARISON.md) · [Classical basis specification](arithmetic/reciprocal.py). [Explicit reversible circuit and resource counts](arithmetic/README.md). The executable uses superlinear scratch; the theoretical linear-workspace construction and device-specific routing remain open. | 
| Certified quotient compaction | Exact preimages, rank-deficient torsion certificates and dimension compaction. | [Proofs and implementation](certified/README.md) · [Finite-grid LLL experiment](certified/pooled.py) |

For a semiprime write $E=\mathrm{lcm}(p-1,q-1)/2$. Only $N$ and the accumulated classical integer $M$ are needed to build the next phase experiment. On a correctly decoded trajectory,

```math
\begin{aligned}
M&\mid E, & D&=2M\gcd(2M,N-1), & z&=\varphi(N)/D,\\
z_{\min}&=\left\lceil\frac{\lceil 2N/3\rceil-2}{D}\right\rceil,
&z_{\max}&=\left\lfloor\frac{N+1-2\lceil\sqrt N\rceil}{D}\right\rfloor,
&E/M&\le z_{\max}.
\end{aligned}
```

At saturation $M=E$ gives $D=\varphi(N)$ and $z=1$. Checking a candidate requires an integer square root and exact multiplication. A new denominator $s$ divides the residual exponent; updating $M$ to $Ms$ reduces the residual exponent by exactly $s$, the represented candidate count to at most $\lceil C/s\rceil$, and the public upper bound to at most $\lfloor z_{\max}/s\rfloor$. Saturation and the terminal verification require no balance assumption.

For each fixed complete failure tolerance, with a known linear-space reversible Karatsuba multiplier and bounded-arity gates,

```math
G_Q=O\bigl(n^{1+\log_2 3}\bigr),\qquad W_{\mathrm{logical}}=O(n),\qquad K=O(1).
```

The explicit bounded-arity synthesis in [arithmetic/circuit.py](arithmetic/circuit.py) realizes subquadratic modular gate count with O(n^log₂ 3) scratch rather than the theoretical linear workspace. Its exact Clifford+T expansion is tested. The optional Qiskit translation is unrouted; physical mapping remains unverified. This is an arithmetic substitution available to competing algorithms. The new contribution within this framework is the interaction between accumulated partial denominators, public precision bounds and verified stopping. The preserved quadratic-multiplier bound is cubic. The arithmetical gate bound does not describe the runtime of the NumPy simulators.

The optimization state includes full classical history whenever the noise model or decoder needs it. For each action, expected time, work and failure probability compose by conditional expectation; worst-case coherent depth and width compose by maxima over successors after accounting for parallel allocation. The achievable resource vectors form a Pareto frontier. [Formal recursion and information assumptions](OPTIMIZATION.md)

## CEC master equation — certified modular compaction

The persistent algebraic state separates deterministic certificates from probabilistic measurements. A dictionary of unit roots defines the original square-group map. H contains only verified column relations, M_c is a deterministically certified divisor of the square-group exponent E, and the policy history contains raw measurements, budgets and provenance. The spectral controller's tentative M is a separate correct-history quantity.

```math
\begin{aligned}
\mathcal S_j&=(N,\mathbf b_j,H_j,M_{c,j},\mathcal H_j),\\
\mathcal R_j&=H_j\mathbb Z^{r_j}\subseteq\ker f,\qquad
f(z)=\prod_i b_i^{2z_i}\bmod N.
\end{aligned}
```

A new acquisition view A transports relations by exact integer preimage. An accepted proposal lifts into the original coordinates; an independently verified proper gcd can terminate even if the proposal is not a relation.

```math
\boxed{
\begin{aligned}
\mathcal R_A&=\{z:Az\in\mathcal R_j\},\\
(\mathcal R_A)_B&=\mathcal R_{AB},\\
M_{c,j+1}&=M_{c,j}s_j,\qquad s_j\mid E/M_{c,j},\\
d_i'&=d_i/\gcd(d_i,M_{c,j}),\\
d_{\mathrm{retained}}&=d-r+\#\{i\le r:d_i'>1\}.
\end{aligned}}
```

Here A and B are compatible integer coordinate maps (not spectral order bounds), d is the dictionary dimension, r is the rank of H, and d_i are its positive Smith invariant factors. Every omitted axis represents an identity generator after powering. The new view generates the same powered subgroup, but may destroy small-base arithmetic advantages. Retain the original view. A rank-deficient relation can suffice to certify selected prime-power components of the residual exponent. [The certified controller](certified/controller.py) rebuilds a deterministic module from verified relations and initializes the general spectral splitter with it; the original entry point still starts at 1. Proofs, exact algorithms and negative controls: [certified quotient compaction](certified/README.md).

The public residual order bound for an odd input is floor((N−1)/(2M_c)). At fixed H the represented dimension and torsion potential cannot increase when M_c grows by certified divisibility. This is a statement about the representation, not automatic physical depth improvement.

The resource objective remains a constrained policy optimization, not a claim that the optimal policy can be computed for free:

```math
\boxed{
\begin{aligned}
&\inf_{\pi}\mathbb E[T_{\mathrm{CEC}}(\pi)]\\
&\Pr_{\pi}(\mathrm{verified\ proper\ factor})\ge1-\delta,\\
& W_{\pi}\le Q,\quad D_{\pi}\le D_{\mathrm{allowed}}.
\end{aligned}}
```

For the finite action library, use the conditional-expectation and peak-resource recursion in [OPTIMIZATION.md](OPTIMIZATION.md). The grouped stage scheduling equation and global error budget are given below. Preserve earlier policies and separately charge all exploration, compilation, classical verification, selection and retries. A bounded exploratory prefix followed by the unchanged independent fallback retains its failure guarantee, but may add work.

### Arithmetic backends and current ideal bounds

| Backend | Logical gate upper bound, fixed error | Logical width upper bound | Status |
|---|---|---|---|
| Quadratic reversible multiplier | O(n³) | O(n) with linear workspace | Established conditional construction |
| Gidney linear-space Karatsuba | O(n^2.585) | O(n) | Published arithmetic construction; not compiled here |
| Explicit Karatsuba | O(n^2.585) | O(n^1.585) | Gate generator and basis tests |
| Explicit NTT | O(n² log² n) | O(n log² n) | Gate generator and basis tests |
| Faster reversible multiplication | O(n² log n) | Depends on construction | Theoretical target, not implemented here |

The first four bounds use the existing ideal one-dimensional spectral controller with constant session cap at fixed error. They are compositional upper bounds, not measured full-circuit costs. In general, with a clean modular multiplier costing A(n) gates, rotation synthesis yields O(n A(n)+n² log n) gates. The arithmetic improvements also apply to Shor. The NTT construction is unconditional using Linnik's theorem to bound the field-prime bit length; its compiler can be expensive. At N=5,c=2 its logical gate count is much greater than explicit Karatsuba's. No finite-size crossover is established.

The multidimensional route is experimental: it retains verified LLL proposals, exact coordinate transport and a classical Fibonacci recurrence reference. Its small finite-grid FFT simulator is exponential; neither the full Gaussian Regev circuit nor the Ragavan–Vaikuntanathan space-optimized implementation or its recovery guarantees have been reproduced. Do not combine their short-session complexity with CEC's constant session cap without a new proof. See [the scientific baselines](COMPARISON.md).

## Reproduce the results

~~~sh
python -m pip install -r certified/requirements.txt
export OPENBLAS_NUM_THREADS=1
python -m recursive.totient 1067
python -m recursive.short_split 1067
python -m unittest discover -s recursive -v
python -m unittest discover -s invariants -v
python -m unittest discover -s arithmetic -v
python -m arithmetic.circuit 10001 2
python -m arithmetic.ntt 5 2
python -m unittest discover -s certified -v
python -m certified.pooled
python -m certified.controls
~~~

With seed 2026, the totient controller verified 11 times 97 after one 25-bit phase shot. The short splitter recovered a squared-base order of 240 from three fresh shots and verified the divisor 11. These small controls exercise different paths. For a public order bound of $2^{128}$ the three-shot schedule uses 183 phase bits per shot versus 256 before padding for the full-precision rational decoder. At $2^{16}$ the corresponding figures are 33 and 32; the short schedule need not save any depth on small instances. The cap on attempts and the complete classical decoder must be included when comparing success probabilities and total work.

## Audited balanced specialization and scheduling equations

CEC models factoring as an adaptive sequence of algebraic transformations and independent quantum sessions, preserving only classical information between complete sessions. Its objective is to optimize the candidate domain, coherent workload, circuit width, reliability and total execution time together. **There is no fixed qubit-width limit.**

### 1. Algebraic and spectral compaction

For the single-phase route, assume N = pq with distinct odd primes p < q < 2p. Define

```math
\begin{aligned}
n&=\mathrm{bitlength}(N),\\
a&=(p+q)/2,\\
L&=\lceil\sqrt{N}\rceil,\qquad U=\lfloor\sqrt{9N/8}\rfloor,\\
\Lambda&=\mathrm{lcm}((p-1)/2,(q-1)/2).
\end{aligned}
```

Here a is the unknown Fermat coordinate and Λ is the exponent of the group of squares modulo N. The interval [L,U] contains a. Start with M₀ = 1. Along a history of correctly reconstructed denominators, M_j divides Λ. The following state is computed entirely from the public integer N and the accumulated modulus M_j:

```math
\boxed{
\begin{aligned}
h_j&=\gcd(2M_j,N-1),\\
W_j&=M_jh_j,\\
c_j&=((N+1)/2-L)\bmod W_j,\\
C_j&=\max\left(0,1+\left\lfloor
\frac{U-L-c_j}{W_j}\right\rfloor\right),\\
B_j&=\left\lfloor\frac{N+1-2(L+c_j)}{2W_j}\right\rfloor.
\end{aligned}
}
```

The audited identity

```math
2M_jh_j\mid\varphi(N)
\quad\Longrightarrow\quad
a\equiv (N+1)/2\pmod{W_j}
```

implies that the remaining candidates have the form

```math
a=L+c_j+W_jk,\qquad 0\le k<C_j.
```

Sample a uniform base from 1 through N−1. A proper greatest common divisor with N gives an immediate classical factor. For a unit g_j, estimate one phase of multiplication by the public group element

```math
G_j=g_j^{2M_j}\bmod N.
```

A correctly reconstructed denominator s_j satisfies

```math
s_j\mid r_j,\qquad
r_j=\mathrm{ord}_N(G_j),\qquad
r_j\mid\Lambda/M_j,\qquad
\Lambda/M_j\le B_j.
```

The recursive update gives the **triple compaction law**:

```math
\boxed{
\begin{aligned}
M_{j+1}&=M_js_j,\\
W_{j+1}&=M_{j+1}\gcd(2M_{j+1},N-1),\\
C_{j+1}&\le\left\lceil C_j/s_j\right\rceil,\\
\Lambda_{j+1}&=\Lambda_j/s_j,\\
B_{j+1}&\le\left\lfloor B_j/s_j\right\rfloor.
\end{aligned}
}
```

In this equation, the residual group exponent is Λ_j = Λ/M_j. The new arithmetic progression is contained in the preceding one. The order of the same group element under a power satisfies

```math
\mathrm{ord}(G^s)=\frac{r}{\gcd(r,s)},
\qquad r=\mathrm{ord}(G).
```

A fresh base may have a larger individual order even when the exponent of the group image decreases. Do not confuse the individual order with the public upper bound.

For an active session with B_j ≥ 1 and integer precision padding t ≥ 2, a sufficient phase-bit and controlled modular multiplication budget is

```math
\boxed{
m_j=\max\left(1,\left\lceil\log_2(B_j^2)\right\rceil+t\right).
}
```

For correct reconstructions with s_j ≥ 2, the candidate count and group exponent contract, and the next active phase budget decreases by at least two bits at fixed t. With s_j = 1, progress is not guaranteed. All qubits can be reset between complete phase samples. If a single candidate remains, verify exactly that a²−N is a perfect square and that the recovered factors are proper.

| Symbol | Meaning |
|---|---|
| $N,n$ | Input integer and its bit length. |
| $p,q$ | Unknown distinct odd prime factors under the spectral promise. |
| $a,L,U$ | Fermat coordinate and public inclusive interval endpoints. |
| $\Lambda,\Lambda_j$ | Exponent of the original square subgroup and of its image under exponentiation by M_j; theoretical quantities not supplied to the controller. |
| $M_j$ | Accumulated divisor of the square-group exponent; initially 1. |
| $h_j,W_j$ | Public gcd enlargement and effective Fermat congruence modulus. |
| $c_j$ | Canonical residue of a−L modulo W_j. |
| $C_j$ | Exact number of representatives in the current Fermat progression. |
| $g_j,G_j$ | Sampled unit base and element whose phase is estimated. |
| $r_j,s_j$ | Unknown multiplicative order and reconstructed phase denominator. |
| $B_j$ | Public upper bound on the residual order, valid on correct histories. |
| $m_j,t$ | Phase-bit budget and precision padding; neither is physical circuit depth or total qubit count. |

### 2. Master resource and time equation

For J sequential scheduling stages with dependency barriers, independent equal-duration circuits within each stage, serial repetitions assigned to each circuit, and no overlapping costs:

```math
\boxed{
\begin{aligned}
T_{\mathrm{CEC}}={}&T_{\mathrm{prep}}\\
&+\sum_{j=1}^{J}
\left[
\left\lceil\frac{S_j}{P_j}\right\rceil
R_j\tau_j+T_{c,j}+L_j
\right]\\
&+T_{\mathrm{verify}}.
\end{aligned}
}
```

If independent shots can be freely distributed among compatible processors, replace the quantum term in each stage with

```math
\left\lceil\frac{S_jR_j}{P_j}\right\rceil\tau_j.
```

Heterogeneous durations or overlapping tasks require a dependency-aware capacity-constrained schedule. Adaptive stages cannot be parallelized as though their future inputs were known in advance.

```math
\begin{aligned}
1\le P_j&\le\lfloor Q/w_j\rfloor,\\
A_{\mathrm{shots}}&=\sum_{j=1}^{J}S_jR_j,\\
G_{\mathrm{total}}&=\sum_{j=1}^{J}S_jR_jG_j,\\
D_{\mathrm{peak}}&=\max_{1\le j\le J}D_j.
\end{aligned}
```

The gate and shot sums assume homogeneous circuits within each stage. For a purely classical execution with no quantum stages, define the peak quantum depth and total quantum gates to be zero.

| Symbol | Meaning and units |
|---|---|
| $J$ | Number of scheduling stages, including retries and unsuccessful attempts. |
| $S_j$ | Independent circuit instances in stage j, before shot repetitions. |
| $R_j$ | Shot repetitions per circuit. Stochastic phase samples are independent data, not majority votes on a deterministic bit. |
| $P_j$ | Achievable parallel capacity, also constrained by connectivity, mapping, control electronics and hardware availability. |
| $Q,w_j$ | Available qubits and qubits required per circuit, including ancillas and error-correction overhead where applicable; both measured in the same class of qubits. |
| $\tau_j$ | Seconds per shot, including gates, measurement, feedforward and reset assigned to that shot. |
| $T_{\mathrm{prep}}$ | Initial classical preprocessing and data construction time, in seconds. |
| $T_{c,j}$ | Classical reconstruction, arithmetic and adaptation time in stage j, in seconds. |
| $L_j$ | Additional queue, transfer, scheduling or compilation latency in seconds, excluding costs already counted elsewhere; distinct from Fermat endpoint L. |
| $T_{\mathrm{verify}}$ | Final exact verification time, in seconds, if not counted elsewhere. |
| $G_j,G_{\mathrm{total}}$ | Elementary gates per circuit and total executed gates, for a specified gate library. |
| $D_j,D_{\mathrm{peak}}$ | Coherent depth per circuit and maximum coherent depth, in specified gate layers. Coherent duration can be tracked separately. |
| $A_{\mathrm{shots}}$ | Total individual shots, not the number of IBM jobs. |

### 3. Reliability and ideal complexity

A conservative global error budget, for a bounded execution trajectory with conditional full-shot deviation bounds, is

```math
\boxed{
\sum_{j=1}^{J}
(\epsilon_j+S_jR_j\eta_j)\le\delta.
}
```

| Symbol | Meaning |
|---|---|
| $\epsilon_j$ | Ideal conditional failure probability of the entire stage's reconstruction and repetition policy. |
| $\eta_j$ | Upper bound on conditional total variation distance of a full physical shot from its ideal distribution. |
| $\delta$ | Allowed global failure probability, including inconclusive termination. |

A physical gate error rate does not directly establish η_j. For deterministic Boolean decisions with independent per-shot error bounded by p_j < 1/2, an odd number of repetitions has majority error bounded by

```math
\Pr(\mathrm{wrong\ majority})
\le \exp[-2R_j(1/2-p_j)^2].
```

This rule is not directly applicable to stochastic phase estimation.

The independent audit proves that for the single-phase route, with k ≥ 2 budgeted samples and t ≥ 2 precision padding bits,

```math
\boxed{
P_{\mathrm{failure,ideal}}
\le 4(3/4)^{k-2}
+\frac{k}{2(2^{t-1}-1)}.
}
```

The first term bounds failure to saturate the group exponent; the second bounds incorrect finite-precision denominator reconstructions. Choose k and t to satisfy the ideal error budget. At fixed ideal failure tolerance, k and t are O(1) with respect to n. For a concrete circuit, allocate additional portions of the error budget to approximate rotation synthesis, physical noise and any other implementation errors.

Assuming uniform reversible modular multiplication with O(n²) bounded-arity gates and linear logical workspace, the audited ideal complexity is

```math
\boxed{
\begin{aligned}
G_Q&=O(n^3),\\
S_{\mathrm{ideal}}&=O(1),\\
w_{\mathrm{logical}}&=O(n).
\end{aligned}
}
```

These are gate, session and logical-width upper bounds for each promised input at fixed failure tolerance. A constant number of sessions does not imply constant coherent depth. The exponential-memory classical simulator and the current IBM compiler have different costs and do not realize these bounds as physical performance measurements. See [the scientific audit](AUDITORIA.md) for the proof and arithmetic synthesis accounting.

### 4. Global optimization objective

```math
\boxed{
\begin{aligned}
&\min_{\mathrm{adaptive\ policy}}T_{\mathrm{CEC}}\\
&\Pr(\mathrm{verified\ proper\ factor})\ge1-\delta,\\
&w_j\le Q,\qquad D_j\le D_{\mathrm{allowed},j},\\
&\sum_{j=1}^{J}(\epsilon_j+S_jR_j\eta_j)\le\delta.
\end{aligned}
}
```

The constraints include all resource feasibility and scheduling dependencies. D_allowed,j is a design coherence limit measured in the same units as D_j. A valid singleton Fermat progression permits final verification, while a proper gcd may terminate earlier. For random costs, minimize expected time under a bounded-failure policy and also report a cost bound or quantile. Charge all abstentions, restarts, unsuccessful samples and classical processing.

### 5. Resource comparison and scientific scope

The reproducible control N = 31877, seed 11, global ideal tolerance δ = 0.1, verifies the factorization 127 × 251 with both controllers.

| Controller | Sessions used | Controlled multiplication blocks per session | Total blocks |
|---|---:|---|---:|
| Joint-phase controller | 2 | 50, 47 | 97 |
| Audited single-phase controller | 1 | 35 | 35 |

**63.92% fewer controlled multiplication blocks** in this particular ideal comparison. The same small domain also admits six classical integer-square-root checks after applying parity. The control validates the adaptive mechanism, not an end-to-end quantum advantage.

The cubic ideal gate bound matches the asymptotic gate-count scale of conventional Shor order finding under quadratic-cost reversible multiplication and fixed failure tolerance. The master equation makes partial resource comparisons explicit: a later CEC session uses fewer controlled blocks than a fixed reference of b blocks whenever m_j < b. This excludes no acquisition costs from a full comparison: charge the earlier sessions, acquisition of M_j, compilation, physical errors, repetitions and classical processing. A reduction of blocks is not automatically a reduction in native coherent depth.

Compare with optimized Shor, Ekerå–Håstad and Regev under matched input promises, success probability, gate libraries, arithmetic and physical resource accounting. No general end-to-end superiority, physical QPU success, or practical RSA-scale factorization is claimed. See the [independent audit](AUDITORIA.md) for literature, proof details and counterexamples.

## Local execution

From the repository root, using Python 3.11 or 3.12:

```sh
python -m pip install -r spectral/requirements.txt
python -m demo.run 10001 --known-composite
OPENBLAS_NUM_THREADS=1 python -m recursive.orden 31877 --seed 11 --delta 1/10
OPENBLAS_NUM_THREADS=1 python recursive/congruencias.py 31877 --seed 11
OPENBLAS_NUM_THREADS=1 python -m recursive.controles
```

The composite-input promise guarantees a divisor only within the full divisor domain. The spectral promise additionally restricts the input family. None of these commands supplies p, q or their multiplicative orders to the controller. Every returned factor is verified exactly. An inconclusive result leaves the factorization unresolved.

## Components and costs

| Component | What it computes | Dominant cost or constraint |
|---|---|---|
| [Intervals](cec_factor/) and [demo](demo/) | Exact ideal existence decisions on four-position blocks and binary localization | Potentially exponentially many positions; classical preprocessing already allows each block to be decided. |
| [Invariants](invariants/) | Interval products, gcd, smoothness thresholds and trace identities | An arbitrary interval gcd detects nonunits; a prefix identifies the least prime factor. |
| [Spectral order finding](spectral/) | Iterative phase estimation of a powered base and denominator accumulation | Successful factor separation depends on the base. |
| [Joint-phase congruences](recursive/congruencias.py) | Two phases on a shared coherent work register | Complete reset is valid only after the pair. |
| [Order congruences](recursive/orden.py) | One phase followed by classical reconstruction using Euler's totient | Complete reset after each sample; the delta option sets the ideal failure budget for the entire attempt. |
| [Resource model](resource_model/) | Stage scheduling and Boolean-decision error accounting | Requires explicit capacity, duration, dependency and error assumptions. |
| [IBM integration](ibm_experiment/) | Dynamic circuit for fixed-base order estimation, resource planning and noise simulation | Local compilation checked; full adaptive physical QPU execution remains pending. |

## Mathematical status

The single-phase controller maintains the invariant that M divides the square-group exponent on a correctly reconstructed history. Finite-precision samples can yield incorrect constraints. The controller limits attempts and restarts its accumulator when a constraint is empty or exact verification fails. A returned proper factor pair is always verified independently. Only classical information survives between independent sessions.

For exact binary existence decisions, a positive domain with C candidates can be reduced to one in at most ceil(log₂ C) decisions. This counts oracle queries, not the cost of evaluating the oracle. The bounded interval route can still take exponential work. The nine-wire CRT kernel is a particular small circuit, not a project-wide width constraint.

The short-discrete-log branch is an open research direction: fixed-dimensional integer programming can find feasible points in its constraints, but a polynomial high-probability bound on the size of the candidate list and the cost of obtaining useful samples still needs proof. The two-phase construction is preserved as a reference, while the audited single-phase controller is the preferred spectral route.

## Verification and controls

```sh
export OPENBLAS_NUM_THREADS=1
python -m unittest discover -s tests -v
python -m unittest resource_model.test_model demo.test_demo -v
python -m unittest discover -s invariants -v
python -m unittest discover -s spectral -v
python -m unittest discover -s recursive -v
python benchmark.py
python -m pip install -r ibm_experiment/requirements-ibm.txt
python -m unittest discover -s ibm_experiment -v
python ibm_experiment/ruido.py
python ibm_experiment/ejecutar.py --modo plan --n 10001 --semiprime
```

The independent audit reported 43 passing local tests, including new regression tests for budget accounting and incomplete spectral measurements. The single-phase example with seed 11 requires one 35-bit phase session at delta = 1/10. Seed 34 illustrates a two-session contraction from six candidates to two and from 35 controlled blocks to 32. These are small ideal numerical controls. The noise simulations are not calibrated to physical hardware: for N = 10001, uniformly random measurements gave 9/30 verified factors, compared with 10/30 at the highest simulated block-noise setting. This negative control is essential to interpreting the results.

The IBM integration was compiled locally in the audited SDK environment. A physical experiment using your own credentials is described in the [IBM integration guide](ibm_experiment/README.md). Repository tests can run without submitting physical jobs. Remote dry-run placeholder data must not be interpreted as physical measurements.

See [GitHub Actions](https://github.com/luiscnoguera/CEC-Factoring/actions) for reproducibility checks. The full audit, including proofs and corrections, is preserved in [AUDITORIA.md](AUDITORIA.md), in its original language. Technical filenames and command-line flags are preserved to keep the existing implementation reproducible.

## Selected references

- [Shor — Polynomial-Time Algorithms for Prime Factorization and Discrete Logarithms on a Quantum Computer](https://arxiv.org/abs/quant-ph/9508027)
- [Beauregard — Circuit for Shor's algorithm using 2n+3 qubits](https://arxiv.org/abs/quant-ph/0205095)
- [Ekerå and Håstad — Quantum algorithms for computing short discrete logarithms and factoring RSA integers](https://eprint.iacr.org/2017/077)
- [Ekerå — On the success probability of quantum order finding](https://arxiv.org/abs/2201.07791)
- [Dieulefait and Jiménez Urroz — Related recovery of Euler's totient from orders](https://doi.org/10.1007/s11128-025-05008-w)
- [Regev — An Efficient Quantum Factoring Algorithm](https://arxiv.org/abs/2308.06572)
- [Lenstra — Integer programming with a fixed number of variables](https://doi.org/10.1287/moor.8.4.538)

CEC studies the integration of established mathematical and quantum primitives through adaptive existential compaction and explicit resource optimization. It does not claim priority for these primitives.
