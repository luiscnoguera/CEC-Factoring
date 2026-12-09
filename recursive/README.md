# Congruencias espectrales conjuntas

El [dictamen unificado](../AUDITORIA.md) contiene la revisión de estas demostraciones y sus hipótesis.

Scope: promised N=pq, distinct odd primes p<q<2p. Ideal quantum gate model only; not a new asymptotic advantage over known quantum factoring. No fixed width cap. The implementation is an exponential-memory numerical statevector reference, not an efficient classical simulator or a compiled physical circuit.

## Proof

Let a=(p+q)/2, L=ceil(sqrt(N)), U=floor(sqrt(9N/8)), C=U-L+1, d=a-L. Since q/p<2, a²<9N/8. Euler gives g^(N+1-2L)=(g²)^d mod N for every unit g. Let Lambda=lcm((p-1)/2,(q-1)/2), the exponent of the group of squares. Maintain d=c+Mk, 0<=c<M, M|Lambda, initially (c,M)=(0,1). For a fresh uniform unit g define G=g^(2M), H=g^(N+1-2(L+c)). Then H=G^k and r=ord(G)|Lambda/M. Consequently r<=B=floor((N-1)/(4M)). The quotient domain contains floor((C-1-c)/M)+1 candidates when c<C. All statements about the state are conditional on correct accumulated constraints.

Joint phase estimation of G,H on the same work register initialized at |1> gives latent phases j/r and jk/r (mod 1), j uniform in [0,r). Write j/r=u/s in lowest terms. Then s|r and the second phase is v/s with v=uk mod s, so k=b mod s where b=v/u mod s (s=1 is uninformative). Update c<-c+Mb and M<-Ms. Thus M still divides Lambda and d remains represented. The work register must remain coherent across the two estimates; complete reset is valid only between pairs.

For t>=2, use m1=ceil(log2(B²))+t and m2=bit_length(s)+t (at least one bit). The Fourier probability at circular distance z from the true scaled phase is bounded by 1/(4z²) for z>0, from sin(pi*z/Q)>=2z/Q for z<=Q/2, Q=2^m. At most two outcomes per unit distance band give tail <=1/(2(T-1)) for integer T>=2. With T=2^(t-1), nearest rational reconstruction of the first phase is correct except with that probability: distinct rationals with denominators <=B are separated by >=1/B². The second phase rounds to the correct numerator mod s with the same bound. Union bound on a pair: <=1/(2^(t-1)-1). Zero phase is exact. This treats the two estimates as a mixture conditional on the same eigenindex, not as independent latent phases.

If ell^e exactly divides Lambda and v_ell(M)<e, a uniformly random square raised to M has a cyclic component of order ell^(e-v_ell(M)). Its projection has maximal order with probability >=1/2; the latent eigenindex is not divisible by ell with probability >=1/2. Thus a correct pair saturates that missing prime power with probability >=1/4. Uniform bases in [1,N-1] either give a factor by gcd or a uniform unit. There are <=n distinct primes in Lambda, n=bit_length(N). Since C<= (sqrt(9/8)-1)*sqrt(N)+1 < q/10+1 <= (q-1)/2 <=Lambda, saturation suffices for a singleton. By coupling to exact constraints up to the first decoding error and a union bound, after k pairs the failure probability is <= n*(3/4)^k+k/(2^(t-1)-1). Choose k=ceil(log(2n/delta)/log(4/3)) and t=max(2,1+ceil(log2(1+2k/delta))) for failure <=delta. Final factor verification is exact. Phase-derived congruences are probabilistic, not unconditional certificates. A conditional per-pair output TV error eta adds at most k*eta; no physical bound on eta is established.

## Complexity

For ideal reversible constant modular multiplication of O(n²) gates, each pair uses O(n+t) controlled multiplications and O(poly(n,t)) classical rational reconstruction, CRT, modular powers, and verification. With fixed delta, k=O(log n), t=O(log log n), so total quantum gate count O(n³ log n). More explicitly O(n²(n+t)k) arithmetic gates, plus phase-estimation gates O(k(n+t)²). This is not a wall-clock or physical coherence bound, not an advantage over Shor, and not an efficient arbitrary-interval oracle. Per pair, n+1 abstract register wires plus arithmetic ancillas; no nine-qubit limit. The two phases cannot be split by a full reset. With correct accumulated modulus, worst-case phase count is <=ceil(log2(B²))+bit_length(B)+2t, so it decreases as B decreases, but an uninformative s=1 gives no progress.

## Reproduction

Python 3.10+ and NumPy:
    python -m pip install -r spectral/requirements.txt
    python -m unittest discover -s recursive -v
    python recursive/congruencias.py 31877 --seed 11

The numerical reference uses a fixed sample budget and padding, not the conservative theorem parameters. It has a classical memory guard in the CLI, not a hardware width restriction. Local earlier reference tests: 222771 eigenphase identities, 430 quotient identities, 11025 CRT checks, 128 joint distribution comparisons, 40 verified recoveries (39 phase paths and one classical gcd).

## Prior art

- Ekerå–Håstad, https://arxiv.org/abs/1702.00249
- Ekerå, https://arxiv.org/abs/2309.01754
- IBM, https://qiskit.qotlabs.org/learning/courses/fundamentals-of-quantum-algorithms/phase-estimation-and-factoring/shor-algorithm

The next research target is smaller coherent depth with an explicit resource tradeoff and noise validation.
