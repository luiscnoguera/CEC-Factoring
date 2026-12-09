# CEC-Factoring — V0.7 recursive spectral congruences

**Architecture policy: no fixed qubit-width limit.** Register width, arithmetic ancillas, coherent depth, independent sessions and total execution costs are explicit design parameters. The original nine-wire CRT kernel is a historical small-width experiment, not a project-wide requirement or a physical hardware guarantee.

## Recursive spectral congruences (V0.7)

[Proof, complexity and reproduction](recursive/README.md). For promised odd distinct semiprimes p<q<2p, correct accumulated congruences d=c+Mk reduce the exponent of the square-group image to Lambda/M. A joint phase pair gives a new residue class and shrinks the domain; whole-register reset is valid between pairs, not within a pair. For fixed failure tolerance and ideal quadratic-cost reversible modular multiplication, the proven bound is **O(n³ log n) quantum gates**, with O(log n) pairs and O(n) controlled modular multiplications per pair. This is a gate-count bound under stated hypotheses, not physical runtime, a new quantum advantage, or an efficient arbitrary-interval oracle.

    python -m pip install -r spectral/requirements.txt
    python -m unittest discover -s recursive -v
    python recursive/congruencias.py 31877 --seed 11

## IBM Quantum experimental integration (V0.6)

The [IBM experiment](ibm_experiment/README.md) provides a variable-width reversible arithmetic circuit, two imperfect-qubit trajectory models and an IBM client-side Sampler launcher reviewed against the official documentation. It uses Runtime 0.52.x, dynamic single-bit feedforward, control reset between bits, initialization between shots, private credentials and explicit confirmation before submitting. Optional remote dry-run results are never decoded as physical evidence.

```sh
cd ibm_experiment
python -m pip install -r requirements-ibm.txt
python ejecutar.py --n 15 --semiprime --dry-run
python ejecutar.py --n 15 --semiprime
```

The initial control uses five abstract wires; the 10001 arithmetic construction uses 30 and 190,181 abstract arithmetic operations before native decomposition. Start with 15; the deeper experiment requires explicit opt-in. No fixed nine-qubit limit applies. The SDK was unavailable locally, and no real QPU execution is claimed. The [offline SDK workflow](.github/workflows/ibm-experiment.yml) runs without API credentials. See the experimental README for simulated noise results, limitations and documented API references.

## Variable-width spectral invariants (V0.6)

The [spectral module](spectral/README.md) proves the group-order quotient identity and, for a promised product of two distinct odd primes, the public bound ord_N(a^K) < N/4 for even K. Iterative phase estimation recycles a control qubit while retaining an n-wire work register within each sample. The classical controller accumulates denominator LCMs across fully reset sessions, verifies the lifted order multiple and checks the factor pair. No known order or factors are supplied to the simulator or controller.

```sh
python -m pip install -r spectral/requirements.txt
python -m unittest discover -s spectral -v
python spectral/spectral.py
```

All four new local tests passed, including 10,104 order/bound checks, three complete distribution comparisons against independent Fourier calculations, and 12 seeded small-semiprime recoveries. For N=10001, 10403, 9797 and 9991, the guaranteed phase precision changes from 27 to 23 bits, with 15 abstract register wires (plus arithmetic ancillas in a gate realization). Each default-seed example used two complete phase samples. The bound and accumulation theorem are proved; stronger uniform order compression remains open. An explicit counterexample theorem rules out strict reduction by a fixed K for every input.

This is an ideal statevector simulation of abstract controlled modular permutations, not a compiled physical arithmetic circuit, a new asymptotic factoring speedup, or an efficient interval oracle. No noisy hardware results are claimed. See [proofs, scope and references](spectral/README.md), [source](spectral/spectral.py) and [tests](spectral/test_spectral.py).

## Arithmetic invariants extension (V0.5)

The new [invariants research module](invariants/README.md) develops an exact classical reference for the multiplicative-unit predicate, polynomial interval products over Z/NZ, and multiplicative-order thresholds. It also proves an analytical quantum trace identity with variable register width, without imposing nine qubits on future circuits.

From the repository root:

```sh
python invariants/invariants.py
python -m unittest discover -s invariants -v
```

The example N=10001 yields 73 × 137 using six prefix decisions. The order invariant, with base 2 and bound 16, finds the first nontrivial gcd event at threshold 9 (four bisection decisions after the initial existence check). A counterexample using base -1 yields N itself. The five local tests passed, including 11,664 order identities, 1,200 interval-product checks, 500 complete small domains, 150 monic-remainder checks and 1,932 analytical trace checks.

See [proofs and limitations](invariants/README.md), [source](invariants/invariants.py), [tests](invariants/test_invariants.py) and [recorded results](invariants/results.txt). These established arithmetic techniques do not demonstrate general polynomial-time factoring, a quantum speedup, or physical quantum execution. The trace construction remains analytical, not a compiled circuit; the previous experimental demo is preserved below.

## Quick experimental demo (V0.4)

Try a complete small-number experiment using an exact simulator or IBM Quantum. See [Spanish quick-start, mathematical protocol and limitations](demo/README.md).

```sh
python -m demo.run 10001 --known-composite
python -m pip install -r requirements-ibm.txt
python -m demo.run 10001 --known-composite --ibm
```

The second run requests your IBM API key privately. The ideal route uses seven bisection queries and 28 circuits including two controls. With 101 shots per circuit, that route would request 2,828 shots across four groups; actual hardware behavior remains untested. This demo is restricted to integers 4–20,000 and does not establish a quantum speedup.

V0.3 adds a proved resource-accounting layer to the V0.2 factoring prototype below. See [mathematical proofs and assumptions](resource_model/PROOFS.md), [resource model](resource_model/model.py), and [regression tests](resource_model/test_model.py). The model supports variable circuit width; V0.2's nine-wire kernel remains a baseline, and V0.6 adds a variable-width spectral simulator. It does not prove a general efficient interval oracle or a quantum speedup.

From the repository root:

```sh
python -m unittest resource_model.test_model -v
python -m resource_model.model
```

The five resource-model tests passed locally, covering 125,250 bisection target cases, 1,034 prime-residue cases, 195 CRT interval counts, all nine digital-root classes, 24 conditional error-budget comparisons, and schedule checks. An illustrative, unmeasured schedule with 1,024 stages, three independent segment decisions per stage, 144 usable qubits, nine wires per circuit, 97 repetitions and 1 ms per shot has a nominal quantum duration of 99.328 s. The assumed constant segment count, timing, physical concurrency and error model have not been demonstrated for general factoring. See the proof note for conditions and the exact arithmetic calculation.

## V0.2 baseline (preserved)

Historical baseline: bounded existential integer factoring with nine-qubit reversible CRT segments (not a project-wide limit). Extends CEC-Factor V0.1. The mathematical result is exact in the ideal gate model; the implementation is not a polynomial-time factoring algorithm, not a demonstrated quantum speedup, and not a practical RSA attack. No physical hardware execution is claimed.

## Quick start

Python 3.10+; the ideal simulator uses only the standard library.

```sh
git clone https://github.com/luiscnoguera/CEC-Factoring.git
cd CEC-Factoring
python -m unittest discover -s tests -v
python -m cec_factor.compact 5959 --known-composite
python -m cec_factor 5959 --known-composite
python -m cec_factor.compact 97
python -m cec_factor.compact 5959 --interval 2 78
python -m cec_factor.compact 5959 --export-a 80 --output examples/fermat_positive
python -m cec_factor.compact 5959 --export-a 78 --output examples/fermat_negative
```

Intervals are half-open [lo,hi) inside [2,isqrt(N)+1). The composite promise is only valid for the full domain. The output contains a verified nontrivial factor pair, not necessarily prime factors. JSON null means inconclusive, including an exhausted execution budget. Counters distinguish interval queries, blocks, candidate positions and segment evaluations. A hardware negative is not an exact certificate.

## Mathematical basis

For odd N and an odd factor d with 3 <= d <= sqrt(N), the corresponding Fermat coordinate is a=(d+N/d)/2, b=(N/d-d)/2. Conversely, a^2-b^2=N with 1<a-b<=sqrt(N) gives a nontrivial factor. The map g(d)=(d+N/d)/2 decreases on the positive interval d<=sqrt(N). If l,u are the smallest and largest odd integers in the requested divisor interval, all possible Fermat coordinates lie in [max(ceil(sqrt(N)),ceil(g(u))),floor(g(l))+1). Conversely every square difference in this integer interval gives an odd factor in [l,u], because g is strictly decreasing there. Empty odd intervals yield no candidates. Even inputs use the exact factor 2 or the baseline for restricted intervals.

For each pairwise coprime modulus in (64,3,5,7,11,13), retain only classes a for which a^2-N is a square modulo that modulus. All genuine square differences survive. CRT combines the local classes into sorted residues r_0,...,r_(s-1) modulo W=64*3*5*7*11*13. Rank(x)=floor(x/W)*s + count(r_j < x mod W) counts allowed nonnegative integers strictly below x, and value(i)=W*floor(i/s)+r_(i mod s) inverts the rank. Consequently an entire interval can be transformed without enumerating the rejected positions. These necessary congruences do not certify existence. A fixed wheel has constant period and does not change an exponential worst-case search into a polynomial one.

For a block of up to four surviving a values, let b=floor(sqrt(a^2-N)). The residual R=a^2-N-b^2 lies in [0,2b]; exact zero is equivalent to a valid factorization. Set H=max(4,2*max(b)). Choose distinct primes with product M>H+4. Form CRT words for R using local modular operations. Duplicate words can be replaced, retaining their first occurrence; missing/duplicate slots receive distinct dummy values H+j+1. Since all real residues lie in [0,H] and all dummies lie in (H,M), none of the dummies is zero modulo M. All four words are distinct. A block is positive exactly when one word equals the zero word. This is target-independent deduplication, not a final truth table; however, the integer roots and modular arithmetic already make classical verification cheap.

Expand all words into binary residue coordinates. Greedy partition refinement chooses at most three anchors distinguishing the four slots, independently of the target. Every segment tests those anchors plus one remaining bit (or anchors alone if none remain). Each segment has at most one mark and every positive segment must identify the same anchor slot. Thus the AND of all segment answers is exactly block existence, and the OR across all blocks is exactly interval existence.

## Reversible circuit

Two index qubits, four flags, two clean work qubits and one output. Each local equality bit is represented by the two-input algebraic normal form and computed with at most four X/CX/CCX gates. Compute up to four flags, toggle the output with their conjunction using at most five Toffolis, then uncompute. Oracle width nine; at most 37 gates per oracle. Prepare uniform superposition, apply the oracle, Z on output, uncompute the oracle, apply diffusion and compute the oracle once more. For four indices and one marked slot, the phase-flipped amplitudes have mean 1/4, so diffusion produces the marked basis state; with no mark the uniform state stays uniform up to phase. The output bit is exact in both cases. Total <=125 abstract gates plus measurement before hardware decomposition and routing.

## Bisection, complexity and limitations

For a true positive among m ranks, query the left half and retain it if positive, otherwise retain the right half. A positive scan also returns its positive subblock (not the witness), reducing the retained interval to at most four ranks. Each iteration preserves existence and decreases the interval by at least half. Thus at most ceil(log2(m)) additional existence queries suffice. This is NOT a bound on physical circuit executions: each query may scan many blocks. The rank domain in Fermat coordinates may be larger than the divisor domain. In the baseline divisor domain, the corresponding bound is ceil(n/2) existence queries for an n-bit known composite. The temporal variant has O(log N) existence queries but potentially exponentially many candidate positions; a fixed modular wheel does not eliminate this obstruction.

Special family N=p(p+2), odd p>=3: ceil(sqrt(N))=p+1, and the first Fermat residual is zero with b=1. The implementation's singleton first block needs only a constant residual bound and constant circuit count, regardless of the bit length. For this family the classical identity p=sqrt(N+1)-1 is already a trivial solution. No claim is made for general RSA moduli or balanced random semiprimes.

## Reproducibility

V0.1: 10,368 blocks, 82,770 exact circuit simulations, 662,160 clean oracle inputs. V0.2: 3,214 interval-mapping checks, 7,800 local wheel checks, 321 exact segment simulations, 2,568 clean oracle inputs, 297 complete small-input searches. Six synthetic close-factor controls from 64 to 2048 bits each used one interval query and three segments. All eight unit tests passed locally. See tests/ and the automated reproduction workflow. The comparison program reports actual ideal segment counts rather than wall-clock speedups.

## Optional IBM Quantum

```sh
python -m pip install -r requirements-ibm.txt
# Set IBM_QUANTUM_API_KEY and, if needed, IBM_QUANTUM_INSTANCE
# privately in your local environment, or configure a saved account.
python -m cec_factor.compact 5959 --known-composite --ibm --shots 100 --max-jobs 20
```

The adapter is experimental and has not been validated on a live SDK or backend. Check installed Runtime compatibility. Never commit credentials. The job limit caps segment evaluations; every submission has a fresh shot batch. Majority voting and optional agreement threshold do not correct systematic or correlated errors. Final factors are independently verified with exact arithmetic; noisy negatives are statistical. Nine circuit wires do not imply nine reliable error-corrected logical qubits or guaranteed hardware success.

## Prior art and scope

Fermat difference of squares, CRT, quadratic-residue sieves, and Grover search are established mathematics. For quantum factoring see Shor (https://arxiv.org/abs/quant-ph/9508027) and Beauregard (https://arxiv.org/abs/quant-ph/0205095). This project is a reproducible small-width research construction, not a claim of novelty of these primitives. The remaining open research task is an efficient arithmetic interval decision, including the classical preparation cost.
