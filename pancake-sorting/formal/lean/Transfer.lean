/-
§4 finite transfer. Choose a positive integer a with 1/a ≤ ρ. The
parameters V, D can be set to V(R), V(2R). The conclusion gives a gap
1/(6 B) for this particular putative limit and its fixed data. The
existence of those data, the realization of the plans and uniformity
of their error bounds are external hypotheses.
-/
import Packing
set_option autoImplicit false
set_option maxHeartbeats 3000000
namespace PancakeAudit.Transfer
open Packing

/-- Remove roots near both families of endpoints. The interval count λ
satisfies K*λ ≤ 2*n when λ = ceil(n/K), n ≥ K ≥ 1. -/
theorem remove_ends (a V n K parts roots good : Nat)
    (scale : 32*a*V ≤ K) (partsBound : K*parts ≤ 2*n)
    (many : n ≤ 2*a*roots) (near : roots ≤ good + 4*V*parts) :
    n ≤ 4*a*good := by
  have ke := Nat.le_trans (Nat.mul_le_mul_right parts scale) partsBound
  have ng := Nat.le_trans many (Nat.mul_le_mul_left (2*a) near)
  rw [Nat.mul_add] at ng
  rw [show 2*a*(4*V*parts) = 8*(a*V*parts) by
       rw [show (8:Nat) = 2*4 by decide]; ac_rfl,
      show 2*a*good = 2*(a*good) by ac_rfl] at ng
  rw [show 32*a*V*parts = 32*(a*V*parts) by ac_rfl] at ke
  rw [show 4*a*good = 4*(a*good) by ac_rfl]
  omega

/-- Use one quarter of the guaranteed gain for the interval cost and
one quarter for the remaining sublinear term q. -/
theorem leave_gap (B C n K parts q sel d : Nat)
    (size : n ≤ B*sel)
    (step : 3*d + sel ≤ 4*n + C*parts + 3*q)
    (intervalScale : 8*B*C ≤ K) (partsBound : K*parts ≤ 2*n)
    (small : 12*B*q ≤ n) :
    6*B*d + n ≤ 8*B*n := by
  have i := Nat.le_trans (Nat.mul_le_mul_right parts intervalScale) partsBound
  have c := Nat.mul_le_mul_left B step
  rw [show 8*B*C*parts = 8*(B*(C*parts)) by ac_rfl] at i
  rw [show 12*B*q = 4*(B*(3*q)) by
        rw [show (12:Nat) = 4*3 by decide]; ac_rfl] at small
  simp only [Nat.mul_add] at c
  rw [show B*(3*d) = 3*(B*d) by ac_rfl, show B*(4*n) = 4*(B*n) by ac_rfl] at c
  rw [show 6*B*d = 6*(B*d) by ac_rfl, show 8*B*n = 8*(B*n) by ac_rfl]
  omega

/-- The finite plan hypotheses after selection. The interval coefficients
are parameters, so the proof needs no particular constants for cleanup
or for the plan estimate. q is a nonnegative upper bound on the remainder. -/
def Realized (n parts q d sel loss cost : Nat) : Prop :=
  ∃ edges : Nat,
    2*n + sel ≤ 3*edges + 3*(loss*parts) ∧
    d + edges ≤ 2*n + cost*parts + q

theorem add_costs {n parts q d sel loss cost : Nat}
    (real : Realized n parts q d sel loss cost) :
    3*d + sel ≤ 4*n + (3*(loss+cost))*parts + 3*q := by
  obtain ⟨e,h₁,h₂⟩ := real
  rw [Nat.mul_assoc 3 (loss+cost) parts, Nat.add_mul loss cost, Nat.mul_add 3 (loss*parts)]
  omega

/-- Choose the protected data, loss and cost before K. Once K is fixed,
take n large enough for the sublinear error bound. The proof constructs
a compatible separated subfamily from the root count. -/
theorem finite_transfer {X I : Type} (req : Request X I) (close : X → X → Bool)
    (ks : List I) (xs : List X) (m D a B V n K parts q roots d loss cost : Nat)
    (budget : B = 4*a*(3^m * D))
    (many : n ≤ 2*a*roots) (near : roots ≤ xs.length + 4*V*parts)
    (uniq : ks.Nodup) (cap : ∀ x ∈ xs, load req x ks ≤ m)
    (self : ∀ x, close x x = true) (deg : ∀ x, (xs.filter (close x)).length ≤ D)
    (endpointScale : 32*a*V ≤ K)
    (intervalScale : 8*B*(3*(loss+cost)) ≤ K) (partsBound : K*parts ≤ 2*n)
    (small : 12*B*q ≤ n)
    (plans : ∀ f zs, feasible req close ks xs f zs →
      Realized n parts q d zs.length loss cost) :
    6*B*d + n ≤ 8*B*n := by
  have enough := remove_ends a V n K parts roots xs.length endpointScale partsBound many near
  obtain ⟨f,zs,ok,amount⟩ := selection req close m D ks xs uniq cap self deg
  have size : n ≤ B * zs.length := by
    rw [budget,Nat.mul_assoc (4*a)]
    exact Nat.le_trans enough (Nat.mul_le_mul_left _ amount)
  exact leave_gap _ _ _ _ _ _ _ _ size (add_costs (plans f zs ok))
    intervalScale partsBound small

/-- Elementary contradiction with the lower bound d/n > 4/3 - 1/j,
expressed using only integral arithmetic. No use of QSW Theorem 1. -/
theorem no_near_extremal (B n d j : Nat) (pos : 0 < B) (late : 6*B ≤ j)
    (gain : 6*B*d + n ≤ 8*B*n) (near : 4*j*n < 3*j*d + 3*n) : False := by
  have u := Nat.mul_le_mul_left j gain
  have v := Nat.mul_lt_mul_of_pos_left near (Nat.mul_pos (by decide : 0 < 2) pos)
  have t := Nat.mul_le_mul_right n late
  rw [Nat.mul_add,show j*(6*B*d) = 2*B*(3*j*d) by
        rw [show (6:Nat) = 2*3 by decide]; ac_rfl,
      show j*(8*B*n) = 2*B*(4*j*n) by
        rw [show (8:Nat) = 2*4 by decide]; ac_rfl] at u
  rw [Nat.mul_add] at v
  rw [show 6*B*n = 2*B*(3*n) by rw [show (6:Nat) = 2*3 by decide]; ac_rfl] at t
  omega

#print axioms remove_ends
#print axioms leave_gap
#print axioms finite_transfer
#print axioms no_near_extremal
end PancakeAudit.Transfer
