import Lean

/-!
# CEC: certified compaction
Core Lean only. Natural-number arithmetic is exact. Relation transport is
generic over coordinate types; no assumption of full rank is needed.
Group-theoretic exponent characterizations are explicit hypotheses, not axioms.
-/

set_option autoImplicit false

namespace CEC

section Relations

universe u v w t
variable {X : Type u} {Y : Type v} {Z : Type w} {G : Type t}

def Preimage (A : Y → X) (R : X → Prop) : Y → Prop :=
  fun z => R (A z)

def Certified (f : X → G) (identity : G) (R : X → Prop) : Prop :=
  ∀ z, R z → f z = identity

def Insert (R : X → Prop) (z : X) : X → Prop :=
  fun x => R x ∨ x = z

theorem preimage_composition (R : X → Prop) (A : Y → X)
    (B : Z → Y) :
    Preimage B (Preimage A R) = Preimage (fun z => A (B z)) R := rfl

theorem preimage_sound (f : X → G) (identity : G)
    (R : X → Prop) (A : Y → X) (h : Certified f identity R) :
    Certified (fun z => f (A z)) identity (Preimage A R) := by
  intro z hz
  exact h (A z) hz

theorem preimage_monotone (R S : X → Prop) (A : Y → X)
    (h : ∀ x, R x → S x) (z : Y) (hz : Preimage A R z) :
    Preimage A S z := h (A z) hz

theorem insert_verified (f : X → G) (identity : G)
    (R : X → Prop) (z : X) (h : Certified f identity R)
    (hz : f z = identity) : Certified f identity (Insert R z) := by
  intro x hx
  rcases hx with hx | hx
  · exact h x hx
  · rw [hx]
    exact hz

theorem lift_verified (f : X → G) (identity : G)
    (R : X → Prop) (A : Y → X) (z : Y)
    (h : Certified f identity R) (hz : f (A z) = identity) :
    Certified f identity (Insert R (A z)) :=
  insert_verified f identity R (A z) h hz

-- Projection of the integer-kernel specification. H and A can be rectangular.
theorem represented_preimage (H : Z → X) (A : Y → X) (z : Y) :
    Preimage A (fun x => ∃ w, H w = x) z ↔ ∃ w, H w = A z := Iff.rfl

end Relations

section Arithmetic

/-- Exact residual period of a cyclic direction with a known period T. -/
theorem residual_period_iff (T M k : Nat) (hT : 0 < T) :
    T ∣ M * k ↔ T / Nat.gcd T M ∣ k := by
  let g := Nat.gcd T M
  have hg : 0 < g := Nat.gcd_pos_of_pos_left M hT
  have hfact : g * (T / g) = T :=
    Nat.mul_div_cancel' (Nat.gcd_dvd_left T M)
  constructor
  · intro h
    have hh : T ∣ g * k :=
      (Nat.dvd_gcd_mul_iff_dvd_mul (k := T) (n := M) (m := k)).2 h
    apply Nat.dvd_of_mul_dvd_mul_left hg
    change g * (T / g) ∣ g * k
    rw [hfact]
    exact hh
  · intro h
    have hh : g * (T / g) ∣ g * k :=
      Nat.mul_dvd_mul (Nat.dvd_refl g) h
    have hh' : T ∣ g * k := by simpa only [hfact] using hh
    exact (Nat.dvd_gcd_mul_iff_dvd_mul (k := T) (n := M) (m := k)).1 hh'

/-- A period characterization transfers to the powered direction.
The hypothesis can describe either a single element or all elements of a group. -/
theorem powered_annihilator (T M k : Nat) (hT : 0 < T)
    (annihilates : Nat → Prop) (spec : ∀ e, annihilates e ↔ T ∣ e) :
    annihilates (M * k) ↔ T / Nat.gcd T M ∣ k :=
  (spec (M * k)).trans (residual_period_iff T M k hT)

theorem certified_residual (E M k : Nat) (hE : 0 < E) (hM : M ∣ E) :
    E ∣ M * k ↔ E / M ∣ k := by
  simpa only [Nat.gcd_eq_right hM] using residual_period_iff E M k hE

/-- A period-one axis is trivial, so every exponent on it is a relation. -/
theorem trivial_axis (T M : Nat) (hT : 0 < T)
    (h : T / Nat.gcd T M = 1) (k : Nat) : T ∣ M * k := by
  apply (residual_period_iff T M k hT).2
  rw [h]
  exact Nat.one_dvd k

theorem compact_update (E M s : Nat) (hM : M ∣ E)
    (hs : s ∣ E / M) : M * s ∣ E := by
  have hh : M * s ∣ M * (E / M) :=
    Nat.mul_dvd_mul (Nat.dvd_refl M) hs
  simpa only [Nat.mul_div_cancel' hM] using hh

theorem compact_residual (E M s : Nat) :
    E / (M * s) = (E / M) / s :=
  (Nat.div_div_eq_div_mul E M s).symm

theorem compact_bound (N M s : Nat) :
    (N - 1) / (2 * (M * s)) = ((N - 1) / (2 * M)) / s := by
  rw [Nat.div_div_eq_div_mul, Nat.mul_assoc]

theorem compact_bound_nonincrease (N M s : Nat) :
    (N - 1) / (2 * (M * s)) ≤ (N - 1) / (2 * M) := by
  rw [compact_bound]
  exact Nat.div_le_self _ _

theorem compact_bound_strict (N M s : Nat)
    (hB : 0 < (N - 1) / (2 * M)) (hs : 1 < s) :
    (N - 1) / (2 * (M * s)) < (N - 1) / (2 * M) := by
  rw [compact_bound]
  exact Nat.div_lt_self hB hs

theorem merge_certificates (E M a b : Nat)
    (ha : a ∣ E / M) (hb : b ∣ E / M) :
    Nat.lcm a b ∣ E / M := Nat.lcm_dvd ha hb

theorem merge_and_update (E M a b : Nat) (hM : M ∣ E)
    (ha : a ∣ E / M) (hb : b ∣ E / M) :
    M * Nat.lcm a b ∣ E :=
  compact_update E M (Nat.lcm a b) hM (merge_certificates E M a b ha hb)

theorem public_bound (N E M : Nat) (hM : M ∣ E)
    (hpos : 0 < M) (hE : 2 * E ≤ N - 1) :
    E / M ≤ (N - 1) / (2 * M) := by
  apply (Nat.le_div_iff_mul_le (Nat.mul_pos (by decide : 0 < 2) hpos)).2
  calc
    E / M * (2 * M) = 2 * (M * (E / M)) := by ac_rfl
    _ = 2 * E := by rw [Nat.mul_div_cancel' hM]
    _ ≤ N - 1 := hE

/-- The arithmetic identity needed by the semiprime totient route.
A and B stand for p-1 and q-1. No balanced-factor assumption is used. -/
theorem coprime_product_sum (a b : Nat) (hc : Nat.gcd a b = 1) :
    Nat.gcd (a * b) (a + b) = 1 := by
  apply Nat.gcd_eq_one_iff.2
  intro k hk hs
  obtain ⟨u, v, hu, hv, rfl⟩ := Nat.dvd_mul.1 hk
  have huSum : u ∣ a + b := Nat.dvd_trans (Nat.dvd_mul_right u v) hs
  have hvSum : v ∣ a + b := Nat.dvd_trans (Nat.dvd_mul_left v u) hs
  have huB : u ∣ b := (Nat.dvd_add_iff_right hu).2 huSum
  have hvA : v ∣ a := (Nat.dvd_add_iff_left hv).2 hvSum
  have hu1 : u = 1 := (Nat.gcd_eq_one_iff.1 hc) u hu huB
  have hv1 : v = 1 := (Nat.gcd_eq_one_iff.1 hc) v hvA hv
  simp [hu1, hv1]

theorem gcd_lcm_sum (A B : Nat) (hApos : 0 < A) :
    Nat.gcd (Nat.lcm A B) (A + B + A * B) = Nat.gcd A B := by
  let g := Nat.gcd A B
  let a := A / g
  let b := B / g
  have hg : 0 < g := Nat.gcd_pos_of_pos_left B hApos
  have hA : g * a = A := Nat.mul_div_cancel' (Nat.gcd_dvd_left A B)
  have hB : g * b = B := Nat.mul_div_cancel' (Nat.gcd_dvd_right A B)
  have hc : Nat.gcd a b = 1 := Nat.gcd_div_gcd_div_gcd_of_pos_left hApos
  have hL : Nat.lcm A B = g * (a * b) := by
    apply Nat.eq_of_mul_eq_mul_left hg
    calc
      g * Nat.lcm A B = A * B := Nat.gcd_mul_lcm A B
      _ = (g * a) * (g * b) := by rw [hA, hB]
      _ = g * (g * (a * b)) := by ac_rfl
  have hS : A + B + A * B = g * (a + b + g * (a * b)) := by
    calc
      A + B + A * B = g*a + g*b + (g*a)*(g*b) := by rw [hA, hB]
      _ = g * (a + b + g * (a * b)) := by
        simp only [Nat.mul_add] <;> ac_rfl
  calc
    Nat.gcd (Nat.lcm A B) (A+B+A*B) =
        Nat.gcd (g*(a*b)) (g*(a+b+g*(a*b))) := by rw [hL, hS]
    _ = g * Nat.gcd (a*b) (a+b+g*(a*b)) := Nat.gcd_mul_left _ _ _
    _ = g := by rw [Nat.gcd_add_mul_right_right, coprime_product_sum a b hc, Nat.mul_one]

/-- For every x dividing lcm(A,B), x*gcd(x,A+B+AB) divides AB. -/
theorem totient_divisor (A B x : Nat) (hApos : 0 < A)
    (hx : x ∣ Nat.lcm A B) :
    x * Nat.gcd x (A + B + A * B) ∣ A * B := by
  have hg : Nat.gcd x (A+B+A*B) ∣ Nat.gcd A B := by
    rw [← gcd_lcm_sum A B hApos]
    exact Nat.gcd_dvd_gcd_of_dvd_left _ hx
  have h := Nat.mul_dvd_mul hx hg
  rw [Nat.mul_comm (Nat.lcm A B) (Nat.gcd A B), Nat.gcd_mul_lcm] at h
  exact h

theorem totient_saturation (A B : Nat) (hApos : 0 < A) :
    Nat.lcm A B * Nat.gcd (Nat.lcm A B) (A+B+A*B) = A*B := by
  rw [gcd_lcm_sum A B hApos, Nat.mul_comm, Nat.gcd_mul_lcm]

/-- Match the public integer N-1 to the expression used above. -/
theorem modulus_minus_one (A B : Nat) :
    (A+1)*(B+1)-1 = A+B+A*B := by
  simp only [Nat.mul_add, Nat.add_mul, Nat.mul_one, Nat.one_mul]
  omega

theorem semiprime_compaction (A B M E : Nat) (hApos : 0 < A)
    (hE : 2 * E = Nat.lcm A B) (hM : M ∣ E) :
    (2*M) * Nat.gcd (2*M) ((A+1)*(B+1)-1) ∣ A*B := by
  rw [modulus_minus_one]
  apply totient_divisor A B (2*M) hApos
  rw [← hE]
  exact Nat.mul_dvd_mul (Nat.dvd_refl 2) hM

theorem semiprime_saturation (A B E : Nat) (hApos : 0 < A)
    (hE : 2 * E = Nat.lcm A B) :
    (2*E) * Nat.gcd (2*E) ((A+1)*(B+1)-1) = A*B := by
  rw [modulus_minus_one, hE]
  exact totient_saturation A B hApos

/-- The public stride grows by an integer multiple of s. -/
theorem totient_stride_growth (N M s : Nat) :
    ((2*M) * Nat.gcd (2*M) (N-1)) * s ∣
      (2*(M*s)) * Nat.gcd (2*(M*s)) (N-1) := by
  have hms : 2*M ∣ 2*(M*s) := by
    rw [← Nat.mul_assoc]
    exact Nat.dvd_mul_right _ _
  have hg := Nat.gcd_dvd_gcd_of_dvd_left (N-1) hms
  have h := Nat.mul_dvd_mul (Nat.dvd_refl ((2*M)*s)) hg
  simpa only [Nat.mul_assoc, Nat.mul_left_comm, Nat.mul_comm] using h

/-- An exact product check cannot accept a trivial divisor. -/
def VerifiedFactor (N d : Nat) : Prop :=
  1 < d ∧ d < N ∧ N % d = 0

theorem verified_factor_sound (N d : Nat) (h : VerifiedFactor N d) :
    ∃ q : Nat, 1 < d ∧ 1 < q ∧ d*q = N := by
  obtain ⟨hd, hlt, hmod⟩ := h
  obtain ⟨q, hq⟩ := Nat.dvd_of_mod_eq_zero hmod
  refine ⟨q, hd, ?_, hq.symm⟩
  cases q with
  | zero => simp at hq; omega
  | succ q =>
    cases q with
    | zero => simp at hq; omega
    | succ q => omega

theorem gcd_factor_sound (N x : Nat) (h1 : 1 < Nat.gcd N x)
    (h2 : Nat.gcd N x < N) :
    ∃ q : Nat, 1 < Nat.gcd N x ∧ 1 < q ∧ Nat.gcd N x * q = N := by
  apply verified_factor_sound
  exact ⟨h1, h2, Nat.mod_eq_zero_of_dvd (Nat.gcd_dvd_left N x)⟩


/-- Any multiple of an annihilating modular period annihilates the base. -/
theorem mod_power_multiple (N b r : Nat) (hN : 1 < N)
    (hr : b^r % N = 1) (q : Nat) : b^(r*q) % N = 1 := by
  induction q with
  | zero => simp [Nat.mod_eq_of_lt hN]
  | succ q ih =>
    rw [Nat.mul_succ, Nat.pow_add, Nat.mul_mod, ih, hr]
    exact Nat.mod_eq_of_lt hN

/-- A positive minimal modular order divides every annihilating exponent.
This is a theorem about modular powers, not an assumed order specification. -/
theorem least_order_iff (N b r k : Nat) (hN : 1 < N)
    (hrpos : 0 < r) (hr : b^r % N = 1)
    (hmin : ∀ j : Nat, 0 < j → b^j % N = 1 → r ≤ j) :
    b^k % N = 1 ↔ r ∣ k := by
  constructor
  · intro hk
    have hrem : b^(k%r)%N = 1 := by
      calc
        b^(k%r)%N = ((b^(k%r)%N)*1)%N := by simp
        _ = ((b^(k%r)%N)*(b^(r*(k/r))%N))%N := by
          rw [mod_power_multiple N b r hN hr (k/r)]
        _ = b^k%N := by rw [← Nat.mul_mod, ← Nat.pow_add, Nat.mod_add_div]
        _ = 1 := hk
    apply Nat.dvd_of_mod_eq_zero
    have hlt := Nat.mod_lt k hrpos
    by_cases hz : k%r = 0
    · exact hz
    · have hle := hmin (k%r) (Nat.pos_of_ne_zero hz) hrem
      omega
  · rintro ⟨q, rfl⟩
    exact mod_power_multiple N b r hN hr q

/-- Exact residual order of an actual modular power. -/
theorem modular_power_order (N b r M k : Nat) (hN : 1 < N)
    (hrpos : 0 < r) (hr : b^r % N = 1)
    (hmin : ∀ j : Nat, 0 < j → b^j % N = 1 → r ≤ j) :
    (b^M)^k % N = 1 ↔ r / Nat.gcd r M ∣ k := by
  rw [← Nat.pow_mul]
  exact (least_order_iff N b r (M*k) hN hrpos hr hmin).trans
    (residual_period_iff r M k hrpos)

/-- Residual local orders divide a certified global residual exponent. -/
theorem local_residual_divides (r E M : Nat) (hr : 0 < r)
    (hrE : r ∣ E) (hM : M ∣ E) :
    r / Nat.gcd r M ∣ E / M := by
  apply (residual_period_iff r M (E/M) hr).1
  rw [Nat.mul_div_cancel' hM]
  exact hrE

/-- A general finite family of periods can be accumulated by lcm. -/
def familyExponent : List Nat → Nat
  | [] => 1
  | r :: rs => Nat.lcm r (familyExponent rs)

theorem family_exponent_iff (rs : List Nat) (k : Nat) :
    familyExponent rs ∣ k ↔ ∀ r, r ∈ rs → r ∣ k := by
  induction rs with
  | nil => simp [familyExponent]
  | cons r rs ih =>
    constructor
    · intro h t ht
      rcases List.mem_cons.mp ht with ht | ht
      · subst t
        exact Nat.dvd_trans (Nat.dvd_lcm_left r (familyExponent rs)) h
      · have htail : familyExponent rs ∣ k :=
          Nat.dvd_trans (Nat.dvd_lcm_right r (familyExponent rs)) h
        exact ih.mp htail t ht
    · intro h
      exact Nat.lcm_dvd (h r (List.mem_cons_self ..))
        (ih.mpr (fun t ht => h t (List.mem_cons_of_mem r ht)))

/-- If the new stride is divisible by s times the previous stride,
the quotient's public upper bound contracts by at least s. -/
theorem quotient_bound_contract (U D Dnext s : Nat)
    (hD : 0 < D) (hs : 0 < s) (hDnext : 0 < Dnext)
    (h : D*s ∣ Dnext) :
    U / Dnext ≤ (U / D) / s := by
  rw [Nat.div_div_eq_div_mul]
  exact Nat.div_le_div_left (Nat.le_of_dvd hDnext h) (Nat.mul_pos hD hs)

/-- Integer numerator and denominator for the prime-tail expression in RESEARCH.md.
These verify the budget arithmetic, not the probabilistic derivation of the bound. -/
def tailNum (k : Nat) : Nat :=
  3^k * 9^k * 5^k * (2*(k-1)) +
  5^k * 4^k * 5^k * (2*(k-1)) +
  2^k * 4^k * 9^k * (2*(k-1)+5)

def tailDen (k : Nat) : Nat := 4^k * 9^k * 5^k * (2*(k-1))

theorem acquisition_budget_13 : 40 * tailNum 13 ≤ tailDen 13 := by
  decide

theorem acquisition_budget_12_insufficient : tailDen 12 < 40 * tailNum 12 := by
  decide

theorem padding_10_sufficient : 40 * 13 ≤ 2 * (2^(10-1)-1) := by decide

theorem padding_9_insufficient : 2 * (2^(9-1)-1) < 40 * 13 := by decide



/-- A verified root of unity different from both global signs produces a
proper gcd. The input root is represented in the canonical interval. -/
theorem nontrivial_square_root_factor (N x : Nat)
    (hx : 1 < x) (hplus : x+1 < N) (hsq : (x*x)%N = 1) :
    ∃ q : Nat, 1 < Nat.gcd N (x-1) ∧
      1 < q ∧ Nat.gcd N (x-1) * q = N := by
  have hprod : (x-1)*(x+1) = x*x-1 := by
    have h := congrArg (fun t : Nat => t*x) (show x-1+1=x by omega)
    simp only [Nat.add_mul, Nat.one_mul] at h
    rw [Nat.mul_add, Nat.mul_one]
    omega
  have hdiv : N ∣ (x-1)*(x+1) := by
    rw [hprod]
    have h := Nat.mod_add_div (x*x) N
    rw [hsq] at h
    exact ⟨(x*x)/N, by omega⟩
  have hgpos : 0 < Nat.gcd N (x-1) :=
    Nat.gcd_pos_of_pos_left _ (by omega)
  have hgle : Nat.gcd N (x-1) ≤ x-1 :=
    Nat.le_of_dvd (show 0 < x-1 by omega) (Nat.gcd_dvd_right N (x-1))
  have hglt : Nat.gcd N (x-1) < N := by omega
  have hgn : Nat.gcd N (x-1) ≠ 1 := by
    intro h
    have hd := (Nat.dvd_gcd_mul_iff_dvd_mul
      (k := N) (n := x-1) (m := x+1)).2 hdiv
    rw [h, Nat.one_mul] at hd
    have hle := Nat.le_of_dvd (show 0 < x+1 by omega) hd
    omega
  exact gcd_factor_sound N (x-1) (by omega) hglt

/-- A trivial generator can be omitted from a modular product. -/
theorem omit_identity_factor (N x y : Nat) (hy : y%N = 1) :
    (x*y)%N = x%N := by
  rw [Nat.mul_mod, hy, Nat.mul_one]
  simp

/-- The deterministic part of one certified CEC transition. -/
theorem certified_transition (N E M s : Nat)
    (hM : M ∣ E) (hs : s ∣ E/M) :
    M*s ∣ E ∧
      E/(M*s) = (E/M)/s ∧
      (N-1)/(2*(M*s)) = ((N-1)/(2*M))/s ∧
      (N-1)/(2*(M*s)) ≤ (N-1)/(2*M) :=
  ⟨compact_update E M s hM hs, compact_residual E M s,
    compact_bound N M s, compact_bound_nonincrease N M s⟩

/-- Adding choices cannot remove a previously achievable resource bound.
The two predicates describe feasibility under identical constraints. -/
theorem preserve_feasible_bound {P : Type} (old new : P → Prop)
    (cost : P → Nat) (budget : Nat)
    (h : ∀ p, old p → new p)
    (witness : ∃ p, old p ∧ cost p ≤ budget) :
    ∃ p, new p ∧ cost p ≤ budget := by
  obtain ⟨p, hp, hc⟩ := witness
  exact ⟨p, h p hp, hc⟩


end Arithmetic

-- Closed arithmetic checks use kernel-checked decidability.
example : (2 * 30) * Nat.gcd (2 * 30) (1067 - 1) ∣ 10 * 96 := by decide
example : (2 * 240) * Nat.gcd (2 * 240) (1067 - 1) = 10 * 96 := by decide
example : (1067 - 1) / (2 * 30) = 17 := by decide
example : VerifiedFactor 1067 11 := by
  exact ⟨by decide, by decide, by decide⟩

-- Review the transitive trusted assumptions of the main results in CI.
#print axioms preimage_composition
#print axioms preimage_sound
#print axioms lift_verified
#print axioms residual_period_iff
#print axioms powered_annihilator
#print axioms least_order_iff
#print axioms modular_power_order
#print axioms family_exponent_iff
#print axioms local_residual_divides
#print axioms quotient_bound_contract
#print axioms acquisition_budget_13
#print axioms compact_update
#print axioms public_bound
#print axioms semiprime_compaction
#print axioms semiprime_saturation
#print axioms totient_stride_growth
#print axioms verified_factor_sound
#print axioms nontrivial_square_root_factor
#print axioms omit_identity_factor
#print axioms certified_transition
#print axioms preserve_feasible_bound

end CEC
