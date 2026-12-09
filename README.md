# CEC-Factoring — Quantum Existential Compaction

**Compact the mathematical domain, acquire information through quantum interference, retain it classically, and adapt the next independent circuit.**

CEC (Compactación Existencial Cuántica) is a hybrid research framework for integer factorization. It combines exact existential decisions, binary interval refinement, modular sieves, multiplicative-group invariants, joint phase estimation, and verified classical reconstruction. The objective is to minimize end-to-end resources, particularly the longest coherent session, rather than to minimize qubits or circuit calls in isolation.

**There is no fixed qubit-width limit.** Width, ancillas, circuit depth, number of independent executions, precision, and classical work are optimization variables. A complete quantum session may be reset while its classical information is retained; the work register must remain coherent during operations that need a shared eigenstate.

**Research status:** exact arithmetic and bounded-circuit identities are proved and tested; the recursive spectral algorithm has a conditional polynomial ideal gate bound for a specified semiprime family. Small ideal simulations and uncalibrated noise simulations are available. No end-to-end advantage over optimized Shor or Ekerå–Håstad, physical QPU success, or practical RSA-scale factorization has been established.

## Quick start

```sh
git clone https://github.com/luiscnoguera/CEC-Factoring.git
cd CEC-Factoring
python -m demo.run 10001 --known-composite
python -m pip install -r spectral/requirements.txt
python recursive/congruencias.py 31877 --seed 11
```

The first command runs a bounded exact existential simulator and returns 73 × 137. The second experiment assumes that N is a product of distinct odd primes p<q<2p; it obtains modular constraints from simulated joint phase measurements, without supplying the factors or order to the controller. The examples are small numerical controls, not hardware demonstrations.

## 1. The CEC master equation

The computational state at stage j includes the candidate set, its arithmetic representation, the accumulated congruence, the group image and the evidence collected so far. The central algebraic update, for a valid newly recovered quotient residue b_j modulo s_j, is

$$
\begin{aligned}
d&=c_j+M_j k_j, & k_j&\equiv b_j\pmod{s_j},\\
c_{j+1}&=c_j+M_jb_j, &M_{j+1}&=M_js_j,\\
C_{j+1}&\le \left\lceil C_j/s_j\right\rceil, &
r_{j+1}&=r_j/\gcd(r_j,s_j).
\end{aligned}
$$

Here C_j counts a contiguous domain in the current quotient coordinate; arbitrary sparse sets require exact rank counting. The order equation applies to the same group element raised to the new power. For fresh bases, the group exponent, rather than the previous individual order, gives the uniform bound. A newly supplied congruence in the original coordinate must instead be combined using generalized CRT, with effective modulus lcm(M_j,s_j), not necessarily their product. Constraints inferred from noisy or finite-precision quantum outcomes are probabilistic; exact verification of a recovered factor is mandatory.

For a stage-barrier schedule of equal-duration independent circuit executions within each stage, the nominal time is

$$
\boxed{
T_{\rm CEC}=T_{\rm prep}
+\sum_{j=1}^{J}\left[
\left\lceil\frac{S_j}{P_j}\right\rceil R_j\tau_j
+T_{c,j}+L_j\right]+T_{\rm verify}
}
$$

with
$$
P_j\le\left\lfloor Q/w_j\right\rfloor,\qquad
A_{\rm shots}=\sum_{j=1}^J S_jR_j,\qquad
D_{\rm peak}=\max_j D_j.
$$

This time identity is an ideal schedule accounting model, not a universal wall-clock prediction. It assumes no overlap between the listed classical and quantum costs, equal shot duration within a stage, usable parallel capacity P_j>=1, and stage barriers. Unequal circuits or partially overlapping classical work require a dependency-aware critical-path schedule. If the stopping time is random, report its distribution or expectation and a separate high-probability bound; charge unsuccessful attempts, restarts and verification.

### Meaning of every term

| Symbol | Meaning and units |
|---|---|
| N | Integer to factor. |
| n | bit_length(N), not the numerical magnitude N. |
| d | Unknown integer coordinate (e.g. the offset of a Fermat coordinate). |
| c_j | Canonical residue of d modulo M_j, 0<=c_j<M_j. |
| M_j | Accumulated effective congruence modulus. It counts actual recovered constraints, not desired bits. |
| k_j | Remaining unknown quotient (d-c_j)/M_j. |
| b_j, s_j | New residue and modulus in the quotient coordinate; s_j=1 gives no contraction. |
| C_j | Exact number of candidate positions still represented. |
| r_j | Multiplicative order of the current group element; unknown in general. |
| Lambda | Exponent of the original square subgroup, used in the proof, not an algorithm input. |
| B_j | Public upper bound for the remaining order, used to select phase precision. |
| K | Number of adaptive localization decisions (at most ceil(log2 C) for exact bisection with a positive promise). |
| J | Number of sequential scheduling stages, including all retries and dependent substeps; generally not K. |
| Q | Usable physical qubits available to the experiment. |
| w_j | Total mapped qubits required by one circuit, including arithmetic ancillas and any error-correction overhead; distinguish abstract register width from physical width. |
| P_j | Achievable number of simultaneous independent circuits. Connectivity, crosstalk, control electronics and allocation may reduce it below floor(Q/w_j). |
| D_j | Coherent circuit depth in specified gate layers (or its separately reported duration). It is not total gate count. |
| G_j | Number of elementary gates per circuit. |
| S_j | Independent circuits or required independent samples within stage j, excluding the R_j repetitions of each. |
| R_j | Shot repetitions per circuit in the stage. A spectral sample is stochastic, so its repetitions are separate data, not votes on a deterministic bit. |
| tau_j | Time per shot including all within-shot gates, feedforward, readout and reset. |
| T_prep | Classical preprocessing and circuit construction time, including tables and sieves. |
| T_c,j | Classical decoding, CRT, rank computation, arithmetic and circuit adaptation at stage j. |
| L_j | Non-overlapping queue, transfer, scheduling and compilation overhead not already charged elsewhere. |
| T_verify | Final exact verification time, not already charged in other terms. |
| A_shots | Total individual shots; not the number of jobs or circuit descriptions. |
| eta_j | Conditional total variation distance of a complete physical sample from its ideal distribution. |
| epsilon_j | Ideal conditional probability of an incorrect stage result, including finite precision and decoding. |
| delta | Allowed total failure probability, including inconclusive termination. |

For a fixed bounded schedule, if each stage consumes S_j R_j independently reset samples (or has a conditional distribution bound for each sample), a conservative error budget is

$$
\sum_{j=1}^J\bigl(\epsilon_j+S_jR_j\eta_j\bigr)\le\delta.
$$

Here epsilon_j must already include the ideal failure of the entire stage's decoding/repetition policy, and eta_j must bound each conditional full-shot distribution. Union bounds or a sequential coupling establish the inequality; independence across stages is not required for such conditional bounds. If only S_j full batches are compared, use a validated batch-level eta_j instead. Neither gate error rates nor observed shot agreement alone establish eta_j.

For a deterministic Boolean segment with independent shot error at most p_j<1/2, an odd number R_j of repetitions gives

$$
\Pr(\text{wrong majority})\le
e^{-2R_j(1/2-p_j)^2}.
$$

For at most A such Boolean decisions, the sufficient uniform choice is
R>=ceil(ln(A/delta)/(2(1/2-p)^2)), rounded up to an odd integer. This formula does not apply to a stochastic phase sample without a separate estimator proof.

The optimization objective is to minimize T_CEC, subject to a verified solution (or a separately accounted inconclusive outcome), w_j<=Q, a feasible coherent-duration budget per session, and the global error budget. A constant number of bits eliminated per round is an optional scenario, not a theorem.

## 2. Exact existential localization and arithmetic compaction

For a known positive ordered domain of C positions, ask whether the left half contains a witness. If yes retain that half; otherwise retain the right half. By induction a witness survives and the remaining count after k exact decisions is at most ceil(C/2^k). Therefore K<=ceil(log2 C). A singleton with a positive promise requires no further decision; if the initial promise is unknown, charge an initial existence query. This counts decisions, not the work required to answer them.

For odd N, use the Fermat representation N=a²-b², where a=(d+N/d)/2 and b=(N/d-d)/2 for an odd factor d<=sqrt(N). The function g(d)=(d+N/d)/2 is strictly decreasing on (0,sqrt(N)]. A half-open divisor interval with smallest/largest odd members l,u maps exactly to the integer interval [max(ceil(sqrt(N)),ceil(g(u))), floor(g(l))+1). A true square difference yields a factor in the original interval.

Retain residues a for which a²-N is a square modulo each selected pairwise coprime modulus. For an odd prime ell not dividing N, counting solutions of (a-b)(a+b)=N over the finite field gives ell-1 ordered pairs, with 1+Legendre(N,ell) pairs having b=0. Hence the exact number of allowed a residues is (ell+Legendre(N,ell))/2. The Chinese remainder theorem multiplies local survivor densities over a complete period W. If A is the sorted residue set, the exact rank is

$$
F(x)=\lfloor x/W\rfloor |A|+\#\{a\in A:a<x\bmod W\}.
$$

An interval [l,u) contains F(u)-F(l) survivors. A fixed wheel does not change an exponential worst-case scan into a polynomial one. Expanding the wheel may itself be expensive.

A bounded Boolean kernel compares residual CRT words for up to four positions. Target-independent deduplication and at most three distinguishing anchors ensure that each segment has at most one marked index and that all positive segments refer to the same index. A single Grover iteration is exact in the four-position, zero-or-one-mark promise. The kernel uses nine abstract wires and at most 125 abstract gates per segment; this is one small implementation, not an architectural cap. Classical integer roots and residue preparation are charged; this small kernel is not a general quantum speedup.

For interval products, define P_N(I)=product_{x in I} x mod N and G_N(I)=gcd(N,P_N(I)). A product in Z/NZ is a unit iff every factor is a unit. Thus G_N([2,t])>1 iff the least prime factor is <=t. For arbitrary intervals this detects a nonunit, not necessarily an actual divisor lying in the interval. The exact hereditary law is

$$
G_N(I)=\gcd(N,G_N(I_L)G_N(I_R)).
$$

If the left invariant is 1, the right inherits the parent's invariant. For distinct primes p<q, gcd(N,floor(sqrt(N))!)=p; the preparation cost remains the obstacle. Polynomial block products and multipoint evaluation (Pollard–Strassen) reduce the arithmetic work to roughly the square root of the interval length with fast polynomial operations, still exponential in n in the general case. A fixed-width circuit with polynomially many efficiently generated calls also admits polynomial classical simulation; width reduction alone is not evidence of advantage.

## 3. Spectral group invariants and recursive quotient construction

For a unit g and N=pq, Euler's theorem gives g^(p+q)=g^(N+1) mod N. The polynomial-time ideal theorem in this repository assumes distinct odd primes p<q<2p (the inputs do not include p or q).

Define
$$
a=(p+q)/2,\quad L=\lceil\sqrt N\rceil,\quad
U=\lfloor\sqrt{9N/8}\rfloor,\quad d=a-L.
$$

Because q/p<2, a lies in [L,U]. Maintain d=c+Mk and the invariant M|Lambda, where Lambda=lcm((p-1)/2,(q-1)/2) is the exponent of the square subgroup. Initially c=0,M=1. For a fresh unit g construct the public elements

$$
G=g^{2M}\bmod N,\qquad
H=g^{N+1-2(L+c)}\bmod N,\qquad H=G^k.
$$

The public bound B=floor((N-1)/(4M)) is valid for r=ord(G), since r divides Lambda/M and Lambda< N/4. For any group element of order r, ord(G^s)=r/gcd(r,s). This proves the contraction in the master equation when the constraints are correct.

Joint phase estimation of commuting multiplication operators for G and H, on the same work register initialized at |1>, gives latent phases j/r and jk/r mod 1, with j uniform in [0,r). Write j/r=u/s in lowest terms and the other phase as v/s. Then k≡v u^(-1) mod s (s=1 is uninformative). This extracts a residue without requiring the complete order beforehand. The register remains coherent across the two phase estimates; complete resets are sound between independent pairs. The controller updates c,M classically, then adapts the next circuit.

For precision padding t>=2, the sufficient phase budgets are
$$
m_1=\max(1,\lceil\log_2 B^2\rceil+t),\qquad
m_2=\operatorname{bitlength}(s)+t\quad(s>1).
$$

The Fourier tail bounds the ideal probability of an incorrectly reconstructed pair by 1/(2^(t-1)-1). For each missing prime-power component of Lambda, a fresh uniform unit and uniform latent index saturate that component with probability at least 1/4 in the exact reconstruction process: CRT gives a cyclic component of maximal size and the base and index each retain it with probability at least 1/2. Completion of all prime powers makes M=Lambda, which is at least the initial candidate count. A coupling up to the first decoding error gives, for k independent adaptively constructed pairs,

$$
\Pr(\text{failure})\le n(3/4)^k+
\frac{k}{2^{t-1}-1}.
$$

A proper classical gcd of a sampled base is also a valid terminal path. Choose k=ceil(log(2n/delta)/log(4/3)) and t=max(2,1+ceil(log2(1+2k/delta))) for the stated ideal failure target. See the detailed proof and independently reproducible tests in the technical files linked below. The finite-precision constraints are not unconditional certificates. Exact factor verification prevents false factors; abstention remains possible.

### Ideal complexity

Under an ideal reversible implementation using O(n²) elementary gates for a controlled constant modular multiplication, each joint pair requires O(n+t) such operations. For fixed delta, k=O(log n), t=O(log log n). Therefore

$$
\boxed{G_Q=O(n^3\log n)}
$$

for the promised semiprime family. The theoretical classical arithmetic/decoding is polynomial in the input and measurement lengths; the numerical statevector simulator itself uses exponential memory. The gate count does not bound physical runtime, required physical error correction or arbitrary-interval decision cost.

## 4. Short-session design within the same framework

The following research extension uses the same master equation; it is not a separate architecture or a deployed physical algorithm. For two exact independent latent indices j_1,j_2, lcm(r/gcd(r,j_1),r/gcd(r,j_2)) equals r/gcd(r,j_1,j_2). The chance of recovering the full order is product_{ell|r}(1-ell^-2)>=6/pi², conditional on correct denominator reconstruction.

Let m=ceil(log2 C) for the remaining quotient domain C>=2. A short-discrete-log Fourier experiment can form G^x H^y using power-of-two register ranges A=2^(1+m+ceil(m/2)) and W=2^ceil(m/2). Its abstract controlled-multiplication budget per independent short session is

$$
D_{\rm blocks}=1+m+2\lceil m/2\rceil.
$$

Two independent sessions give constraints of the form
$$
0\le k<C,\qquad
-T\le j_i k-(A/W)v_i-Az_i\le T,\quad i=1,2,
$$
with T=A/(2W). This is integer feasibility in three variables (k,z_1,z_2). Lenstra's fixed-dimensional integer-programming theorem gives a polynomial theoretical decoder via interval bisection, with a bounded candidate list and exact factor verification. The probability guarantee for the short branch requires a sufficiently large group order (no wraparound of the relevant exponent range); a bounded joint-phase branch addresses small orders. The local experimental decoder uses LLL and guarded exact lattice enumeration, not an implementation of Lenstra. Its worst-case polynomial cost is not established. The experimental short-session code is not yet merged into the public execution paths; the current public recursive program implements the joint-phase theorem in Section 3.

On a correct quotient contraction with s>=2, C shrinks by at least a factor of two up to rounding, the square-group image exponent divides by s, and the upper phase budget based on B decreases. The short-session block budget decreases with m, while m remains positive. A round with s=1 need not progress; precision padding, branch selection, repeat counts, compilation, and the fact that fresh bases can have different orders must be charged. Splitting one session into two reduces peak coherent work but can increase total work.

## 5. Comparison with Shor: where a resource advantage is established

A comparison must specify the implementation, promise on inputs, precision, error probability, reversible arithmetic, native gate set, width, and what cost is being measured.

| Method | Ideal gate-count scale / scope |
|---|---|
| Exhaustive trial division | Exponential in n (O(2^(n/2)) candidate tests). |
| Classical Pollard–Strassen | Approximately 2^(n/4) up to polylogarithmic factors for balanced-size searches. |
| Conventional Shor order finding with quadratic-cost arithmetic | O(n³) gates per standard phase sample; order reconstruction and success policy must also be counted. |
| Beauregard's Shor construction | O(n³ log n) elementary gates, O(n³) depth, 2n+3 logical qubits. |
| CEC recursive spectral route | O(n³ log n) ideal gates for fixed delta, distinct odd p<q<2p, quadratic-cost controlled multiplication. |
| CEC short-session design | Adaptive coherent-block budget; theoretical decoder and local prototype must not be conflated with compiled hardware performance. |

CEC's gate upper bound is in the same polynomial regime, not proof that its worst case is equal to or better than optimized Shor. Short discrete logarithms, recycled phase controls and multi-sample order reconstruction also have established antecedents.

### Case A — fewer controlled multiplications per phase sample (verified small controls)

For standard order finding with only the bound r<=N-1, the sufficient precision is ceil(log2((N-1)^2)). For the squared-base path in this repository, ord_N(g²)<N/4 for distinct odd primes, so B=floor((N-1)/4) is a valid tighter bound. With the same zero additional padding, one controlled multiplication is budgeted per phase bit.

| N | Standard uncompressed bound | CEC squared-base bound | Fewer blocks per sample | Verified factors |
|---:|---:|---:|---:|---|
|10001|27|23|14.81%|73 × 137|
|10403|27|23|14.81%|101 × 103|
|9797|27|23|14.81%|97 × 101|
|9991|27|23|14.81%|97 × 103|

The recorded ideal seeded spectral runs use two phase samples each. The comparison is against a specified uncompressed Shor phase schedule, not measured Shor end-to-end performance or equal overall success rates. A Shor implementation may use the same squared-base preprocessing. See spectral/results.txt. With padding t on both schedules the absolute reduction remains four blocks, but the relative percentage changes. This is a verified reduction of a sufficient coherent-work budget, not a novelty claim.

### Case B — adaptivity after recovering congruences

In the public recursive simulation for N=31877, seed 11, the first pair recovers modulus 9, reducing 11 candidates to 2. The next pair finishes at accumulated modulus 7875 and verifies 127 × 251. The first-phase precision falls from 32 to 26 bits. The second-phase count rises from 10 to 16; thus the actual full pairs both use 42 controlled multiplications. This example demonstrates adaptive contraction, not a reduction of total work or a win over Shor.

In the private short-session prototype, the same small input reaches a final quotient domain of two candidates and uses a short Fourier budget of four controlled multiplications per session. The order-testing branch and previous work must still be paid. The two short sessions alone use eight blocks. This is a local numerical research result, not a public hardware run; the public repository does not yet implement that branch.

### Case C — conditional large-domain crossover

For an n-bit balanced semiprime, if a correct accumulated modulus satisfies M>=2^b, then B<2^(n-2-b). For n-2-b>=1 the worst-case joint-phase block budget is at most 3(n-2-b)+2t (with the stated phase convention). Compare a conventional fixed 2n+t phase schedule using the same padding t per phase. With n=2048 and t=6:

| Accumulated bits b (assumed) | Fixed reference blocks | CEC subsequent joint-pair upper bound | Reduction |
|---:|---:|---:|---:|
|768|4102|3846|6.24%|
|900|4102|3450|15.89%|

These are conditional mathematical scenarios, not achieved RSA-2048 results. The cost and probability of obtaining M are excluded from the subsequent-session comparison and must be included in the master equation for an end-to-end comparison. The nominal block comparison does not establish lower native depth or a matched whole-algorithm success probability.

### Case D — close-factor arithmetic shortcut

For N=p(p+2) with odd p>=3, N+1=(p+1)², so p=isqrt(N+1)-1 exactly. A classical precheck needs no quantum execution; the published bounded Fermat controls also demonstrate constant candidate-block work for this family. This beats running a generic quantum order-finding circuit in quantum resource consumption, but any competent Shor-based factoring system can apply the same precheck. It is a structural special case, not a general speedup.

**End-to-end crossover condition.** Using identical definitions of gate duration, overhead, resources and success tolerance, CEC is faster than a chosen Shor implementation only when its complete T_CEC, including preparation and all attempted sessions, is smaller than the measured or equivalently modeled T_Shor. Under a hard maximum coherent-duration limit, CEC may be feasible when a particular fixed circuit is not, provided every CEC stage actually fits and achieves the required statistical accuracy. This requires hardware calibration and a matched baseline, not just fewer abstract blocks.

## 6. Reproducible evidence

| Experiment | Result |
|---|---|
| Exact interval and CRT factoring control, N=10001 | 7 binary queries, 28 circuits including 2 controls; 4 interval decisions required no circuits. |
| Modular arithmetic bounded comparisons | 5959: 79→6 segments; 8051: 44→3; 10403: 38→3; 1010707: 278→44; 5048027: 786→35 (direct scan vs Fermat compaction). |
| Resource accounting | 125,250 bisection cases; 1,034 prime-residue cases; 195 CRT interval counts; 24 error-budget checks. |
| Group invariants | 11,664 order identities; 1,200 interval products; 500 complete small domains; 1,932 trace identities. |
| Spectral simulator | 10,104 order/bound checks, 3 full distribution comparisons and 12 seeded factorizations. |
| Recursive simulator | 222,771 eigenphase identities, 430 quotient identities, 11,025 CRT checks, 128 joint distribution probabilities, 40 verified small-composite recoveries (39 joint-phase, 1 classical gcd). |
| Reversible IBM arithmetic reference | 85,288 basis-state checks, including clean ancillas in the ideal circuit. |

The bounded baseline counters are not Shor comparisons, and tests of identities are not independent hardware executions. Reproduce from the repository root:

```sh
python -m unittest discover -s tests -v
python -m unittest resource_model.test_model -v
python -m unittest demo.test_demo -v
python -m unittest discover -s invariants -v
python -m unittest discover -s spectral -v
python -m unittest discover -s recursive -v
python benchmark.py
```

The repository's numerical tests have passed in the reproduction workflow. See [GitHub Actions](https://github.com/luiscnoguera/CEC-Factoring/actions) and checked-in logs. The current source remains split into modules for reproducibility, not chronological releases.

## 7. Imperfect qubits and IBM Quantum

Start with a small physical control. In the experimental integration (Python 3.11 or 3.12):

```sh
cd ibm_experiment
python -m pip install -r requirements-ibm.txt
python ejecutar.py --n 15 --semiprime --dry-run
python ejecutar.py --n 15 --semiprime
```

The program requests private credentials, selects a compatible dynamic backend, compiles to its ISA and asks for confirmation before submission. The remote dry run is subject to account access and its placeholder data are never interpreted as physical evidence. Never commit API keys. The implementation is experimental and no physical execution has been verified. Consult the technical IBM instructions for API details.

For local noise simulation:

```sh
python -m pip install -r requirements-sim.txt
python ejecutar.py --modo sim --n 10001 --semiprime --shots 12
python ejecutar.py --modo plan --n 10001 --semiprime
```

The variable-width arithmetic plan for 10001 has 30 abstract wires and 190,181 arithmetic X/MCX operations before native decomposition. It is deep and requires explicit opt-in (--permitir-profundo) to attempt hardware compilation/submission. The small N=15 smoke test uses five wires and 18 arithmetic operations. Abstract arithmetic operations are not native gates or circuit duration.

In 30 independent numerical trials of the block-noise model for N=10001, the ideal, low, moderate and high simulated-noise settings yielded 30/30, 30/30, 25/30 and 10/30 verified factors; uniformly random measurements yielded 9/30. This control matters: postprocessing can sometimes factor without useful quantum signal. The noise model is not calibrated to IBM, excludes several physical error mechanisms, and does not establish eta_j. A physical advantage requires raw distribution checks, matched classical/random controls, native depth and duration, and full accounting of actual executions. No coherent state is preserved across complete independent samples.

## 8. Code and proof map

| Mathematical/experimental component | Source and detail |
|---|---|
| Exact bounded existential decisions, CRT and modular compaction | [cec_factor/](cec_factor/) · [tests/](tests/) |
| Master resource accounting | [resource_model/model.py](resource_model/model.py) · [mathematical details](resource_model/PROOFS.md) |
| Group and polynomial interval invariants | [invariants/invariants.py](invariants/invariants.py) · [proofs](invariants/README.md) |
| Variable-width phase estimation | [spectral/spectral.py](spectral/spectral.py) · [proofs](spectral/README.md) |
| Recursive congruences and polynomial ideal bound | [recursive/congruencias.py](recursive/congruencias.py) · [complete proof](recursive/README.md) · [test log](recursive/results.txt) |
| Simple small-number application | [demo/](demo/) · [example output](demo/example_10001.json) |
| Noise and dynamic hardware integration | [ibm_experiment/](ibm_experiment/) · [instructions](ibm_experiment/README.md) |

All components are parts of the same framework. The root README is the entry point; the linked technical notes and test files are optional supporting material, not a required sequence of historical versions.

## 9. Scientific scope and research priorities

The established results are exact bounded existential reduction, modular and group identities, the conditional ideal complexity theorem, and reproducible small-input simulations. The open tasks are to implement and benchmark the fixed-dimensional decoder, lower compiled coherent depth with efficient reversible arithmetic, validate conditional noise and session success on a physical backend, and compare matched end-to-end costs with leading quantum algorithms. Efficient arbitrary-interval existence, a general practical factoring advantage, and a scalable physical demonstration remain unproved. Do not confuse a favorable structural case or resource bound with proof of broad quantum advantage.

### Selected references

- Shor, *Polynomial-Time Algorithms for Prime Factorization and Discrete Logarithms on a Quantum Computer*: https://arxiv.org/abs/quant-ph/9508027
- Beauregard, *Circuit for Shor's algorithm using 2n+3 qubits*: https://arxiv.org/abs/quant-ph/0205095
- Griffiths and Niu, *Semiclassical Fourier Transform for Quantum Computation*: https://arxiv.org/abs/quant-ph/9511007
- Ekerå and Håstad, *Quantum algorithms for computing short discrete logarithms and factoring RSA integers*: https://arxiv.org/abs/1702.00249
- Ekerå, *On the success probability of quantum order finding*: https://arxiv.org/abs/2201.07791
- Lenstra, *Integer programming with a fixed number of variables*: https://doi.org/10.1287/moor.8.4.538
- IBM Quantum, Shor algorithm and modular exponentiation: https://quantum.cloud.ibm.com/docs/en/tutorials/shors-algorithm

These references establish much of the mathematical and quantum background. CEC investigates their integration through adaptive existential compaction and resource accounting; it does not claim priority for those primitives.
