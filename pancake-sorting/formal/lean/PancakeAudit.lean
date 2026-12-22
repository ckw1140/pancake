/-
Conditional lemmas for the phase and incidence arguments of §§7–8.
Run with Lean 4.19.0, Std only. No repository SMT result is imported.
This file makes inputs from geometry and probability explicit.
It does NOT formalize QSW, the stationary limit, or a full sorting theorem.
-/
import Std

set_option autoImplicit false
set_option maxHeartbeats 2000000
namespace PancakeAudit

abbrev Phase := Fin 3
def res (x : Int) : Phase := ⟨(x % 3).toNat, by omega⟩
def next (p : Phase) : Phase := res (p.val + (1 : Int))
def prev (p : Phase) : Phase := res (p.val - (1 : Int))
def Inj {A B : Type} (f : A → B) := ∀ ⦃u v : A⦄, f u = f v → u = v

theorem next_ne (p : Phase) : next p ≠ p := by
  revert p
  decide

theorem prev_prev_ne (p : Phase) : prev (prev p) ≠ p := by
  revert p
  decide

/- §7.2. The last disjunction is the remaining geometric input:
   the companion source must be marked or inside the central triple. -/
def marked (v b : Int) := (v - b).natAbs % 3 = 2

theorem companion_arithmetic (b v : Int)
    (hb : 0 < b) (hb2 : b % 3 = 2)
    (hv : marked v 1) (remain : marked v b ∨ (v-b).natAbs ≤ 1) :
    1 < v ∧ v % 3 = 0 ∧ v - 1 ≤ b ∧ (v - 1 = b ↔ v = b+1) := by
  unfold marked at *
  omega

/- Propagation needs no distinction between odd and even lengths.
   edge x y means the directed edge x → y. -/
def Segment (edge : Int → Int → Prop) (i : Int) (d : Nat) :=
  edge i (i+d) ∨ edge (i+d) i

def Occupied (edge : Int → Int → Prop) (d : Nat) :=
  0 < d ∧ ∃ i, Segment edge i d

def Forced (edge : Int → Int → Prop) :=
  ∀ (i : Int) (d : Nat), 0 < d → Segment edge i d →
    (∃ e : Nat, 0 < e ∧ e ≤ d ∧ Segment edge (i+1) e) ∧
    (∃ e : Nat, 0 < e ∧ e ≤ d ∧ Segment edge (i+d-1-e) e)

private theorem least_witness (p : Nat → Prop) (n : Nat) (hp : p n) :
    ∃ d, p d ∧ ∀ e, p e → d ≤ e := by
  classical
  induction n using Nat.strongRecOn with
  | ind n ih =>
    by_cases h : ∃ m, m < n ∧ p m
    · obtain ⟨m, hmn, hm⟩ := h
      exact ih m hmn hm
    · refine ⟨n, hp, ?_⟩
      intro e he
      have : ¬ e < n := fun lt => h ⟨e, lt, he⟩
      omega

private theorem all_translates (p : Int → Prop) (i : Int) (hi : p i)
    (step : ∀ a, p a → p (a+1) ∧ p (a-1)) : ∀ x, p x := by
  have right : ∀ n : Nat, p (i+n) := by
    intro n
    induction n with
    | zero => simpa using hi
    | succ n ih =>
      rw [show i + (↑(n+1) : Int) = (i+n)+1 by omega]
      exact (step _ ih).1
  have left : ∀ n : Nat, p (i-n) := by
    intro n
    induction n with
    | zero => simpa using hi
    | succ n ih =>
      rw [show i - (↑(n+1) : Int) = (i-n)-1 by omega]
      exact (step _ ih).2
  intro x
  by_cases h : i ≤ x
  · obtain ⟨m, hm⟩ := Int.le.dest h
    rw [← hm]
    exact right m
  · obtain ⟨m, hm⟩ := Int.le.dest (show x ≤ i by omega)
    rw [show x = i - m by omega]
    exact left m

theorem shortest_propagates (edge : Int → Int → Prop)
    (forced : Forced edge) (exists_edge : ∃ d, Occupied edge d) :
    ∃ d, 0 < d ∧ ∀ i, Segment edge i d := by
  obtain ⟨n, hn⟩ := exists_edge
  obtain ⟨d, ⟨hd, i, hi⟩, minimal⟩ := least_witness (Occupied edge) n hn
  refine ⟨d, hd, all_translates (fun x => Segment edge x d) i hi ?_⟩
  intro x hx
  obtain ⟨⟨e, he, he', hr⟩, ⟨f, hf, hf', hl⟩⟩ := forced x d hd hx
  have er := minimal e ⟨he, x+1, hr⟩
  have fl := minimal f ⟨hf, x+d-1-f, hl⟩
  have ed : e = d := by omega
  have fd : f = d := by omega
  rw [show x + d - 1 - f = x - 1 by omega, fd] at hl
  rw [ed] at hr
  exact ⟨hr,hl⟩

theorem full_line (edge : Int → Int → Prop)
    (forced : Forced edge) (exists_edge : ∃ d, Occupied edge d)
    (out1 : ∀ x a b, edge x a → edge x b → a = b)
    (in1 : ∀ x a b, edge a x → edge b x → a = b) :
    ∀ x, (∃ y, edge y x) ∧ (∃ z, edge x z) := by
  obtain ⟨d, hd, all⟩ := shortest_propagates edge forced exists_edge
  intro x
  have l := all (x-d)
  unfold Segment at l
  rw [show x - (d : Int) + d = x by omega] at l
  rcases l with l | l <;> rcases all x with r | r
  · exact ⟨⟨_, l⟩, ⟨_, r⟩⟩
  · have := in1 x _ _ l r
    omega
  · have := out1 x _ _ l r
    omega
  · exact ⟨⟨_, r⟩, ⟨_, l⟩⟩

theorem no_internal_edge (edge : Int → Int → Prop)
    (forced : Forced edge)
    (out1 : ∀ x a b, edge x a → edge x b → a = b)
    (in1 : ∀ x a b, edge a x → edge b x → a = b)
    (notFull : ¬ ∀ x, (∃ y, edge y x) ∧ (∃ z, edge x z)) :
    ¬ ∃ d, Occupied edge d :=
  fun h => notFull (full_line edge forced h out1 in1)

/- §8.2. No relative-order enumeration, no assumption about actual
   distances. The two common coordinates have extrema lo and hi.
   The two new minima must differ, and so must the two maxima. -/
def Blocked (β : Phase → Phase) (p : Phase) (x y z : Int) : Prop :=
  β (res (min x (min y z) - 1)) = p ∧
  β (res (max x (max y z) + 1)) = p

private theorem extrema_change (a b c d : Int)
    (low : min a (min b c) ≠ min d (min b c))
    (high : max a (max b c) ≠ max d (max b c)) :
    (min a (min b c) = a ∧ max d (max b c) = d) ∨
    (max a (max b c) = a ∧ min d (min b c) = d) := by
  omega

private theorem missing_color (x y z p : Phase)
    (x_ne_y : x ≠ y) (x_ne_z : x ≠ z)
    (ends : (y = p ∧ z = next p) ∨ (z = p ∧ y = next p)) :
    x = prev p := by
  revert x y z p
  decide

private theorem side_residues (v : Int) :
    res (v-1) = prev (res v) ∧ res (v+1) = next (res v) := by
  apply And.intro <;> apply Fin.ext
  · change ((v-1)%3).toNat = ((((v%3).toNat : Int) - 1) % 3).toNat
    omega
  · change ((v+1)%3).toNat = ((((v%3).toNat : Int) + 1) % 3).toNat
    omega

theorem inverse_at (β : Phase → Phase) (inj : Inj β)
    (p : Phase) (a b c d : Int)
    (same : res a = res d)
    (first : Blocked β p a b c) (second : Blocked β (next p) d b c) :
    β (res a) = prev p := by
  obtain ⟨al, ah⟩ := first
  obtain ⟨dl, dh⟩ := second
  have low : min a (min b c) ≠ min d (min b c) := by
    intro h
    rw [h, dl] at al
    exact next_ne p al
  have high : max a (max b c) ≠ max d (max b c) := by
    intro h
    rw [h, dh] at ah
    exact next_ne p ah
  apply missing_color (β (res a)) (β (prev (res a))) (β (next (res a))) p
  · intro e
    have neq : ∀ t : Phase, t ≠ prev t := by decide
    exact neq _ (inj e)
  · intro e
    exact next_ne _ (inj e).symm
  · rcases extrema_change a b c d low high with ⟨ha, hd⟩ | ⟨ha, hd⟩
    · rw [ha, (side_residues a).1] at al
      rw [hd, (side_residues d).2, ← same] at dh
      exact Or.inl ⟨al, dh⟩
    · rw [ha, (side_residues a).2] at ah
      rw [hd, (side_residues d).1, ← same] at dl
      exact Or.inr ⟨ah, dl⟩

def Windows (α β : Phase → Phase) : Prop :=
  ∀ p, ∃ a b c d : Int, res a = α (prev p) ∧ res d = res a ∧
    Blocked β p a b c ∧ Blocked β (next p) d b c

theorem inverse_maps (α β : Phase → Phase) (inj : Inj β)
    (win : Windows α β) (r : Phase) : β (α r) = r := by
  obtain ⟨a,b,c,d, ha,hd,h1,h2⟩ := win (next r)
  have h := inverse_at β inj _ a b c d hd.symm h1 h2
  have cancel : ∀ u : Phase, prev (next u) = u := by decide
  rw [ha,cancel] at h
  exact h

/- A walk can use either direction of P. No equivariant choice of a
   preferred origin of a line is needed for the implication. -/
inductive Walk {V : Type} (P : V → V) (x : V) : V → Prop
  | nil : Walk P x x
  | along {y : V} : Walk P x y → Walk P x (P y)
  | back {y : V} : Walk P x (P y) → Walk P x y

theorem walk_orbit {V S : Type} (P : V → V) (tag : V → S) (f : S → S)
    (involution : ∀ s, f (f s) = s) (step : ∀ x, tag (P x) = f (tag x))
    (x y : V) (w : Walk P x y) :
    tag y = tag x ∨ tag y = f (tag x) := by
  induction w with
  | nil => exact Or.inl rfl
  | @along y _ ih =>
    rw [step]
    rcases ih with h | h
    · exact Or.inr (congrArg f h)
    · rw [h, involution]
      exact Or.inl rfl
  | @back y _ ih =>
    have rev : tag y = f (tag (P y)) := by rw [step, involution]
    rw [rev]
    rcases ih with h | h
    · exact Or.inr (congrArg f h)
    · rw [h, involution]
      exact Or.inl rfl

/- P,Q denote predecessor maps. The color-swapped hypothesis says
   that two Q steps stay within one P orbit. We deduce it from the
   line involution rather than assuming a cardinal bound. -/
theorem two_orders_contradiction {V L M : Type}
    (P Q : V → V) (qLine : V → L) (pLine : V → M)
    (r : V → Phase) (T : L → L) (U : M → M) (π : L → Phase → Phase)
    (Pline_complete : ∀ x y, pLine x = pLine y → Walk P x y)
    (q_same : ∀ x, qLine (Q x) = qLine x)
    (q_prev : ∀ x, r (Q x) = prev (r x))
    (P_cross : ∀ x, qLine (P x) = T (qLine x))
    (Q_cross : ∀ x, pLine (Q x) = U (pLine x))
    (P_residue : ∀ x, r (P x) = π (qLine x) (r x))
    (T_invol : ∀ l, T (T l) = l) (T_moves : ∀ l, T l ≠ l)
    (U_invol : ∀ m, U (U m) = m)
    (inj : ∀ l, Inj (π l))
    (win : ∀ l, Windows (π l) (π (T l))) (x : V) : False := by
  let tag : V → L × Phase := fun y => (qLine y, r y)
  let f : L × Phase → L × Phase := fun a => (T a.1, π a.1 a.2)
  have inv : ∀ a, f (f a) = a := by
    rintro ⟨l,i⟩
    exact Prod.ext (T_invol l) (inverse_maps _ _ (inj (T l)) (win l) i)
  have step : ∀ y, tag (P y) = f (tag y) := fun y => Prod.ext (P_cross y) (P_residue y)
  have w : Walk P x (Q (Q x)) := by
    apply Pline_complete
    rw [Q_cross, Q_cross, U_invol]
  rcases walk_orbit P tag f inv step x _ w with h | h
  · have eq : r (Q (Q x)) = r x := congrArg Prod.snd h
    rw [q_prev, q_prev] at eq
    exact prev_prev_ne _ eq
  · have eq : qLine (Q (Q x)) = T (qLine x) := congrArg Prod.fst h
    rw [q_same, q_same] at eq
    exact T_moves _ eq.symm

/- §7.1. Each of three independently chosen options either makes no
   demand, or prohibits exactly one phase on one line. Lines need not
   be finite. The assumption that every triple is blocked is external. -/
abbrev Req (L : Type) := Option (L × Phase)
def Hit {L : Type} (a : Req L) (f : L → Phase) : Prop :=
  ∃ l, a = some (l,f l)

def Clash {L : Type} (a b c : Req L) : Prop :=
  ∀ f : L → Phase, Hit a f ∨ Hit b f ∨ Hit c f

theorem exhausted {L : Type} {a b c : Req L} (h : Clash a b c) :
    ∃ l, ∀ p : Phase, a = some (l,p) ∨ b = some (l,p) ∨ c = some (l,p) := by
  classical
  apply Classical.byContradiction
  intro neg
  have can : ∀ l : L, ∃ p : Phase,
      ¬ (a = some (l,p) ∨ b = some (l,p) ∨ c = some (l,p)) := by
    intro l
    apply Classical.byContradiction
    intro none
    apply neg
    refine ⟨l, fun p => ?_⟩
    exact Classical.byContradiction (fun hn => none ⟨p,hn⟩)
  let f := fun l => Classical.choose (can l)
  rcases h f with ⟨l,eq⟩ | ⟨l,eq⟩ | ⟨l,eq⟩
  · exact Classical.choose_spec (can l) (Or.inl eq)
  · exact Classical.choose_spec (can l) (Or.inr (Or.inl eq))
  · exact Classical.choose_spec (can l) (Or.inr (Or.inr eq))

theorem common_line {L : Type} {a b c : Req L} (h : Clash a b c) :
    ∃ l, ∃ i j k : Phase, a = some (l,i) ∧ b = some (l,j) ∧
      c = some (l,k) ∧ i ≠ j ∧ j ≠ k ∧ k ≠ i := by
  obtain ⟨l,E⟩ := exhausted h
  refine ⟨l, ?_⟩
  have h0 := E 0
  have h1 := E 1
  have h2 := E 2
  clear h E
  rcases h0 with h0|h0|h0 <;> rcases h1 with h1|h1|h1 <;>
    rcases h2 with h2|h2|h2 <;> simp_all

theorem single_replacement {L : Type} {a b c d : Req L}
    (h : Clash a b c) (h' : Clash d b c) : d = a := by
  obtain ⟨l,i,j,k,rfl,rfl,rfl,ij,_,ki⟩ := common_line h
  obtain ⟨m,all⟩ := exhausted h'
  have lm : l = m := by
    by_cases e : l = m
    · exact e
    have e0 := all 0
    have e1 := all 1
    simp [e] at e0 e1
    rw [e0] at e1
    simp at e1
  subst m
  rcases all i with e|e|e
  · exact e
  · exact False.elim (ij (Prod.mk.inj (Option.some.inj e)).2.symm)
  · exact False.elim (ki (Prod.mk.inj (Option.some.inj e)).2)

private theorem rotate {L : Type} {a b c : Req L} (h : Clash a b c) : Clash b c a := by
  intro f
  rcases h f with h'|h'|h'
  · exact Or.inr (Or.inr h')
  · exact Or.inl h'
  · exact Or.inr (Or.inl h')

theorem fixed_exclusions {L : Type} (allowed : Phase → Req L → Prop)
    (nonempty : ∀ i, ∃ a, allowed i a)
    (blocked : ∀ a b c, allowed 0 a → allowed 1 b → allowed 2 c → Clash a b c) :
    ∃ l : L, ∃ π : Phase → Phase, Inj π ∧
      ∀ i a, allowed i a → a = some (l,π i) := by
  obtain ⟨a,ha⟩ := nonempty 0
  obtain ⟨b,hb⟩ := nonempty 1
  obtain ⟨c,hc⟩ := nonempty 2
  have h := blocked a b c ha hb hc
  obtain ⟨l,i,j,k,ea,eb,ec,ij,jk,ki⟩ := common_line h
  let π : Phase → Phase := fun r => if r = 0 then i else if r = 1 then j else k
  have all : ∀ x : Phase, x = 0 ∨ x = 1 ∨ x = 2 := by decide
  refine ⟨l,π,?_,?_⟩
  · intro u v eq
    rcases all u with rfl|rfl|rfl <;> rcases all v with rfl|rfl|rfl <;>
      simp [π,ij,jk,ki,Ne.symm ij,Ne.symm jk,Ne.symm ki] at *
  · intro r d hd
    rcases all r with rfl|rfl|rfl
    · exact (single_replacement h (blocked d b c hd hb hc)).trans ea
    · exact (single_replacement (rotate h) (rotate (blocked a d c ha hd hc))).trans eb
    · exact (single_replacement (rotate (rotate h))
        (rotate (rotate (blocked a b d ha hb hd)))).trans ec

#print axioms companion_arithmetic
#print axioms no_internal_edge
#print axioms inverse_maps
#print axioms two_orders_contradiction
#print axioms fixed_exclusions
end PancakeAudit
