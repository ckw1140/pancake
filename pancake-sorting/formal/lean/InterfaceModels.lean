/-
Two independent infinite countermodels to weakening hypotheses of PancakeAudit.
These do not contradict the proposed sorting theorem.
-/
import PancakeAudit
set_option autoImplicit false
set_option maxHeartbeats 2000000
namespace PancakeAudit.InterfaceModels

/- Without notFull even the original companion pattern admits a full line. -/
def alternating (x y : Int) : Prop := y = if x % 2 = 0 then x + 2 else x - 2

theorem even_segments (x : Int) : Segment alternating x 2 := by
  unfold Segment alternating
  split <;> split <;> omega

theorem need_notFull :
    Forced alternating ∧
    (∀ x a b, alternating x a → alternating x b → a = b) ∧
    (∀ x a b, alternating a x → alternating b x → a = b) ∧
    (∃ d, Occupied alternating d) ∧
    (∀ x, (∃ y, alternating y x) ∧ (∃ z, alternating x z)) := by
  have force : Forced alternating := by
    intro i d hd h
    have deq : d = 2 := by
      unfold Segment alternating at h
      split at h <;> split at h <;> omega
    subst d
    exact ⟨⟨2, by decide, by decide, even_segments _⟩,
      ⟨2, by decide, by decide, even_segments _⟩⟩
  have out1 : ∀ x a b, alternating x a → alternating x b → a = b := by
    intro x a b h k
    exact h.trans k.symm
  have in1 : ∀ x a b, alternating a x → alternating b x → a = b := by
    intro x a b h k
    unfold alternating at h k
    split at h <;> split at k <;> omega
  have occ : ∃ d, Occupied alternating d := ⟨2, by decide, 0, even_segments _⟩
  exact ⟨force, out1, in1, occ, full_line _ force occ out1 in1⟩

/- The window input is indispensable even with two actual bi-infinite orders. -/
abbrev Point := Bool × Int
def P (x : Point) : Point := (!x.1, x.2 + if x.1 then 2 else 0)
def Q (x : Point) : Point := (x.1, x.2 - 1)
def qLine (x : Point) := x.1
def pLine (x : Point) := x.2 % 2
def phase (x : Point) := res x.2
def T (a : Bool) := !a
def U (i : Int) := 1 - i
def π (a : Bool) (r : Phase) := if a then prev r else r

theorem twoP (a : Bool) (i : Int) : P (P (a,i)) = (a,i+2) := by
  cases a <;> simp [P]

private theorem reach (x : Point) (a : Bool) (i : Int) (h : Walk P x (a,i)) :
    ∀ j : Int, i % 2 = j % 2 → Walk P x (a,j) := by
  have up : ∀ n : Nat, Walk P x (a,i + 2*(n : Int)) := by
    intro n
    induction n with
    | zero => simpa using h
    | succ n ih =>
      have u := ih.along.along
      rw [twoP] at u
      rw [show i + 2*(↑(n+1) : Int) = (i+2*n)+2 by omega]
      exact u
  have down : ∀ n : Nat, Walk P x (a,i - 2*(n : Int)) := by
    intro n
    induction n with
    | zero => simpa using h
    | succ n ih =>
      apply Walk.back
      apply Walk.back
      rw [twoP, show i - 2*(↑(n+1) : Int) + 2 = i-2*n by omega]
      exact ih
  intro j hj
  by_cases gt : i ≤ j
  · have e : j = i + 2*((((j-i)/2).toNat) : Int) := by omega
    exact e.symm ▸ up ((j-i)/2).toNat
  · have e : j = i - 2*((((i-j)/2).toNat) : Int) := by omega
    exact e.symm ▸ down ((i-j)/2).toNat

theorem complete : ∀ x y, pLine x = pLine y → Walk P x y := by
  rintro ⟨a,i⟩ ⟨b,j⟩ e
  change i % 2 = j % 2 at e
  by_cases h : a = b
  · subst b
    exact reach _ _ _ (.nil) j e
  · have hb : (!a) = b := by cases a <;> cases b <;> simp_all
    subst b
    apply reach (a,i) (!a) (i + if a then 2 else 0) (Walk.along Walk.nil) j
    split <;> omega

theorem injective : ∀ a, Inj (π a) := by
  have h : ∀ (a : Bool) (u v : Phase), π a u = π a v → u = v := by decide
  exact fun a _ _ e => h a _ _ e

theorem need_windows :
    (∀ x y, pLine x = pLine y → Walk P x y) ∧
    (∀ x, qLine (Q x) = qLine x) ∧
    (∀ x, phase (Q x) = prev (phase x)) ∧
    (∀ x, qLine (P x) = T (qLine x)) ∧
    (∀ x, pLine (Q x) = U (pLine x)) ∧
    (∀ x, phase (P x) = π (qLine x) (phase x)) ∧
    (∀ l, T (T l) = l) ∧ (∀ l, T l ≠ l) ∧
    (∀ m, U (U m) = m) ∧ (∀ l, Inj (π l)) ∧
    (¬ ∀ l, Windows (π l) (π (T l))) := by
  refine ⟨complete, fun _ => rfl, ?_, fun _ => rfl, ?_, ?_, by decide, by decide,
      ?_, injective, ?_⟩
  · intro x
    apply Fin.ext
    change ((x.2-1)%3).toNat = ((((x.2%3).toNat : Int) - 1) % 3).toNat
    omega
  · intro x
    change (x.2 - 1) % 2 = 1 - x.2 % 2
    omega
  · rintro ⟨a,i⟩
    cases a
    · simp [phase, P, π, qLine]
    · apply Fin.ext
      change ((i+2)%3).toNat = ((((i%3).toNat : Int) - 1) % 3).toNat
      omega
  · intro m
    unfold U
    omega
  · intro win
    have eq := inverse_maps _ _ (injective (T false)) (win false) 0
    exact (by decide : π (T false) (π false 0) ≠ 0) eq

#print axioms need_notFull
#print axioms need_windows
end PancakeAudit.InterfaceModels
