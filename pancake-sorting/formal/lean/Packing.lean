/-
§4. A deterministic finite version of phase averaging and packing.
A candidate root specifies ONE acceptable phase at each of at most m
intervals. The sets of specified intervals may overlap arbitrarily.
The relation "close" is intended to mean distance at most twice the
protected radius. There is no dependence on the detection radius K.
-/
import PancakeAudit
set_option autoImplicit false
set_option maxHeartbeats 3000000
namespace PancakeAudit.Packing
variable {X I : Type}
abbrev Request (X I : Type) := X → I → Option Phase

def accepts (r : Request X I) (k : I) (p : Phase) (x : X) : Bool :=
  match r x k with
  | none => true
  | some t => decide (p=t)

def load (r : Request X I) (x : X) : List I → Nat
  | [] => 0
  | k::ks => (if (r x k).isSome then 1 else 0) + load r x ks

def mass (r : Request X I) (m : Nat) (keys : List I) : List X → Nat
  | [] => 0
  | x::xs => 3^(m - load r x keys) + mass r m keys xs

theorem base (r : Request X I) (m : Nat) (xs : List X) :
    mass r m [] xs = 3^m * xs.length := by
  induction xs with
  | nil => simp [mass]
  | cons x xs ih =>
    simp only [mass,load,Nat.sub_zero,ih,List.length_cons,Nat.mul_succ]
    omega

theorem start (r : Request X I) (m : Nat) (ks : List I) (xs : List X) :
    xs.length ≤ mass r m ks xs := by
  induction xs with
  | nil => simp
  | cons x xs ih =>
    have pos : 0 < 3^(m - load r x ks) := Nat.pow_pos (by decide)
    rw [mass,List.length_cons]
    omega

theorem balance (r : Request X I) (m : Nat) (k : I) (ks : List I) (xs : List X)
    (cap : ∀ x ∈ xs, load r x (k::ks) ≤ m) :
    mass r m ks (xs.filter (accepts r k 0)) +
      mass r m ks (xs.filter (accepts r k 1)) +
      mass r m ks (xs.filter (accepts r k 2)) =
      3 * mass r m (k::ks) xs := by
  induction xs with
  | nil => simp [mass]
  | cons x xs ih =>
    obtain ⟨hx,ht⟩ := List.forall_mem_cons.mp cap
    specialize ih ht
    simp only [List.filter_cons]
    cases e : r x k with
    | none =>
      simp only [accepts,e,↓reduceIte,mass,load,Option.isSome_none,Bool.false_eq_true,Nat.zero_add] at *
      omega
    | some t =>
      simp only [load,e,Option.isSome_some,↓reduceIte] at hx
      have exp : 3^(m - load r x ks) = 3^(m - (1+load r x ks)) * 3 := by
        calc
          _ = 3^((m - (1+load r x ks))+1) := congrArg (fun z : Nat => (3:Nat)^z) (by omega)
          _ = _ := Nat.pow_succ _ _
      have tri : t = 0 ∨ t = 1 ∨ t = 2 := (by decide : ∀ z : Phase, z = 0 ∨ z = 1 ∨ z = 2) t
      rcases tri with h|h|h <;> subst t <;>
        simp [accepts,e,mass,load] <;> omega

/-- Pick one of the three possible phases without decreasing total mass. -/
theorem choose_phase (r : Request X I) (m : Nat) (ks : List I) (xs : List X)
    (uniq : ks.Nodup) (cap : ∀ x ∈ xs, load r x ks ≤ m) :
    ∃ (f : I → Phase) (ys : List X), ys.Sublist xs ∧
      (∀ x ∈ ys, ∀ k ∈ ks, accepts r k (f k) x = true) ∧
      mass r m ks xs ≤ 3^m * ys.length := by
  classical
  induction ks generalizing xs with
  | nil => exact ⟨fun _ => 0, xs, List.Sublist.refl _, by simp, by simp [base]⟩
  | cons k ks ih =>
    obtain ⟨fresh,rest⟩ := List.nodup_cons.mp uniq
    have step : ∃ p, mass r m (k::ks) xs ≤ mass r m ks (xs.filter (accepts r k p)) := by
      have h := balance r m k ks xs cap
      by_cases h0 : mass r m (k::ks) xs ≤ mass r m ks (xs.filter (accepts r k 0))
      · exact ⟨0,h0⟩
      by_cases h1 : mass r m (k::ks) xs ≤ mass r m ks (xs.filter (accepts r k 1))
      · exact ⟨1,h1⟩
      exact ⟨2,by omega⟩
    obtain ⟨p,hp⟩ := step
    have cap' : ∀ x ∈ xs.filter (accepts r k p), load r x ks ≤ m := by
      intro x hx
      have h := cap x (List.mem_filter.mp hx).1
      rw [load] at h
      omega
    obtain ⟨f,ys,sub,ok,bnd⟩ := ih _ rest cap'
    refine ⟨fun i => if i=k then p else f i,ys,sub.trans List.filter_sublist,?_,Nat.le_trans hp bnd⟩
    intro x hx i hi
    rcases List.mem_cons.mp hi with eq|mem
    · subst i
      simpa only [if_pos rfl] using (List.mem_filter.mp (sub.subset hx)).2
    · have ne : i ≠ k := by intro h; rw [h] at mem; exact fresh mem
      simp only [if_neg ne]
      exact ok x hx i mem

theorem partition (p : X → Bool) (xs : List X) :
    (xs.filter p).length + (xs.filter (fun x => !(p x))).length = xs.length := by
  induction xs with
  | nil => simp
  | cons x xs ih =>
    cases h : p x <;> simp [List.filter_cons,h] <;> omega

theorem pack (close : X → X → Bool) (D : Nat) (xs : List X)
    (self : ∀ x, close x x = true)
    (deg : ∀ x, (xs.filter (close x)).length ≤ D) :
    ∃ ys : List X, ys.Sublist xs ∧
      ys.Pairwise (fun a b => close a b = false) ∧ xs.length ≤ D * ys.length := by
  cases xs with
  | nil => exact ⟨[],List.Sublist.refl _,by simp,by simp⟩
  | cons x xs =>
    let zs := xs.filter (fun y => !(close x y))
    have s : zs.Sublist xs := List.filter_sublist
    have cap : ∀ a, (zs.filter (close a)).length ≤ D :=
      fun a => Nat.le_trans (List.Sublist.filter _ (s.trans (List.sublist_cons_self _ _))).length_le (deg a)
    have len : zs.length < (x::xs).length := by have := s.length_le; simp; omega
    obtain ⟨ys,sub,ok,bnd⟩ := pack close D zs self cap
    refine ⟨x::ys,List.Sublist.cons₂ _ (sub.trans s),List.pairwise_cons.mpr ⟨?_,ok⟩,?_⟩
    · intro y hy
      simpa using (List.mem_filter.mp (sub.subset hy)).2
    · have card := partition (close x) xs
      have near := deg x
      simp only [List.filter_cons,self,↓reduceIte,List.length_cons] at near
      rw [List.length_cons,List.length_cons,Nat.mul_succ]
      unfold zs at bnd
      omega
termination_by xs.length

def feasible (r : Request X I) (close : X → X → Bool) (ks : List I)
    (xs : List X) (f : I → Phase) (zs : List X) : Prop :=
  zs.Sublist xs ∧ zs.Pairwise (fun a b => close a b = false) ∧
    ∀ x ∈ zs, ∀ k ∈ ks, accepts r k (f k) x = true

theorem selection (r : Request X I) (close : X → X → Bool) (m D : Nat)
    (ks : List I) (xs : List X) (uniq : ks.Nodup)
    (cap : ∀ x ∈ xs, load r x ks ≤ m) (self : ∀ x, close x x = true)
    (deg : ∀ x, (xs.filter (close x)).length ≤ D) :
    ∃ (f : I → Phase) (zs : List X), feasible r close ks xs f zs ∧
      xs.length ≤ (3^m * D) * zs.length := by
  obtain ⟨f,ys,s,ok,cm⟩ := choose_phase r m ks xs uniq cap
  obtain ⟨zs,t,p,bnd⟩ := pack close D ys self (fun x =>
    Nat.le_trans (List.Sublist.filter _ s).length_le (deg x))
  refine ⟨f,zs,⟨t.trans s,p,fun x hx => ok x (t.subset hx)⟩,?_⟩
  rw [Nat.mul_assoc]
  exact Nat.le_trans (start _ _ _ _) (Nat.le_trans cm (Nat.mul_le_mul_left _ bnd))

#print axioms choose_phase
#print axioms pack
#print axioms selection
end PancakeAudit.Packing
