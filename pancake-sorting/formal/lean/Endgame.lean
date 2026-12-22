/-
Derive both line involutions and the overlapping-window hypotheses from
the pointwise 0 tests and failure to realize either of the two detours.
The interface keeps the geometric existence of four separated centers
and of their extra centers explicit. P and Q here move BACKWARDS.
-/
import Internal
set_option autoImplicit false
set_option maxHeartbeats 3000000
namespace PancakeAudit.Final
open PancakeAudit.Internal
variable {V L M : Type}

structure Axis (V L : Type) where
  tag : V → L
  coord : V → Int
  move : V → V
  same : ∀ x, tag (move x) = tag x
  dec : ∀ x, coord (move x) = coord x - 1
  connected : ∀ x y, tag x = tag y → Walk move x y

abbrev residue (q : Axis V L) (x : V) := res (q.coord x)
def onLine (P : V → V) (q : Axis V L) (l : L) : Edges :=
  fun i j => ∃ x, q.tag x = l ∧ q.tag (P x) = l ∧
    i = q.coord (P x) ∧ j = q.coord x

def ends (side : Bool) (a b c : Int) :=
  if side then min a (min b c) else max a (max b c)
def extra (side : Bool) (z : Int) := if side then res (z-1) else res (z+1)
def localPhase (side : Bool) (z k : Int) :=
  if k = z then (if side then next (res z) else prev (res z)) else res z

def free (side : Bool) (a b c : Int) :=
  let z := ends side a b c
  ∀ k, (k = a ∨ k = b ∨ k = c) → res k ≠ localPhase side z k

theorem all_free {a b c : Int} (ab : res a ≠ res b)
    (bc : res b ≠ res c) (ac : res a ≠ res c) (side : Bool) : free side a b c := by
  let z := ends side a b c
  have ze : z = a ∨ z = b ∨ z = c := by
    unfold z ends
    split <;> omega
  intro k hk
  by_cases h : k = z
  · change res k ≠ localPhase side z k
    rw [h]
    unfold localPhase
    rw [if_pos rfl]
    split
    · exact (next_ne _).symm
    · exact (show ∀ u : Phase, u ≠ prev u by decide) _
  · change res k ≠ localPhase side z k
    unfold localPhase
    rw [if_neg h]
    rcases hk with hk|hk|hk <;> rcases ze with he|he|he <;>
      simp_all [Ne.symm ab,Ne.symm bc,Ne.symm ac]

def stopped (P : V → V) (q : Axis V L) (l : L) (p : Phase) (x y z : V) : Prop :=
  let a := q.coord (P x)
  let b := q.coord (P y)
  let c := q.coord (P z)
  ∀ side, ∃ h : V, q.tag h = q.tag (P x) ∧
    residue q h = extra side (ends side a b c) ∧
    ∀ f : L → Phase, f l = p → free side a b c →
      f (q.tag (P h)) = residue q (P h)

abbrev Choices (L : Type) := L → Phase → Req L → Prop

structure Inputs (P : V → V) (q : Axis V L) (ok : Choices L) : Prop where
  internal : ∀ l, Every (onLine P q l)
  success : ∀ l i, ∃ a, ok l i a
  clash : ∀ l a b c, ok l 0 a → ok l 1 b → ok l 2 c → Clash a b c
  zero : ∀ x, q.tag (P x) ≠ q.tag x →
    ok (q.tag x) (residue q x) (some (q.tag (P x),residue q (P x)))
  placed : ∀ l p, ∃ x y z w : V,
    q.tag x = l ∧ q.tag y = l ∧ q.tag z = l ∧ q.tag w = l ∧
    residue q x = prev p ∧ residue q y = p ∧ residue q z = next p ∧
    residue q w = prev p ∧ stopped P q l p x y z ∧ stopped P q l (next p) y z w

structure Rule (P : V → V) (q : Axis V L) where
  T : L → L
  π : L → Phase → Phase
  inj : ∀ l, Inj (π l)
  goes : ∀ x, q.tag (P x) = T (q.tag x)
  sends : ∀ x, residue q (P x) = π (q.tag x) (residue q x)
  moves : ∀ l, T l ≠ l

variable {P : V → V} {q : Axis V L} {ok : Choices L}

theorem getRule (hyp : Inputs P q ok) : Nonempty (Rule P q) := by
  classical
  have cross : ∀ x, q.tag (P x) ≠ q.tag x := by
    intro x eq
    exact no_internal (hyp.internal (q.tag x)) (x:=q.coord (P x)) (y:=q.coord x)
      ⟨x,rfl,eq,rfl,rfl⟩
  have ex := fun l => fixed_exclusions (ok l) (hyp.success l) (hyp.clash l)
  let T := fun l => Classical.choose (ex l)
  have ht := fun l => Classical.choose_spec (ex l)
  let π := fun l => Classical.choose (ht l)
  have hp := fun l => Classical.choose_spec (ht l)
  have act : ∀ x, (q.tag (P x),residue q (P x)) = (T (q.tag x),π (q.tag x) (residue q x)) :=
    fun x => Option.some.inj ((hp _).2 _ _ (hyp.zero x (cross x)))
  refine ⟨⟨T,π,fun l => (hp l).1,fun x => congrArg Prod.fst (act x),
    fun x => congrArg Prod.snd (act x),?_⟩⟩
  intro l same
  obtain ⟨x,_,_,_,hx,_⟩ := hyp.placed l 0
  apply cross x
  exact (congrArg Prod.fst (act x) : q.tag (P x) = T (q.tag x)).trans (by rw [hx,same])

theorem forced_location {l h : L} {p z : Phase}
    (stop : ∀ f : L → Phase, f l = p → f h = z) : h = l ∧ z = p := by
  classical
  have eq : p = z := stop (fun _ => p) rfl
  refine ⟨?_,eq.symm⟩
  apply Classical.byContradiction
  intro ne
  have bad := stop (fun x => if x=l then p else next z) (if_pos rfl)
  simp only [if_neg ne] at bad
  exact next_ne _ bad

theorem locked (rule : Rule P q)
    {l : L} {p : Phase} {x y z : V}
    (hx : q.tag x = l) (hy : q.tag y = l) (hz : q.tag z = l)
    (ab : residue q x ≠ residue q y) (bc : residue q y ≠ residue q z)
    (ac : residue q x ≠ residue q z) (st : stopped P q l p x y z) :
    rule.T (rule.T l) = l ∧
    Blocked (rule.π (rule.T l)) p (q.coord (P x)) (q.coord (P y)) (q.coord (P z)) := by
  have neq : ∀ {u v}, q.tag u = l → q.tag v = l → residue q u ≠ residue q v →
      residue q (P u) ≠ residue q (P v) := by
    intro u v a b d e
    rw [rule.sends,rule.sends,a,b] at e
    exact d (rule.inj l e)
  have good := all_free (neq hx hy ab) (neq hy hz bc) (neq hx hz ac)
  have each : ∀ s, rule.T (rule.T l) = l ∧
      rule.π (rule.T l) (extra s (ends s (q.coord (P x)) (q.coord (P y)) (q.coord (P z)))) = p := by
    intro s
    obtain ⟨h,bh,rh,stuck⟩ := st s
    have e := forced_location (fun f e => stuck f e (good s))
    rw [rule.goes,hx] at bh
    rw [rule.goes,rule.sends,bh,rh] at e
    exact e
  exact ⟨(each true).1,(each true).2,(each false).2⟩

theorem consequences (hyp : Inputs P q ok) (rule : Rule P q) :
    (∀ l, rule.T (rule.T l) = l) ∧ (∀ l, Windows (rule.π l) (rule.π (rule.T l))) := by
  have per : ∀ l p, rule.T (rule.T l) = l ∧
      ∃ a b c d : Int, res a = rule.π l (prev p) ∧ res d = res a ∧
        Blocked (rule.π (rule.T l)) p a b c ∧ Blocked (rule.π (rule.T l)) (next p) d b c := by
    intro l p
    obtain ⟨x,y,z,w,hx,hy,hz,hw,px,py,pz,pw,f,g⟩ := hyp.placed l p
    have dif : ∀ j : Phase, prev j ≠ j ∧ j ≠ next j ∧ prev j ≠ next j := by decide
    obtain ⟨pr,nx,pn⟩ := dif p
    obtain ⟨inv,h1⟩ := locked rule hx hy hz
      (by rwa [px,py]) (by rwa [py,pz]) (by rwa [px,pz]) f
    have h2 := (locked rule hy hz hw
      (by rwa [py,pz]) (by rw [pz,pw]; exact pn.symm) (by rw [py,pw]; exact pr.symm) g).2
    refine ⟨inv,q.coord (P x),q.coord (P y),q.coord (P z),q.coord (P w),?_,?_,h1,?_⟩
    · change residue q (P x) = _
      rw [rule.sends,hx,px]
    · change residue q (P w) = residue q (P x)
      rw [rule.sends,rule.sends,hx,hw,px,pw]
    · unfold Blocked at *
      rw [show min (q.coord (P w)) (min (q.coord (P y)) (q.coord (P z))) =
            min (q.coord (P y)) (min (q.coord (P z)) (q.coord (P w))) by omega,
          show max (q.coord (P w)) (max (q.coord (P y)) (q.coord (P z))) =
            max (q.coord (P y)) (max (q.coord (P z)) (q.coord (P w))) by omega]
      exact h2
  exact ⟨fun l => (per l 0).1,fun l p => (per l p).2⟩

/-- Conditional endgame. No partner permutations or line involutions
    are supplied here. Both are obtained from the stated test inputs. -/
theorem conclusion (A : Axis V L) (B : Axis V M)
    (oa : Choices L) (ob : Choices M)
    (ha : Inputs B.move A oa) (hb : Inputs A.move B ob) (x : V) : False := by
  obtain ⟨r⟩ := getRule ha
  obtain ⟨s⟩ := getRule hb
  obtain ⟨ia,wa⟩ := consequences ha r
  have ib := (consequences hb s).1
  have step : ∀ y, residue A (A.move y) = prev (residue A y) := by
    intro y
    apply Fin.ext
    simp only [residue,prev,res,A.dec]
    omega
  exact two_orders_contradiction B.move A.move A.tag B.tag (residue A)
    r.T s.T r.π B.connected A.same step r.goes s.goes r.sends
    ia r.moves ib r.inj wa x

#print axioms getRule
#print axioms locked
#print axioms consequences
#print axioms conclusion
end PancakeAudit.Final
