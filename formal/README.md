# Kernel-checked CEC mathematics (Lean 4)

This directory formalizes the deterministic algebraic core of CEC in [CEC.lean](CEC.lean). It uses only the Lean 4 standard distribution, pinned by the root lean-toolchain file. No project-specific axioms or unfinished proof placeholders are used. The formalization is not an end-to-end verification of the Python implementation or the quantum algorithm.

## Reproduce

From the repository root, with elan installed:

```sh
lean --version
lean -DwarningAsError=true formal/CEC.lean
```

The [Lean CI workflow](../.github/workflows/lean-formal.yml) executes this command on GitHub Actions, rejects unfinished proofs and native decision shortcuts, and uploads the proof log. The named main theorems print their transitive axioms. Standard Lean foundations (such as propositional extensionality and quotient soundness) are not additional CEC assumptions. The natural-number examples and the numerical acquisition budget use kernel-checked decision procedures.

## Theorem map

| Mathematical component | Lean declaration(s) |
|---|---|
| Transport verified relations across arbitrary coordinate maps | preimage_sound, preimage_composition, preimage_monotone, lift_verified, represented_preimage |
| Exact modular order characterization and powering | mod_power_multiple, least_order_iff, modular_power_order, residual_period_iff |
| Preserve a certified exponent divisor | compact_update, certified_transition, local_residual_divides, merge_and_update |
| Finite family of orders and LCM certificates | family_exponent_iff, merge_certificates |
| Residual period-one directions | trivial_axis, omit_identity_factor |
| Residual exponent and public bound | compact_residual, public_bound, compact_bound, compact_bound_strict |
| General totient amplification, saturation and stride | gcd_lcm_sum, totient_divisor, semiprime_compaction, semiprime_saturation, totient_stride_growth, quotient_bound_contract |
| Exact proper-factor verification and extraction | verified_factor_sound, gcd_factor_sound, nontrivial_square_root_factor |
| Numeric acquisition budget | acquisition_budget_13, acquisition_budget_12_insufficient, padding_10_sufficient, padding_9_insufficient |
| Preserve a feasible policy by retaining earlier choices | preserve_feasible_bound |

## Main formal result

For natural numbers E, M, s, assume M divides E and s divides E/M. The theorem certified_transition checks all four conclusions in a single conjunction:

```math
\begin{aligned}
Ms&\mid E,\\
E/(Ms)&=(E/M)/s,\\
\left\lfloor\frac{N-1}{2Ms}\right\rfloor
 &=\left\lfloor\frac{\lfloor(N-1)/(2M)\rfloor}{s}\right\rfloor,\\
\left\lfloor\frac{N-1}{2Ms}\right\rfloor
 &\le\left\lfloor\frac{N-1}{2M}\right\rfloor.
\end{aligned}
```

All divisions in Lean are natural-number floor divisions. Positive E, M and s are the intended CEC domain; positivity and the exponent upper bound are hypotheses in the theorems requiring them. No factorization of N is provided to the controller by these statements.

The proof of modular_power_order derives the annihilation/divisibility equivalence from a positive minimal modular order, using Euclidean division of the exponent; it does not postulate that equivalence. The semiprime arithmetic uses a separate general result with A=p-1 and B=q-1:

```math
\gcd\bigl(\mathrm{lcm}(A,B),\,A+B+AB\bigr)=\gcd(A,B).
```

The Lean proof divides by the gcd and proves that coprime a,b have gcd(ab,a+b)=1. If x divides lcm(A,B), the gcd monotonicity and lcm-product identities give x*gcd(x,A+B+AB) dividing AB. At x=lcm(A,B), equality holds. The formal semiprime specialization assumes 2E=lcm(A,B); it does not independently formalize the finite unit-group theorem that identifies E with the square-group exponent or Euler's totient formula for distinct primes. Those mathematical prerequisites are explained in [GENERAL.md](../GENERAL.md) and [OPTIMIZATION.md](../OPTIMIZATION.md).

The theorem nontrivial_square_root_factor proves the standard extraction for a canonical modular square root of unity strictly between 1 and N-1. It establishes that gcd(N,x-1) is a proper factor and constructs an exact complementary factor. The verified_factor_sound theorem covers any returned divisor meeting the exact range and remainder checks, independent of the source of its proposal.

## Formal boundary

The preimage theorems are predicate-level specifications valid for any coordinate maps. They do not verify the implementation of Smith/Hermite normal form, the integer-kernel basis algorithm, matrix transformations, or the dimension-count algorithm. The period-one and omission results establish the algebraic reason that a certified trivial coordinate may be dropped; the change-of-basis implementation still relies on the mathematical proof and regression tests. The proof of a finite-family exponent is an LCM identity, not a formal CRT analysis of all units.

The four numeric budget theorems check the rational tail expression at 12 and 13 draws and the padding comparison at 9 and 10 bits. They do not formalize the Fourier distribution, saturation probability, independence assumptions or the union-bound derivation of the error guarantee. The arithmetic circuit generators, reversible ancilla cleanup, asymptotic gate/space analysis, resource scheduler, LLL recovery, classical simulator and physical execution are not formally verified by this file. In particular the proved policy inclusion result concerns feasibility, not the runtime cost of searching an expanded policy library.

This separation is intentional: deterministic algebraic soundness is machine-checked, while the probabilistic and implementation claims retain their independent proofs, tests and stated hypotheses. The executable code is unchanged by this formalization.

## Attribution of the formal results

The order and lattice identities are classical. [Sutherland (2007), Algorithm 8.1 and Lemma 8.2](https://math.mit.edu/~drew/sutherland-phd.pdf) precedes the scalar exponent-accumulation update. [Dieulefait and Urroz (2024/2025), Lemma 3.3 and Corollary 3.4](https://doi.org/10.1007/s11128-025-05008-w) precedes the totient amplification and saturation identities. Nontrivial square-root extraction is standard in order-based factoring. The formal module checks their use in CEC's own definitions and transition contracts; it does not establish scientific priority. See [scientific antecedents and attribution](../README.md#scientific-antecedents-and-attribution).
