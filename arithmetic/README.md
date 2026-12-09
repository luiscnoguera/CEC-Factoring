# Explicit reversible arithmetic

The module [circuit.py](circuit.py) implements an exact controlled in-place modular multiplier for any public unit c modulo N. It generates a finite circuit of X, CX and CCX gates, not a table of precomputed factor-dependent answers. An exact Clifford+T expansion is included; the optional Qiskit translation targets an unrouted rz/sx/x/cx basis. No IBM QPU job is submitted.

## Reproduce

```sh
python -m pip install -r spectral/requirements.txt
python -m unittest discover -s arithmetic -v
python -m arithmetic.circuit 10001 2
# Optional SDK basis translation, without backend routing:
python -m pip install -r ibm_experiment/requirements-ibm.txt
python -m arithmetic.circuit 3 2 --compile
```

Qubit 0 is the control, qubits 1 through n are the little-endian data register, and the other qubits are initially zero. The final state on those additional qubits is exactly zero. The full operation is a permutation, so checking the basis action together with a phase-exact gate expansion establishes the corresponding linear action, including coherent superpositions on the initialized subspace.

## Construction and cost

The Boolean Karatsuba network uses three recursive multiplications and linear-size ripple additions and subtractions. Input widths are padded, and the middle product may be one bit longer than a half-size input. The recurrence T(n) <= 3 T(ceil(n/2)+1)+O(n) still gives O(n^log2(3)) gates (shift the size by a fixed constant before applying the recurrence). Each Boolean operation is reversibly evaluated into a fresh zero wire using bounded-arity gates. The forward computation is reversed only after XOR-copying the answer, so the reversal costs a constant factor, rather than doubling the branching factor at every recursion. For this implementation the scratch width is O(n^log2(3)) as well.

For n=bit_length(N), z=c*x<2^(2n), v=floor(2^(2n)/N), and q=floor(z*v/2^(2n)), the approximate quotient is exact or one too small. Thus 0<=z-q*N<2N. An (n+1)-bit subtraction computes the remainder without truncation error, and one conditional subtraction of N reduces it. An (n+2)-bit difference determines that condition by its sign. A comparator selects the identity for padded inputs x>=N or for inactive control. Compute-copy-uncompute gives the clean accumulator (x,y)->(x,y XOR f(x)). Swapping x and y and invoking the accumulator of the inverse unit erases the old input. Scratch can be shared by the two consecutive accumulators, since each leaves it zero. The method is valid for arbitrary initial y in the accumulator and for clean y in the final in-place multiplier.

The exact CCX expansion uses six CX, two H and seven T/T-dagger gates. Its full complex 8-by-8 matrix, including phase, is compared to CCX. Translating this gate sequence to a hardware target and routing are separate tasks. Logical all-to-all depth counts gates with disjoint wires in parallel; it excludes architecture constraints, error correction, measurement, reset and physical duration.

## Recorded local tests and resource accounting

Four new tests passed locally: 5,496 initialized basis input cases with forward/inverse checks, arbitrary XOR accumulator outputs, a sample of valid and padded inputs for N=10001, and the complete complex CCX matrix.

For N=10001 and c=2 (one controlled modular multiplication, not a full phase session):

| Metric | Count |
|---|---:|
| Logical qubits including scratch | 12,538 |
| X | 5,326 |
| CX | 50,624 |
| CCX | 19,386 |
| Total X/CX/CCX | 75,336 |
| All-to-all X/CX/CCX depth | 2,257 |
| Clifford+T total | 346,740 |
| Clifford+T all-to-all depth | 7,592 |

These are generated logical resource counts, not a hardware run. The explicit implementation has a large workspace constant and is not suitable for a small noisy processor. The existing compact IBM reference remains a separate arithmetic option.

The theoretical linear-workspace Karatsuba bound in [COMPARISON.md](../COMPARISON.md) relies on Gidney's different in-place construction (https://arxiv.org/abs/1904.07356). That implementation is not supplied by this module. The executable synthesis here realizes subquadratic gates per modular block with superlinear width; at fixed ideal failure tolerance the arithmetic contributes O(n^(1+log2(3))) total logical gates, but the explicit circuit has O(n^log2(3)) logical width. Linear-workspace fast synthesis, its integration into the full adaptive controller, target-specific native routing and physical validation remain open. The SDK was unavailable in the local development environment; the optional translation is scheduled as a credential-free CI test, not claimed as locally validated.

## Alternative exact NTT backend

[ntt.py](ntt.py) generates clean X/CX/CCX circuits via radix-two transforms in a public prime field, exact carries and reciprocal reduction. [The proof](../certified/README.md#6-exact-reversible-ntt-arithmetic) gives O(n log² n) gates and scratch per modular block. Its constants are large; at N=5,c=2 the Karatsuba circuit is much smaller. Both backends are preserved. Run `python -m arithmetic.ntt 5 2` and `python -m unittest discover -s arithmetic -v` from the root. No native routing or complete spectral circuit using NTT is asserted.

## Modular optimization backends

The [research review](../RESEARCH.md#reversible-arithmetic-proofs) proves the exact Montgomery and narrow backends, the linear-space constant NTT construction and phase-paired Clifford+T lowering. Use [the phase selector](phase_plan.py) to compare available backends in common logical units, and [the benchmark](../examples/research_modular.json) for recorded counts.
