# Independent short phase measurements

Fix a unit of **one** residual group with unknown order $r\le B$. Every shot uses a newly initialized work register in $|1\rangle$, the same element and phase precision, and retains one classical integer. Different elements would use unrelated denominators. This is a Seifert-family tradeoff with an explicit decoder and finite failure budget. [Seifert, CTRSA 2001](https://doi.org/10.1007/3-540-45353-9_24)

## A fixed-dimensional decoder

Choose an integer $d\ge3$ of independent shots, $T=8d$, $L=\lceil\sqrt{2^d(d+1)}\rceil$, and a power of two $Q$ with

$$
Q=2^{\lceil\log_2(12LTB\lceil(LB)^{1/d}\rceil)\rceil}.
$$

Given outputs $y_i$, form the lattice of row vectors $(Tq,qy_1-Qz_1,\ldots,qy_d-Qz_d)$ over integer $q,z_i$. Apply LLL with Lovász parameter $3/4$ and return the absolute first coordinate of the first basis vector divided by $T$ if it belongs to $[1,B]$. Its probability of returning exactly $r$ is at least

$$
1-\frac{d}{2(T-1)}-\sum_{m=2}^{\infty}m^{-d}-2^{-d}.
$$

This exceeds $1/2$ for every $d\ge3$, since the sum is at most $2^{-3}+\int_2^\infty x^{-3}dx=1/4$ and the Fourier term is at most $3/46$. Repeating entire batches with the same element and taking strict majority (counting abstentions against agreement) gives exponentially small error by Hoeffding; stop inconclusively if no strict majority. When feeding the result into CEC's divisor invariant, include this error. Checking modular exponentiation only verifies a multiple. For splitting by a verified multiple that weaker certificate can already suffice.

**Proof.** The latent residues $j_i$ are independent uniform modulo $r$ after full resets. The usual circular QPE tail (squared sine kernel bounded by $1/(4z^2)$ at distance $z$) implies, outside an event of probability $d/[2(T-1)]$, that integer lifts of the residues satisfy $|y_i-Qj_i/r|\le T$. The vector obtained by setting $q=r,z_i=j_i$ therefore has norm at most $Tr\sqrt{d+1}$. The first LLL basis vector has norm at most $2^{d/2}$ times the shortest vector norm. Consequently its coefficient $q$ satisfies $|q|\le Lr$ and each of its last coordinates has magnitude at most $LrT$. It cannot have $q=0$, since the shortest nonzero such vector has norm $Q$.

For positive $q\le Lr$ (reverse sign if necessary), any competitor of this size requires $\|qj_i/r\|_{\mathbb R/\mathbb Z}\le\epsilon=2LBT/Q$ in every coordinate. For $h=r/\gcd(q,r)>1$, each latent residue after multiplication is uniform on the $h$-grid. If $h\epsilon<1$, all residues would have to be zero there. Such a competitor implies a common prime divisor of $r,j_1,\ldots,j_d$; by a union bound over primes this has probability at most $\sum_{m\ge2}m^{-d}$. Otherwise a single coordinate passes with probability at most $(1+2\lfloor h\epsilon\rfloor)/h\le3\epsilon$. Union over at most $LB$ competitors gives $LB(3\epsilon)^d\le2^{-d}$. These bounds concern the unconditional latent indices; no uniformity after selection of accurate outcomes is assumed.

On the remaining event $q=ar$ for an integer $a$, and $|qj_i/r-z_i|\le\epsilon<1$ forces $z_i=aj_i$. The first reduced basis vector is a primitive lattice member since all LLL basis transformations are unimodular. Thus $|a|=1$. This proves exact recovery, including $r=1$.

**Resources.** At fixed $d$, each shot uses $(1+1/d)\log_2 B+O_d(1)$ controlled multiplications. The batch uses $d$ such shots. Exact LLL in fixed dimension runs in polynomial bit time in $\log B$. The implementation uses rational Gram–Schmidt and elementary integer basis operations. A constant number of batches suffices for any fixed failure tolerance. Relative to the sufficient single-shot rational-reconstruction schedule of about $2\log_2 B$ bits, sufficiently large $B$ allows shorter coherent arithmetic chains at increased total blocks. This comparison counts blocks at matched failure tolerance, with any amplification separately charged, and assumes equal multiplication costs. Native depth, physical execution and a win over other short-order schemes are unestablished. The coded statevector reference still uses $O(N)$ amplitudes.

## An exact lower limit for fresh-register Fourier sampling

For one ordinary order-finding Fourier shot with time indices $0,\ldots,Q-1$, tracing out the work gives an input-register matrix with entries $Q^{-1}\mathbf 1_{r\mid(x-x')}$. When $Q\le r$, that matrix is maximally mixed. All Fourier outputs are uniform, independent of $r$. Thus any number of adaptively chosen, independently reset shots with $Q\le\min(r_1,r_2)$ cannot distinguish these two order hypotheses from *these outcomes alone*. Induct on the common distribution of the classical transcript. This obstruction is specific to contiguous standard exponents and the prescribed work initialization; public arithmetic, differently spaced powers and other measurements have different information. Joining the low bits of independent outcomes into a longer number has no common eigenphase justification.

## Reproduction

Run from the repository root:

~~~sh
python -m unittest discover -s recursive -p test_short_phase.py -v
~~~

Tests include coprime and ambiguous numerators, separately initialized numerical work registers for multiplication by 2 modulo 35, and synthetic outputs suggesting 24 although the order is 12. The latter passes the exponent check and demonstrates why the error budget is needed.

## From three short shots to a verified factor

The executable `python -m recursive.short_split 1067` samples a uniform base, treats a proper gcd as terminal, and runs the three-shot decoder on its square with the public bound (N−1)/2. Even inputs and perfect powers have exact classical exits. For every remaining composite there are at least two distinct odd prime factors. Conditional on a uniform unit, the two local order valuations differ with probability at least 1/2 by the proof in [GENERAL.md](GENERAL.md). For *each* such base the batch gives the exact squared-base order with probability greater than 1/2. Then twice the decoded order annihilates that base and the same-base square chain splits N. Consequently each attempt succeeds with probability at least 1/4. At most the smallest k with (3/4)^k ≤ δ attempts suffice. False multiples passing exponent verification are harmless here because only a verified proper gcd is returned. This route never inserts an unverified order divisor into the persistent modulus. Its peak precision is lower for sufficiently large bounds; the three shots per attempt and all unsuccessful attempts count toward total work.
