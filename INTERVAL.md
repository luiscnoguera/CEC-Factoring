# Exact interval decisions by projection of the integer hyperbola

For a public integer $N\ge4$, define $E_N(L,U)$ to mean that an integer $d$ in $[L,U)$ divides $N$. The implemented domain is $2\le L\le U\le\lfloor\sqrt N\rfloor+1$. The witness may be composite. The algorithm handles even inputs and repeated primes.

## Certificate and cost

For positive integers $s,r$, project each possible factor pair onto the integer $A=sd+rN/d$. On the real interval $[L,H]$, where $H=U-1$, the function $F(x)=sx+rN/x$ is convex. Its largest value occurs at an endpoint. Its minimum is the smaller endpoint value unless $sL^2\le rN\le sH^2$, in which case it is $2\sqrt{srN}$. Compute the ceiling of the minimum and floor of the maximum with integer arithmetic. For every integer $A$ in this closed range, test whether $A^2-4srN=b^2$ is a square. The two possible factors are $(A\pm b)/(2s)$. Check integrality, interval membership and the product exactly. A divisor produces a square because $b=|sd-rN/d|$; the explicit checks prove the converse. Thus exhausting the range certifies a negative result, including for a prime input. Rounding the *upper* end upward or dropping either root can respectively inflate the cost or discard a genuine divisor.

**Window theorem.** Let $w=H-L\ge1$ and $x=N/L^2$. Use the last regular continued-fraction convergent $s/r$ of $x$ with $r\le w$. If the expansion ends, the approximation is exact. Otherwise the next denominator exceeds $w$ and the determinant identity for consecutive convergents gives $|rx-s|\le1/w$. For $0\le t\le w$,

$$
F(L+t)-F(L)=t(s-rN/L^2)+\frac{rNt^2}{L^2(L+t)}.
$$

The absolute change is at most $1+Nw^3/L^3$. The image therefore contains at most $3+2Nw^3/L^3$ integers. The convergent takes polynomial bit time by Euclid. All discriminants and rational endpoints have $O(\log N)$ bits since $r\le w\le\sqrt N$ and $s\le rN/L^2+1$. With schoolbook arithmetic even a conservative cubic bit cost per square test remains polynomial. Two additional plans, direct scanning and $s=r=1$, give an upper bound equal to the minimum of their counts and the new count. The counters measure candidate tests; preprocessing and comparisons must be charged separately.

When $w=O(L/N^{1/3})$, a constant number of square tests decides the entire interval. When $L=\Theta(\sqrt N)$ this permits width $\Theta(N^{1/6})$, exponential in input bits. The computation uses only public endpoints. A factor-dependent choice of those endpoints is extra information. The global worst case remains exponential. This is a local application of rational multipliers in classical Fermat–Lehman factoring; no priority claim is made. In balanced semiprime partial-information problems, Coppersmith's lattice result can tolerate larger unknown suffixes (about a quarter of the bits of $N$). The attraction here is a short, elementary decoder providing exhaustive negative certificates for arbitrary integer inputs. [Lehman, 1974](https://electronicsandbooks.com/edt/manual/Magazine/M/Mathematics%20of%20Computation/1960-2002/pdf/1974_v028_n126/2005940.pdf) · [Coppersmith, 1997](https://doi.org/10.1007/s001459900030)

## What a fully general oracle would imply

An exact classical interval oracle of polynomial bit complexity would factor an arbitrary composite in polynomial time. Query the full smaller-divisor domain, bisect a positive interval and verify the survivor. Recursive splitting has fewer than $2\log_2 N$ nodes including leaves, since each prime factor is at least two. The oracle also recognizes prime leaves. This is a reduction, not a superpolynomial lower bound. Conversely, on the semiprime promise factoring suffices to decide interval existence by testing its factors. A quantum polynomial interval decider on that promise therefore already follows from Shor. For arbitrary factored integers, enumerating all divisors costs $\prod_i(e_i+1)$ for $N=\prod_i p_i^{e_i}$ and this need not be polynomial in input length. For fixed number of distinct primes it is polynomial, since each $e_i\le\log_2 N$. Pure black-box disjunction on $D$ independently specifiable candidate bits needs $D$ deterministic probes on an all-zero input by the unseen-bit adversary. Divisibility predicates impose arithmetic correlations, so that bound alone says nothing comparable about structured arithmetic algorithms.

## Reproduction

Run from the repository root:

~~~sh
python -m unittest discover -s invariants -p test_interval_linear.py -v
~~~

The tests enumerate every valid interval for $4\le N<420$, check slope and width bounds separately, exercise empty intervals and budget exhaustion, and verify a planted divisor in a 258-bit input over $2^{38}$ possible positions. The linear form with coefficients 16 and 1 has exactly one possible integer value in that test, whereas the unscaled sum has 4,123,168,604,145. This last test measures interval decision with supplied endpoints. Exhausted budgets yield an explicitly inconclusive response.
