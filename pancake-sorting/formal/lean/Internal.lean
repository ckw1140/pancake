/-
§7.2, including the derivation of companion edges in both directions.
The only phase inputs here are nonempty successful options, incompatibility
of triples, and availability of the basic 0/1a/1d tests. This does not
identify a stationary limit with the finite plans.
-/
import PancakeAudit
set_option autoImplicit false
set_option maxHeartbeats 3000000
namespace PancakeAudit.Internal
abbrev Edges := Int → Int → Prop

def face (E : Edges) (b : Int) :=
  E (b-2) (b+1) ∧ E (b+2) (b-1)
def full (E : Edges) := ∀ x, (∃ y, E y x) ∧ (∃ z, E x z)

/- Lines can be indexed by e.g. the length-lexicographic word number
   of their first vertex. "none" means an unrestricted success. -/
abbrev Options := Phase → Req Nat → Prop
structure Tests (E : Edges) (ok : Options) : Prop where
  nonempty : ∀ i, ∃ r, ok i r
  clash : ∀ a b c, ok 0 a → ok 1 b → ok 2 c → Clash a b c
  noPair : ∀ {x y}, E x y → ¬ E y x
  noNeighbor : ∀ {x y}, E x y → (x-y).natAbs ≠ 1
  unique : ∀ {x y z}, E x y → E x z → y = z
  zero : ∀ {x y}, E x y → ¬ face E y → ¬ marked x y →
    1 < (x-y).natAbs → ok (res y) none
  internal : ∀ {b v}, 0 < b → b % 3 = 2 → E 0 b → E v 1 →
    ¬ face E b → v ≠ 0 → v ≠ 1 → v ≠ 2 →
    ¬ marked v b → 1 < (v-b).natAbs → ok (res b) none
  external : ∀ {b}, 0 < b → b % 3 = 2 → E 0 b → ¬ face E 1 → ¬ face E b →
    (¬ ∃ v, E v 1) → ∃ r, ok (res 1) r ∧ ok (res b) r
  closed : full E → ∃ i, ok i none

variable {E : Edges} {ok : Options} (t : Tests E ok)
include t
theorem unrestricted {i} (r : ok i none) : False := by
  obtain ⟨_,_,_,h⟩ := fixed_exclusions ok t.nonempty t.clash
  cases h i none r

theorem no_face (b : Int) : ¬ face E b := by
  rintro ⟨left,right⟩
  have non : ¬ face E (b+1) := by
    intro f
    have e := f.1
    rw [show b+1-2 = b-1 by omega,show b+1+1 = b+2 by omega] at e
    exact t.noPair right e
  exact unrestricted t (t.zero left non (by unfold marked; omega) (by omega))

theorem length {x y : Int} (e : E x y) : marked x y := by
  have ne : x ≠ y := by intro h; subst y; exact t.noPair e e
  have no := t.noNeighbor e
  exact Classical.byContradiction fun h =>
    unrestricted t (t.zero e (no_face t y) h (by omega))

theorem companion {b : Int} (h : 0 < b) (e : E 0 b) :
    ∃ v, E v 1 ∧ 1 < v ∧ v - 1 ≤ b := by
  have m := length t e
  have rem : b%3 = 2 := by unfold marked at m; omega
  by_cases ex : ∃ v, E v 1
  · obtain ⟨v,ev⟩ := ex
    have mv := length t ev
    have v0 : v ≠ 0 := by intro eq; subst v; have := t.unique e ev; omega
    have v1 : v ≠ 1 := by intro eq; subst v; exact t.noPair ev ev
    have v2 : v ≠ 2 := by intro eq; subst v; exact t.noNeighbor ev rfl
    have a : marked v b ∨ (v-b).natAbs ≤ 1 := by
      by_cases mb : marked v b
      · exact Or.inl mb
      · apply Or.inr
        exact Classical.byContradiction fun gt =>
          unrestricted t (t.internal h rem e ev (no_face t b) v0 v1 v2 mb (by omega))
    obtain ⟨pos,_,le,_⟩ := companion_arithmetic b v h rem mv a
    exact ⟨v,ev,pos,le⟩
  · obtain ⟨r,o1,ob⟩ := t.external h rem e (no_face t 1) (no_face t b) ex
    obtain ⟨_,_,inj,only⟩ := fixed_exclusions ok t.nonempty t.clash
    have eq := (only _ r o1).symm.trans (only _ r ob)
    have bad := inj (congrArg Prod.snd (Option.some.inj eq))
    have br : res b = 2 := by apply Fin.ext; simp [res,rem]
    rw [br] at bad
    exact False.elim ((by decide : res 1 ≠ 2) bad)

omit t

def view (E : Edges) (k : Int) (revQ revP : Bool) : Edges :=
  let f := fun i => if revQ then k-i else k+i
  fun i j => if revP then E (f j) (f i) else E (f i) (f j)

def Every (E : Edges) :=
  ∀ (k : Int) (a b : Bool), ∃ ok, Tests (view E k a b) ok

theorem undirected (all : Every E) (k : Int) (a : Bool) (b : Int) (pos : 0 < b)
    (seg : view E k a false 0 b ∨ view E k a false b 0) :
    ∃ v, (view E k a false v 1 ∨ view E k a false 1 v) ∧ 1 < v ∧ v-1 ≤ b := by
  rcases seg with e|e
  · obtain ⟨_,t⟩ := all k a false
    obtain ⟨v,ev,h,d⟩ := companion t pos e
    exact ⟨v,Or.inl ev,h,d⟩
  · obtain ⟨_,t⟩ := all k a true
    obtain ⟨v,ev,h,d⟩ := companion t pos e
    exact ⟨v,Or.inr ev,h,d⟩

theorem steps (all : Every E) : Forced E := by
  intro i d pos seg
  constructor
  · have h : view E i false false 0 d ∨ view E i false false d 0 := by
      simpa [view,Segment] using seg
    obtain ⟨v,e,v1,v2⟩ := undirected all i false d (by omega) h
    refine ⟨(v-1).toNat,by omega,by omega,?_⟩
    unfold Segment
    rw [show i+1+↑(v-1).toNat = i+v by omega]
    simpa [view] using e.symm
  · have h : view E (i+d) true false 0 d ∨ view E (i+d) true false d 0 := by
      simpa [view,Segment] using seg.symm
    obtain ⟨v,e,v1,v2⟩ := undirected all (i+d) true d (by omega) h
    refine ⟨(v-1).toNat,by omega,by omega,?_⟩
    unfold Segment
    rw [show i+d-1-↑(v-1).toNat = i+d-v by omega,
        show i+d-v+↑(v-1).toNat = i+d-1 by omega]
    simpa [view] using e

theorem no_internal (all : Every E) {x y : Int} (edge : E x y) : False := by
  obtain ⟨o,to⟩ := all 0 false false
  obtain ⟨r,tr⟩ := all 0 false true
  have a : Tests E o := by simpa [view] using to
  have b : Tests (fun i j => E j i) r := by simpa [view] using tr
  have out : ∀ z u v, E z u → E z v → u = v := fun _ _ _ p q => a.unique p q
  have inn : ∀ z u v, E u z → E v z → u = v := fun _ _ _ p q => b.unique p q
  have nf : ¬ full E := by
    intro whole
    obtain ⟨_,ok'⟩ := a.closed whole
    exact unrestricted a ok'
  apply no_internal_edge E (steps all) out inn nf
  have ne : x ≠ y := by intro h; subst x; exact a.noPair edge edge
  by_cases lt : x < y
  · refine ⟨(y-x).toNat,by omega,x,Or.inl ?_⟩
    rwa [show x+↑(y-x).toNat = y by omega]
  · refine ⟨(x-y).toNat,by omega,y,Or.inr ?_⟩
    rwa [show y+↑(x-y).toNat = x by omega]

#print axioms no_face
#print axioms companion
#print axioms steps
#print axioms no_internal
end PancakeAudit.Internal
