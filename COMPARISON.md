# Arithmetic, depth and comparisons

Let $n$ be the bit length of $N$. All gate estimates below count bounded-arity logical operations. A phase session contains $m$ controlled modular multiplications. Counting only $m$ conceals the price of each multiplication. A stronger upper bound follows by using a known arithmetic circuit in the audited algorithm.

## Exact reversible modular multiplication

**Theorem.** If clean reversible integer multiplication on inputs of length $O(n)$ costs $A(n)$ gates and $W(n)$ workspace, with $A(n),W(n)\ge n$ stable under constant changes of operand length, controlled in-place multiplication by a public unit $c$ modulo $N$ has cost $O(A(n))$ gates and $O(W(n))$ workspace. The circuit acts identically on padded inputs $x\ge N$.

**Proof.** Take $0\le c,x<N$, $z=cx$, $K=2^{2n}$ and a public reciprocal $v=\lfloor K/N\rfloor$. Compute $q=\lfloor zv/K\rfloor$ by reversible multiplication and copying the high bits. Since $z<K$,

$$
0\le z/N-zv/K <1.
$$

Thus $q$ equals $\lfloor z/N\rfloor$ or one less. Subtract $qN$ and conditionally subtract $N$ once from $z-qN$. All intermediate words have $O(n)$ bits, including the full reciprocal product. There are a constant number of multiplications and a linear number of gates for ripple-carry comparisons, subtraction and copying. Retain intermediate values, XOR the answer into an arbitrary output accumulator, and reverse the computation to clear scratch. For padded inputs, multiplex the identity into the accumulator. For an inactive control, also multiplex the identity. This implements $(x,y)\mapsto(x,y\oplus f_c(x))$ with clean scratch. From $(x,0)$ apply this map, swap the words, and invoke the accumulator for $f_{c^{-1}}$. The second word returns to zero for both control values and on all padded inputs. The gate and workspace bounds follow. The resulting basis permutation extends linearly to every superposition. The accompanying [basis specification](arithmetic/reciprocal.py) and [tests](arithmetic/test_reciprocal.py) check the correction and padded forward/inverse behavior. The Python evaluator is classical. An explicit bounded-arity [circuit generator](arithmetic/circuit.py) now implements the reciprocal construction using a Bennett-compiled Karatsuba network. It has O(n^log₂ 3) gates and O(n^log₂ 3) workspace, not Gidney's linear workspace. It includes an exact Clifford+T decomposition and optional unrouted Qiskit basis translation. See [arithmetic proofs and counts](arithmetic/README.md). Device-specific routing and the explicit linear-space fast construction remain open.

**Corollary.** Gidney's reversible Karatsuba circuit admits $A(n)=O(n^{\log_2 3})$ and $W(n)=O(n)$. For fixed complete failure probability, the audited controller uses $O(1)$ sessions and $O(n)$ phase bits per session. With the theorem this yields

$$
G=O(n^{1+\log_2 3}),\qquad W=O(n).
$$

To include discrete-gate synthesis, reserve a fixed part of the failure budget for the approximate inverse Fourier rotations. There are $O(n^2)$ controlled feed-forward rotations for a constant number of sessions under the pairwise implementation. Per-rotation operator error $O(1/n^2)$ with a sufficiently small prefactor makes the sum of discrepancies bounded by the reserved budget. Standard logarithmic single-qubit rotation synthesis gives $O(n^2\log n)$ additional gates, asymptotically absorbed. Measurement and reset latencies remain separate timing parameters. Classical reciprocal computation and modular inversion are polynomial. The same gate improvement applies to Shor-family algorithms using these modular multiplications. [Gidney, quantum Karatsuba](https://arxiv.org/abs/1904.07356) · [Ross and Selinger, rotation synthesis](https://arxiv.org/abs/1403.2975)

Worst-case serial gate depth is at most gate count. This bound does not prove a smaller *physical* coherence window than a given rival with parallel arithmetic. Squaring public constants occurs outside quantum coherence. At fixed error and with a linear number of phase bits one should compare $m D_{\rm mul}(n)$ plus Fourier, routing, measurement and feedback time on the specified architecture. Both the generic first phase and the adaptive phase can use the same fast multiplier. A classical simulation of the basis specification does not measure a quantum circuit's depth.

## Scientific baselines

| Method | Relevant quantitative resource | Appropriate comparison |
|---|---|---|
| Shor, Beauregard | Polynomial order finding. Beauregard's concrete general circuit has $2n+3$ logical qubits, $O(n^3\log n)$ gates and $O(n^3)$ depth. | Normalize arithmetic, gate basis, ancillas, success and recycling. [Shor](https://arxiv.org/abs/quant-ph/9508027) · [Beauregard](https://arxiv.org/abs/quant-ph/0205095) |
| Seifert and Ekerå–Håstad | Multiple independent Fourier samples support time-space tradeoffs via simultaneous approximation or short logarithms. Ekerå–Håstad exploit the RSA promise to bring exponent length close to $n/2$ in their tradeoff regime. | A shorter CEC phase can cost extra shots and decoding. Compare the sum of exponent lengths as well as the maximum, at the same success level. [Seifert](https://eccc.weizmann.ac.il/report/2000/078/) · [Ekerå–Håstad](https://eprint.iacr.org/2017/077) |
| Ekerå and Dieulefait–Jiménez Urroz | Efficient classical extraction from one random order, with explicit success analyses; the latter enlarge information on Euler's totient using a gcd for an RSA modulus. | A full order and a single finite-precision Fourier sample are different inputs. Credit the existing totient identity and include phase-to-order reconstruction on both sides. [Ekerå](https://arxiv.org/abs/2201.07791) · [Dieulefait–Jiménez Urroz](https://arxiv.org/abs/2406.04061) |
| Regev, Ragavan–Vaikuntanathan, Pilatte | Regev uses about $\sqrt n$ independent runs of $\widetilde O(n^{3/2})$ gates and polynomial lattice postprocessing. Ragavan–Vaikuntanathan give $O(n\log n)$ qubits and $O(n^{3/2}\log n)$ gates per circuit. Pilatte supplies unconditional correctness for the corresponding construction. | CEC's constant session cap can be attractive with high launch latency. The above CEC bound has a larger total-gate exponent than the near-quadratic aggregate Regev bound. Session counts alone do not order elapsed times. [Regev](https://arxiv.org/abs/2308.06572) · [Ragavan–Vaikuntanathan](https://arxiv.org/abs/2310.00899) · [Pilatte](https://arxiv.org/abs/2404.16450) |
| Chevignard–Fouque–Schrottenloher, Gidney | Approximate residue arithmetic changes the width/gate tradeoff. Gidney's RSA-2048 estimate uses below a million physical qubits and below one week under stated noise, cycle-time and classical reaction assumptions. | Physical comparisons require error correction, factories, connectivity, timing and failure budgets for both candidates. These are estimates of designed systems. [CFS](https://eprint.iacr.org/2024/222) · [Gidney](https://arxiv.org/abs/2505.15917) |

Recent research also studies streaming the multidimensional construction and optimizing the logical qubit–Toffoli tradeoff of RSA modular exponentiation. These strengthen the case for publishing explicit compiled cost vectors before claiming a crossover. [Streaming Regev](https://arxiv.org/abs/2610.06733) · [RSA-2048 compilation preprint](https://arxiv.org/abs/2611.31158)

For serial execution with per-session launch latency $L$, let $u_C,u_R$ be matched expected *nonlaunch* times per verified solution, and $s_C,s_R$ expected launches including retries. Then $s_C<s_R$ and $L>(u_C-u_R)/(s_R-s_C)$ suffice for lower expected CEC wall time under this additive model. This is a testable conditional crossing: neither nonlaunch time has been established for a matched physical realization. With parallel queues, replace launches by sequential batches and include capacity and correlated failures. Error probabilities of individual gates cannot by themselves establish a whole-shot total variation bound.

## Explicit NTT and relation transport

The [certified compaction proofs](certified/README.md) establish O(n log² n) gates and scratch for the explicit integer/modular NTT multiplier using Linnik's theorem and reversible Boolean synthesis. Composed with constant-session spectral acquisition this gives O(n² log² n) logical gates, O(n log² n) width. It is not the linear-space Karatsuba circuit or a native hardware result. The near-quadratic arithmetic is transferable to competing algorithms. Exact preimages and certified torsion extraction provide a common algebraic interface to verified relations; the finite-grid LLL simulator is not Regev's full algorithm. No joint constant-session and Regev-size circuit theorem is claimed.

## Direct antecedents for algebraic compaction

The exponent accumulation rule is already present in [Sutherland (2007), Algorithm 8.1 and Lemma 8.2](https://math.mit.edu/~drew/sutherland-phd.pdf) for generic abelian groups. [Dieulefait and Urroz (2024/2025), Lemma 3.3 and Corollary 3.4](https://doi.org/10.1007/s11128-025-05008-w) establish the totient identities used in the semiprime route. CEC studies their integration with partial quantum readouts, verified relation transport and adaptive precision. Refer to the [attribution section](README.md#scientific-antecedents-and-attribution) for additional scientific baselines. No priority or end-to-end superiority is claimed.
