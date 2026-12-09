# Certified quotient compaction and modular acquisition

## 1. State and verification

Let N be odd, E the exponent of the square subgroup of the units modulo N, and b a dictionary of d unit roots. The group homomorphism and true relation lattice are

```math
f(z)=\prod_{i=1}^d b_i^{2z_i}\bmod N,\qquad \mathcal L=\ker f.
```

Store a verified column lattice R=H Z^r contained in L, with H in column Hermite normal form. Every proposed relation is checked by exact modular exponentiation before addition to H. Maintain a separate scalar M, initially 1, advanced only by exact certificates of divisors of E/M. This deterministic invariant is stronger than the spectral controller's correct-history invariant. Keep raw measurements, provenance and resource budgets separately for policies that need them. Do not identify an annihilator (a multiple of an exponent) with a certified divisor.

An accepted relation z lifts to the root x=product b_i^z_i, so x²=1 modulo N. A nontrivial square root of unity splits N by gcd(x−1,N), as in Regev. Even a rejected relation can expose a proper gcd of x±1 and N; such a gcd is a verified classical exit, not a certificate that the relation is correct. If all generators of a verified lattice lift to global signs, every linear combination does too. Keep original root witnesses rather than overwriting them when taking powers.

## 2. Exact transport of incomplete relations

For an integer d-by-e matrix A, use acquisition roots product b_i^A_ij. The known relations in the new coordinates are exactly

```math
\boxed{\mathcal R_A=\{z\in\mathbb Z^e:Az\in\mathcal R\}\subseteq\ker(f\circ A).}
```

A verified observation in those coordinates lifts by A into the original dictionary. To compute the full integer preimage, write the Smith decomposition U[A|-H]V=D with U,V unimodular and k=rank D. The last columns of V form an integer kernel basis, since D V^(-1)(z,w)=0 precisely when its first k transformed coordinates vanish. Project onto the first e coordinates and compute column HNF. This proves the algorithm even for rectangular maps and deficient rank. Expanding the dictionary appends zero rows to H.

```math
\boxed{(\mathcal R_A)_B=\mathcal R_{AB}.}
```

Proof: Bz belongs to the first preimage exactly when ABz belongs to R. In particular scalar power compaction is A=MI. These are standard integer-lattice constructions applied to CEC; they require no quantum calls. The reference uses exact SymPy 1.14 Smith transformations. No polynomial bit-complexity bound for that particular implementation is asserted.

## 3. Rank-deficient torsion certificates

Write UHV=diag(d_1,...,d_r) embedded in d rows, with positive nonzero invariants. The vectors z_i=U^(-1)e_i satisfy d_i z_i in R. Consequently T_i=d_i annihilates f(z_i), even when no original coordinate axis has a known period.

After compaction by a certified M, put g_i=f(z_i)^M and t_i=T_i/gcd(T_i,M). Then g_i^t_i=1 since T_i divides M t_i. For any chosen prime ell, write t_i=ell^a u with gcd(ell,u)=1. The order of g_i^u is exactly ell^v for some 0<=v<=a; repeated raising to ell finds v by detecting the first identity. Thus ell^v divides the true residual exponent E/M. Take the lcm of these certified prime powers, over all chosen primes and directions, to obtain s. The update

```math
\boxed{
s\mid E/M,\qquad M'=Ms,\qquad E/M'=(E/M)/s
}
```

preserves M|E without factoring T_i or recovering the complete lattice. An arbitrary relation need not give s>1. Exact modular tests can also strip redundant selected prime factors from T_i and insert the resulting shorter relation. This monotonically enlarges the known relation lattice within the true kernel. The annihilator 2T_i of the corresponding unsquared root can be used in a classical square chain; every returned divisor is checked. The procedure is not a guarantee of factoring from an arbitrary subgroup.

## 4. Dimension compaction

For the preimage under MI, the Smith coordinates satisfy d_i|M x_i for i<=r and M x_i=0 for i>r. Therefore the nonzero invariant factors of the residual represented lattice are

```math
\boxed{d_i'=\frac{d_i}{\gcd(d_i,M)}.}
```

The represented quotient has d-r free coordinates. Every coordinate with d_i'=1 has a residual square generator equal to the identity and can be omitted without changing the generated subgroup. The basis change is unimodular, so the original powered generators reconstruct from the retained generators. Check omitted unsquared roots for proper gcds before discarding a view. The original dictionary remains available.

```math
\boxed{
d_{\mathrm{retained}}=d-r+\#\{i\le r:d_i'>1\}.
}
```

This is an exact retained-coordinate count for a specified representation, not the unknown subgroup's minimal number of generators. At fixed H, multiplying M by s makes this count and sum_i log2(d_i') nonincreasing. When H or the dictionary changes, free directions and spurious finite torsion can change; do not call the sum a global information measure. A Smith basis change may turn small bases into arbitrary residues, destroying the arithmetic advantage of Regev, so retain the small-base view as an option.

## 5. Acquisition and fallback

The finite-grid Fourier reference uses Q^d exponent points and groups them by modular group value. Its frequency probability is

```math
p(y)=Q^{-2d}\sum_v\left|\sum_{x:f(x)=v}
e^{-2\pi i x\cdot y/Q}\right|^2.
```

This follows by discarding the value register after evaluating f, applying the Fourier transform and summing probabilities over orthogonal value states. Floating-point FFT evaluates the formula on small grids only. The LLL proposal lattice has vectors (alpha z,Yz+Qw), where Y is the sample matrix. Project reduced rows and their pair sums/differences, cap the list and verify every proposal. The list before capping is quadratic in the lattice dimension. This replaces exhaustive candidate-box enumeration but does not prove a recovery probability for the Gaussian Regev algorithm. The numerical sampler is exponential. The Fibonacci reference implements the reversible recurrence (a,b)->(abc,a) with inverse (a',b')->(b',a'/(b'c)), using unit residues and selected Zeckendorf digits; after one extra product shift the first register equals the desired product, and reversing every update clears both registers. This is a classical recurrence reference, not the space-efficient quantum circuit of Ragavan–Vaikuntanathan.

Given a deterministic certificate M|E, the public bound floor((N−1)/(2M)) is no larger than the original bound. The missing-prime-power saturation argument in GENERAL.md still applies to each remaining prime power using fresh uniform draws. Thus the same constant ideal session cap at fixed error suffices for the remaining spectral route and its worst-case phase-bit budget cannot increase. The cost of acquiring M must be charged separately. The bridge in controller.py now rebuilds the certificate from raw relations, checks each modular identity and starts the internal general splitter at that module. It never accepts an externally supplied M as a certificate. The default general splitter remains unchanged. For N=35, root 11 and supplied relation (3), the module is 3 and the initial public bound falls from 17 to 5 without an immediate gcd; this is a regression fixture for the initialized route. An independently randomized, unchanged fallback on abstention preserves the original failure bound if the exploratory prefix only terminates on a verified factor and has bounded costs. A prefix budget rho times a deterministic additive resource bound G0 implies G<= (1+rho)G0; serial peak width and depth are maxima, capped separately. No pathwise time improvement or free policy selection is claimed.

## 6. Exact reversible NTT arithmetic

Split n-bit operands into k=ceil(n/b) radix-beta digits, b=bitlength(n), beta=2^b. Choose a power-of-two transform length L>=2k. Integer convolution coefficients are at most k(beta−1)^2. Choose a power of two h divisible by L and strictly exceeding this bound. The least prime p congruent to 1 modulo h has p=h^O(1) by [Linnik's theorem](https://doi.org/10.1145/3505584), hence O(log n) bits. The reference searches deterministically by trial division and checks w^(L/2)=-1 modulo p for a root of exact order L. Since p is polynomial in n, even this expensive compiler search is polynomial in n; its time is not a quantum gate count.

Radix-two field transforms compute forward transforms, pointwise products and an inverse transform scaled by L^(-1). No coefficient wraps because p exceeds the convolution bound. Carry propagation recovers the integer product: the carry is at most k(beta−1), and each coefficient plus carry fits in one extra bit over the field word size. Truncation beyond 2n discards only zeros.

There are O(L log L)=O(n) field butterflies; each costs O(log² n) Boolean gates using schoolbook multiplication and reciprocal reduction of field words. Carry propagation costs O(n). Reversibly evaluate each Boolean operation into fresh scratch, XOR-copy the answer, then reverse the entire computation once. The result has O(n log² n) bounded-arity gates and scratch. Apply the exact reciprocal modular reduction of COMPARISON.md with a constant number of these products, multiplex the identity for an inactive control or padded input, and erase the old data with the inverse multiplier. The generated gates are X/CX/CCX permutations, so the verified initialized basis action extends to superpositions without relative phases.

For the existing constant-session spectral controller with O(n) controlled multiplications per session, this yields the compositional ideal bound

```math
\boxed{
G_Q=O(n^2\log^2 n),\quad
W_{\mathrm{logical}}=O(n\log^2 n),\quad K=O(1).
}
```

Rotation synthesis adds O(n² log n) gates at fixed reserved error, absorbed in this bound. It does not include classical compilation or physical routing. The same arithmetic substitution is available to Shor. The theoretical O(n² log n) gate target with a suitable faster reversible multiplier and the separate Gidney linear-space Karatsuba construction are not implemented here. Preserve both NTT and Karatsuba: neither dominates at every finite size.

## 7. Reproduction and limitations

The prior standalone prototype passed 15 local tests, including 3,680 exact preimage membership comparisons, 26 incremental certificates, 114 clean integer basis cases and 16 modular forward/inverse cases. For N=1067 and roots (2,3), the supplied fixture relation (210,210) certifies M=30 and changes the general public bound 533 to 17. It tightens to (30,30); adding root 5 permits a 3-to-2 coordinate reduction. The relation is supplied, not quantum-acquired. At padding t=2, the sufficient future phase-bit budget changes 21 to 11 before charging the acquisition; the fixture also exposes a proper gcd.

For N=5,c=2, the NTT generator gave 273,699 gates, 45,754 wires and logical all-to-all depth 9,075, versus 2,537 gates, 448 wires and depth 321 for the explicit Karatsuba generator. Do not extrapolate a crossover from these measurements.

A prior pooled experiment on N=1067 produced 30/30 factors from ideal finite-grid measurements and 30/30 from uniform random measurements, with 51 versus 102 tested proposals and 30 versus 32 batches. Equal success counts show strong classical extraction; no quantum advantage or advantage from pooling alone is established. The controls in this package use the current exact verifier, including gcds on rejected proposals, and may differ from earlier decoders. All candidate factors are verified.

```sh
python -m pip install -r certified/requirements.txt
python -m unittest discover -s certified -v
python -m unittest discover -s arithmetic -v
python -m certified.pooled
python -m certified.controls
python -m arithmetic.ntt 5 2
```

The module integrates verified relations, integer transport, scalar certificates, dimension compaction, a finite-grid LLL experiment, a Fibonacci recurrence reference and a second executable arithmetic backend. It does not implement the full Gaussian Regev/Pilatte sampler, prove a hybrid recovery rate or achieve native QPU execution. No end-to-end superiority is established. See [Regev](https://arxiv.org/abs/2308.06572), [Ragavan–Vaikuntanathan](https://arxiv.org/abs/2310.00899), [Pilatte](https://arxiv.org/abs/2404.16450) and [Gidney](https://arxiv.org/abs/1904.07356) for the underlying constructions.

The [modular optimization review](../RESEARCH.md) adds incremental Hermite insertion, direct compressed Smith views, bounded readout reuse, uniform-grid circuit generation, and prepared and streamed reversible NTT backends. The proofs and quantitative results for those additions supersede the previous implementation limits above.
