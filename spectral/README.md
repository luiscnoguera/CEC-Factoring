# Estimación iterativa de orden

El [dictamen unificado](../AUDITORIA.md) contiene la revisión de estas demostraciones y sus hipótesis.

## Scope and architecture

No project-wide nine-qubit limit exists. The original nine-wire CRT kernel is preserved as a historical implementation and small hardware experiment, not a constraint on future algorithms. This module simulates ideal iterative phase estimation with n work wires and one recycled control (plus whatever arithmetic ancillas a physical realization needs). It does not implement a physical gate decomposition or certify a noisy backend. It is a Shor-family order-finding construction with group-power preprocessing and verified classical accumulation; it is not a new efficient interval oracle or an improvement in asymptotic complexity over known quantum factoring algorithms.

Python 3.10+ and NumPy:
```sh
python -m pip install -r spectral/requirements.txt
python -m unittest discover -s spectral -v
python spectral/spectral.py
```

## 1. Order quotient and a uniform bound

Let N>=3, gcd(a,N)=1, r=ord_N(a), K>=1 and u=a^K mod N. For any positive t, u^t=1 iff r divides Kt. Write d=gcd(r,K); dividing by d leaves coprime r/d and K/d, so the least such t is s=r/d.

For a promised N=pq with distinct odd primes, and any even K, Fermat's theorem gives u^((p-1)/2)=1 mod p and likewise mod q. By CRT,
s divides lcm((p-1)/2,(q-1)/2), hence s <= (p-1)(q-1)/4 < N/4.
The public bound B=floor((N-1)/4) is therefore valid, without knowing p or q. In the absence of this promise the code uses B=N-1, since s<=phi(N)<=N-1. A smaller externally supplied bound is an explicit additional promise; verification prevents false factors but no recovery guarantee applies if it is wrong.

For even K, the uniform bound reduces the standard sufficient phase precision m=ceil(log2(B^2)) (at least one bit) by about four bits versus the generic N-1 bound. This is a bound on precision, not a guaranteed fourfold reduction of the actual order. No large asymptotic saving is established. The examples use K=2, not a chosen factor-dependent exponent.

There is also a rigorous obstruction to any *fixed* exponent K guaranteeing strict reduction for every semiprime and base. Choose an odd prime ell not dividing K and a prime p dividing 2^ell-1. Then ord_p(2)=ell, since ell is prime and 2 is not 1 modulo p. Take any distinct odd prime q and choose a by CRT with a=2 mod p and a=1 mod q. Then ord_N(a)=ell and ord_N(a^K)=ell. Thus fixed K cannot uniformly remove even one nontrivial order factor. This does not rule out adaptive N-dependent methods. For K=2 a concrete example is N=77,a=4: both orders are 15.

## 2. Iterative phase estimation and classical accumulation

The padded work-register permutation U maps x to ux mod N for x<N and fixes x>=N. Its orbit of |1> has size s, with uniform squared overlap 1/s on eigenstates of phases j/s for j=0,...,s-1. Let Q=2^m>=B^2. Starting the work register at |1>, the conventional Fourier measurement distribution is the uniform mixture over j of the squared geometric-series amplitudes Q^-1 sum_{x=0}^{Q-1} exp(2*pi*i*x*(j/s-y/Q)). The probability of the nearest integer y to Q*j/s is at least 4/pi^2, by the usual sine bound (including exact phases by continuity).

The implementation recycles one control qubit. At step h=0,...,m-1, with lower measured bits y, apply controlled U^(2^(m-1-h)), the feedback rotation exp(-2*pi*i*y/2^(h+1)), Hadamard and measurement. The work-state branches are (psi +/- exp(-2*pi*i*y/2^(h+1))*U^(2^(m-1-h))*psi)/2. On an eigenstate their branch probabilities are the corresponding Fourier factors, whose product equals the geometric-series probability; orthogonality then gives the same mixture for |1>. The tests compare *all* output probabilities for three controls with an independent QFT calculation. Each full sample starts from |1>. Resetting the work register *within* a sample is not valid. The simulator uses explicit permutations and floating-point statevectors, with exponential memory; the controller receives only measured integers, never an order or factor.

For a nearest phase outcome, |y/Q-j/s|<=1/(2Q)<=1/(2B^2). Two different reduced rationals with denominators <=B differ by at least 1/B^2 (strict for B>1 if the denominators are both B). Thus nearest bounded rational reconstruction recovers the reduced fraction j/s. Its denominator is d=s/gcd(s,j). For each prime power ell^e exactly dividing s, d contains ell^e whenever ell does not divide j. This event has probability >=1/2 under the uniform eigenphase, so a sample supplies that entire prime power with probability at least c=2/pi^2. For s=1, accumulation is unnecessary.

Accumulate denominators R=lcm(d_1,...,d_k), including potentially erroneous ones. The event that s does not divide R has probability at most
n*(1-c)^k, where n=bit_length(N); there are at most n distinct prime factors. Samples may be independently reset. If each conditional output distribution is within total variation eta<c of the ideal full-sample distribution, the same argument gives n*(1-c+eta)^k; the probability statement is conditional on this whole-session noise bound, not a gate error or a validated hardware claim. The controller never assumes R equals the order: it accepts only if u^R=1, which proves that s divides R. A wrong denominator may increase R, but cannot cause an incorrect factor to pass exact verification. With k samples R has O(kn) bits; arithmetic on it is polynomial in k and n.

## 3. Recovering a factor from a verified multiple

Once u^R=1, E=KR is a multiple of the original order, even if the quotient removed all its powers of two. Write E=2^t h, h odd. Starting at x=a^h mod N, square until one is reached, checking gcd(x-1,N) at each step. The sequence must reach one in <=t squarings. For N=pq, let v_p,v_q be the 2-adic valuations of ord_p(a),ord_q(a). Since E is a multiple of both orders and h is odd, the local orders of a^h are 2^v_p and 2^v_q. If v_p differs from v_q, at the earlier local arrival at one exactly one prime divides x-1; the gcd is proper. If they coincide, the method may return no factor.

For a uniformly random unit, CRT makes the two local residues independent and uniform. The 2-primary component of each finite field multiplicative group is cyclic of size 2^b, b>=1. The valuation distribution is 2^-b at zero and 2^(j-1-b) for 1<=j<=b. Its largest mass is <=1/2. Hence the probability that the two valuations coincide is <=1/2, by conditioning on either. A uniformly chosen a in [1,N-1] either gives an immediate proper gcd or, conditional on being a unit, has probability >=1/2 of being a splitting base. With sufficient phase samples to bound failure by delta for every unit, the per-base splitting probability is >=(1-delta)/2. Independent new bases give a geometrically decreasing failure bound. The reference demo uses fixed base 2, not the randomized outer loop. No successful factor is reported without exact multiplication verification.

## 4. Cost and remaining research

At most m controlled constant modular multiplications per phase sample, with a recycled control; each multiplication must be compiled into reversible arithmetic with ancillas, routing, noise and depth charged. Ideal polynomial-time order finding with arithmetic circuits is already known from Shor. The new code is an abstract controlled-permutation simulation, not an elementary-gate implementation. There is no guarantee that its complete coherent session fits a small noisy processor; the whole-session TV hypothesis may be difficult to satisfy. Full reset between sessions is sound, not between work-register operations. A stronger general compression of order or of coherent arithmetic, with verified physical noise and cost, remains open in this project. No arbitrary-interval efficient oracle is obtained.

## 5. Reproduced controls (local NumPy simulation)

All four unit tests passed: 10,104 exact order/bound identities, three full Fourier-distribution comparisons, 12 independent seeded recoveries of small semiprimes, verification/counterexample controls. Four default-seed examples (K=2, base 2):

| N | Bound B | Generic phase bits | Reduced phase bits | Abstract register wires | Samples | Factors |
|---:|---:|---:|---:|---:|---:|---|
|10001|2500|27|23|15|2|73 × 137|
|10403|2600|27|23|15|2|103 × 101|
|9797|2449|27|23|15|2|101 × 97|
|9991|2497|27|23|15|2|103 × 97|


These are numerical simulations, not measured hardware performance or a representative success-rate benchmark for random large composites.

## Prior work

- Shor, Polynomial-Time Algorithms for Prime Factorization and Discrete Logarithms on a Quantum Computer, https://arxiv.org/abs/quant-ph/9508027
- Griffiths and Niu, Semiclassical Fourier Transform for Quantum Computation, https://arxiv.org/abs/quant-ph/9511007
- Ekerå, On the Success Probability of Quantum Order Finding, https://doi.org/10.1145/3655026
- Ekerå, Quantum algorithms for computing general discrete logarithms and orders with tradeoffs, https://eprint.iacr.org/2018/797
- Regev, An Efficient Quantum Factoring Algorithm, https://arxiv.org/abs/2308.06572
- Ragavan and Vaikuntanathan, Space-Efficient and Noise-Robust Quantum Factoring, https://arxiv.org/abs/2310.00899
