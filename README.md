# CEC-Factoring — Quantum Existential Compaction

**An adaptive quantum factoring research framework combining certified algebraic compaction, reusable spectral evidence, modular reversible arithmetic, and resource optimization, with a Lean-verified deterministic core.**

CEC preserves classical evidence across complete quantum resets, verifies modular relations, uses certified information to contract future order bounds, and returns factors only after exact verification. Its modular design supports several acquisition and arithmetic backends and a measured per-phase resource selector. The project is a research implementation; its formal guarantees have explicit scope and its physical advantage remains unestablished.

## Factoring and arithmetic

| Entry point | Contract |
|---|---|
| [General spectral splitter](recursive/general.py) | Returns a proper divisor of a promised composite or abstains. Handles even inputs, prime powers, products with several prime factors, and uneven semiprimes. |
| [Totient quotient](recursive/totient.py) | Factors two distinct odd primes with no balance promise. |
| [Short reset sessions](recursive/short_split.py) | Uses three independent phase measurements at a time on the same base. It trades more total arithmetic for a shorter coherent session when the order bound is sufficiently large. |
| [Certified acquisition](certified/controller.py) | Verifies proposed relations, initializes the spectral splitter from an exact exponent divisor, and optionally selects arithmetic separately for each adaptive phase. |
| [Multidimensional reference](certified/pooled.py) | Generates a uniform-grid Fourier circuit with one recycled control and pools compatible readouts to propose short relations. Its exponential simulation and empirical recovery rates apply to small instances. |
| [Block-oracle and Fermat experiments](cec_factor/) | Search a public domain and export small OpenQASM fixtures. The classical preparation and search can require exponential work. |
| [Balanced spectral references](recursive/README.md) | Retains the one-phase congruence and the original joint-phase reference under the balance promise. |
| [Classical interval decisions](invariants/interval_linear.py) | Verifies existence or absence of a divisor in a supplied interval. Worst-case work is exponential. |

All circuit generators preserve padded inputs and clean the work registers. The following bounds count bounded-arity logical gates for the constant-session general splitter, at fixed ideal failure tolerance. The arithmetic width includes its work registers. Circuit generation and statevector simulation are separate classical costs.

| Arithmetic backend | Gates for the ideal splitter | Logical width |
|---|---:|---:|
| [Reusable modular shifts and adds](arithmetic/narrow.py) | $O(n^3)$ | $O(n)$ |
| [Explicit Bennett Karatsuba](arithmetic/circuit.py), with Barrett or [Montgomery reduction](arithmetic/montgomery.py) | $O(n^{1+\log_2 3})$ | $O(n^{\log_2 3})$ |
| [Original exact NTT](arithmetic/ntt.py) | $O(n^2\log^2 n)$ | $O(n\log^2 n)$ |
| [NTT with public spectra and Karatsuba field words](arithmetic/ntt.py) | $O(n^2(\log n)^{\log_2 3})$ | $O(n(\log n)^{\log_2 3})$ |
| [NTT with reusable butterfly scratch](arithmetic/streamed_ntt.py) | $O(n^2(\log n)^{\log_2 3})$ | $O(n)$ |

The new NTT width bound is for public-constant modular multiplication, as used in the spectral route. Gidney's published linear-workspace Karatsuba construction supplies a separate theoretical $O(n^{1+\log_2 3})$ gate bound with $O(n)$ width. The fastest implemented asymptotic upper bound here still has a logarithmic exponent greater than one. Resource counts for synthesized circuits and control experiments are in [the reproducible results](examples/research_modular.json). The Qiskit checks include logical basis translation without physical routing and an existing fake-backend test. The review includes zero physical executions.

## Master equation

Let $E$ be the exponent of the square subgroup modulo an odd $N$, $H$ a basis of checked relations, $M_c$ a certified divisor of $E$, and $M_s$ the separate spectral accumulator. Initialize $M_s=M_c$. The unknown $E$ appears only in the proof. For a public unit dictionary define $f(z)=\prod_i b_i^{2z_i}\bmod N$. A new coordinate view $A$ transports the represented relations by preimage.

```math
\begin{aligned}
\mathcal R &= H\mathbb Z^{\mathrm{rank}(H)}\subseteq \ker f, &
\mathcal R_A &= \{z:Az\in\mathcal R\}, &
(\mathcal R_A)_B &= \mathcal R_{AB},\\
M_c' &= M_c s,\qquad s\mid E/M_c, &
d_i' &= d_i/\gcd(d_i,M_c), &
d_{\mathrm{view}} &= d-r+\#\{i\le r:d_i'>1\}.
\end{aligned}
```

Here $d_i$ are the positive Smith invariants of $H$ with rank $r$ and dictionary size $d$. A certified axis with $d_i'=1$ can be dropped. Coefficient size and the loss of small generator bases can offset the smaller dimension. On exact spectral histories the next upper bound is $\lfloor (N-1)/(2M_s)\rfloor$. For $N=pq$ with distinct odd primes, the quotient route additionally uses $D=2M_s\gcd(2M_s,N-1)$, where $D\mid\varphi(N)$. At $M_s=E$, $D=\varphi(N)$ and solving one quadratic verifies the factors.

For a finite action library and a transition model conditional on full classical history $h$, label a policy by additive resources $X$ (time, gates, sessions and classical work), peak resources $P$ (coherent depth and assigned width), and probability $F$ of abstaining. Compose an action $a$ with its continuation over readouts $y$.

```math
\begin{aligned}
X(h)&=c(h,a)+\sum_y p(y\mid h,a)X(hy),\\
P(h)&=\max\bigl(P_a,\max_{y:p(y\mid h,a)>0}P(hy)\bigr),\\
F(h)&=\sum_y p(y\mid h,a)F(hy),\\
\pi^\star &\in \arg\min_{\pi:\ F_\pi\le\delta,\ P_\pi\le P_{\max}}\mathbb E_\pi[T].
\end{aligned}
```

The peak is componentwise. Parallel actions first need a capacity-constrained schedule. The executable implements an adaptive per-phase Pareto selector on generated circuits and explicit logical constraints, with generation and selection time measured separately. It supports an injected executor, or runs the classical reference. Unknown cost coordinates exclude plans that cannot justify a constraint. The global equation is a finite-horizon specification. A publicly computable optimal transition model and a polynomial-size global policy frontier remain open. [Scheduling and proofs](OPTIMIZATION.md) · [Review and results](RESEARCH.md)

### Stage scheduling and total execution time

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

### Reliability budget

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


The phase selector's `limits` apply to each individual phase, not cumulative run-wide gate or session budgets. The returned aggregate resource counters describe the completed acquisitions; a constrained abstention has no guarantee of reaching the unconstrained failure target. The stage timing model is a scheduling identity under its stated assumptions, not a measurement of hardware duration. Earlier balanced-specialization definitions and resource derivations remain available in [the previous audited README](https://github.com/luiscnoguera/CEC-Factoring/blob/f63c2c374cd3db543bec695086c66ff18afd1447/README.md).

## Formal verification in Lean 4

The [formal mathematics module](formal/CEC.lean) machine-checks the deterministic algebraic core: relation preimages and verified lifting, minimal modular orders and their powered residual periods, certified exponent updates, public-bound contraction, semiprime totient amplification and saturation, and exact proper-factor extraction. It also checks the numerical acquisition-cap and padding inequalities. These theorems have explicit hypotheses and do not assume the factorization is known to the executable controller.

Run `lean -DwarningAsError=true formal/CEC.lean` using the pinned toolchain in [lean-toolchain](lean-toolchain). [GitHub Actions](.github/workflows/lean-formal.yml) checks the proofs and records their foundational dependencies. [The theorem map and verification boundary](formal/README.md) distinguish kernel-checked algebra from the existing mathematical and experimental evidence for circuit synthesis, probabilistic recovery, complexity and implementation. No end-to-end formal verification of the entire factoring algorithm is claimed.

## Scientific antecedents and attribution

CEC is a research framework for adaptive quantum factoring, not a claim to have invented the individual algebraic identities or the constituent factoring algorithms. Its specific research question is whether partial spectral information and independently verified relations can be combined into a persistent classical state that reduces the cost of subsequent acquisitions under a common resource policy.

| Established antecedent | Relevance to CEC |
|---|---|
| [Shor (1994/1997)](https://arxiv.org/abs/quant-ph/9508027) | Quantum order finding, Fourier sampling and extraction by nontrivial square roots of unity. |
| [Sutherland (2007), *Order Computations in Generic Groups*, Algorithm 8.1 and Lemma 8.2](https://math.mit.edu/~drew/sutherland-phd.pdf) | Direct precedent for powering each new group element by an accumulated exponent divisor and multiplying that divisor by the residual order; also analyzes exponent saturation in generic abelian groups. CEC does not claim this update as new. |
| [Dieulefait and Urroz (2024/2025), *Computing φ(N) for an RSA module with a single quantum query*](https://doi.org/10.1007/s11128-025-05008-w) ([preprint](https://arxiv.org/abs/2406.04061)) | Lemma 3.3 and Corollary 3.4 give the totient amplification identity and divisor construction used by the semiprime route. |
| [Ekerå (2020)](https://arxiv.org/abs/2007.10044) and [Ekerå–Håstad (2017)](https://arxiv.org/abs/1702.00249) | Factoring from a random order and short discrete logarithms, respectively. |
| [Regev (2023)](https://arxiv.org/abs/2308.06572), [Ragavan–Vaikuntanathan (2023)](https://arxiv.org/abs/2310.00899) and [Pilatte (2024)](https://arxiv.org/abs/2404.16450) | Multidimensional relation acquisition, memory-efficient Fibonacci exponentiation, robustness and unconditional guarantees for the corresponding multidimensional construction. |
| [Gidney (2019)](https://arxiv.org/abs/1904.07356) | Linear-space reversible Karatsuba arithmetic. Smith and Hermite forms, LLL, Montgomery/Barrett reduction, NTT, semiclassical Fourier feedback and Pareto optimization are also established techniques. |

The candidate CEC-specific contributions are the integration of partial phase denominators with adaptive residual precision, the transfer of certified (possibly rank-deficient) relations into scalar spectral initialization, the separation of exact certificates from tentative spectral estimates, and the joint resource policy over interchangeable acquisition and arithmetic modules. These are implemented or specified to different degrees in this repository. Scientific priority for this particular integration has not been established; an end-to-end performance advantage over leading factoring algorithms has not been demonstrated.

Lean verifies the stated deterministic algebraic contracts, including classical identities that predate CEC. Formal verification establishes correctness under explicit hypotheses, not novelty, quantum speedup or correctness of every implementation. See [the formal theorem map](formal/README.md) and [the optimization review](RESEARCH.md).

## Reproduction

```sh
python -m pip install -r certified/requirements.txt
export OPENBLAS_NUM_THREADS=1
for suite in tests resource_model demo invariants spectral recursive arithmetic certified; do
  python -m unittest discover -s "$suite" -v || exit
done
python -m certified.research_benchmark
python -m recursive.totient 1067
python -m recursive.short_split 1067
python -m arithmetic.circuit 35 2
python -m cec_factor 5959 --known-composite
```

The optional IBM SDK checks are run with `python -m pip install -r ibm_experiment/requirements-ibm.txt` and `python -m unittest discover -s ibm_experiment -v`. The default simulator uses exponentially many amplitudes in the input bit length. The test seeds and factor fixtures are used to reproduce or verify results and are never supplied to a factoring controller as hidden factor data.

```python
from certified.controller import planned_split

factor, resources = planned_split(
    35, seed=2,
    limits={"width": 200},
    backends=("karatsuba", "narrow", "montgomery"),
)
assert factor is None or 1 < factor < 35 and 35 % factor == 0
```

[Certified lattice proofs](certified/README.md) · [General guarantee](GENERAL.md) · [Short-session proof and sampling limits](PHASE.md) · [Interval projection](INTERVAL.md) · [Historical audit](AUDITORIA.md) · [Scientific baselines](COMPARISON.md) · [IBM experiments](ibm_experiment/README.md)
