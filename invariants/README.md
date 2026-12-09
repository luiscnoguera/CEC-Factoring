# CEC-Factoring — arithmetic invariants research experiment

A classical exact reference and an analytical quantum trace identity; no new general polynomial-time factoring algorithm or hardware experiment is claimed. Python 3.10+, standard library only.

```
python invariants.py
python -m unittest -v
```

## 1. Universal nonunit invariant

In R=Z/NZ, a product is a unit iff every factor is a unit: if ab has inverse c, a(bc)=1 and b(ac)=1. Induct on the number of factors. Thus gcd(N, product of j from L to U)>1 iff some j in [L,U] is not coprime to N. For prefixes [2,t] this means exactly that the least prime factor is <=t. For arbitrary intervals it does not mean that a divisor of N lies in that interval (e.g. N=35 and [10,10]). With the composite promise, binary search on prefixes returns the least prime factor in at most ceil(log2(floor(sqrt(N))-1)) queries, with final exact division.

## 2. Block polynomial identity

For D=U-L+1>0 take m=floor(sqrt(D)), k=floor(D/m). Form F(X)=product_{i=1}^m (X+i) modulo N. The interval product is the product of F(L-1+jm) for j=0,...,k-1 and the remaining D-km factors. This follows by partitioning the interval. All operations are in Z/NZ. The subproduct tree builds F and the monic point polynomials; monic remainders descend the point tree to evaluate F simultaneously. Reversing the monic divisor gives a series with constant coefficient one; Newton iteration g <- g(2-fg) squares the error and needs no inverse of a nonunit. The code uses carry-free packed integer convolution (each coefficient is at most min(len(a),len(b))*(N-1)^2 before reduction), exact monic division, and multipoint evaluation. A fast polynomial implementation has soft-O(sqrt(D)) ring-operation scale (fast multiplication and multipoint evaluation), a known Pollard–Strassen technique; Python's packed-integer implementation is not a measured quasi-linear complexity guarantee. The general prefix cost is still exponential in n=bit_length(N): D may be of order 2^(n/2). No claim of logarithmic total cost.

## 3. Multiplicative-order invariant

For a unit a mod N, let E(B)=lcm(1,...,B) and H(B)=gcd(N,a^E(B)-1). For each prime p dividing N, p divides H(B) iff ord_p(a) divides E(B), by definition of order. As B increases, E(B) divides E(B+1); H(B) divides H(B+1) because x^k-1 divides x^{km}-1. Thus H(B)>1 is a monotone decision predicate. If r=ord_p(a)>1, its threshold is the largest prime power dividing r; if r=1 the threshold is 1. This follows because v_l(E(B))=floor(log_l B). In a squarefree semiprime N=pq, H(B) is the product of exactly those primes whose orders divide E(B). If their thresholds differ, the first event gives a proper factor. If both thresholds agree, the first event can return N, which is not a factorization. A finite bound B may also miss all events. This is the Pollard p-1 family of invariants, not a new general solution. The simple reference constructs E(B) explicitly in O(B) lcm updates per query; bisection does not make that work logarithmic. For N=10001,a=2,Bmax=16, the first event is B=9, H=73; base -1 gives H=N at B=2.

## 4. Exact quantum trace identity (analytical, not a compiled circuit)

Let n=N.bit_length(), D=2^n and u a unit mod N. Define the permutation U on n wires by x -> ux mod N for x<N and identity otherwise. The fixed points in [0,N) solve (u-1)x=0 mod N, so there are gcd(u-1,N) of them: write d=gcd(u-1,N), then x is a multiple of N/d. The padded permutation has trace gcd(u-1,N)+D-N. Prepare n Bell pairs (2n wires) in the maximally entangled state |Phi>=sum_x |x,x>/sqrt(D). Apply the Hadamard test with an additional control on U acting on one register. Since <Phi|(U tensor I)|Phi>=Tr(U)/D, the probability of measuring control zero is 1/2+(gcd(u-1,N)+D-N)/(2D). For u=a^E(B) this encodes H(B) exactly in an ideal probability. This is 2n+1 register wires plus any synthesis ancillas, not a nine-qubit constraint. But the signal relative to H=1 can be exponentially small for balanced large semiprimes, and direct classical gcd already evaluates H once u is available. Thus this trace route does not solve temporal compaction and is not proposed as a useful physical attack. No gate synthesis, hardware, or quantum advantage is claimed. Order finding or character-based circuits require separate analysis of coherent width, depth, and measurement precision.

## References

- Pollard–Strassen and multipoint evaluation: https://crypto.stanford.edu/pbc/notes/crypto/factoring.html ; https://doi.org/10.1007/s11139-024-00959-7
- Multiplicative order factoring: https://arxiv.org/abs/2601.11131
- Jacobi Factoring Circuit: https://arxiv.org/abs/2412.12558 (special families, not all semiprimes).

These are established mathematical techniques assembled and tested as a reference for CEC. The open objective remains an efficient interval decision including all classical preprocessing, quantum depth, noise and measurement costs.
