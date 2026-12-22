/-
§8. From recurrent bounded-radius tests to two overlapping windows.
P is predecessor in the opposite order. q.coord increases in Q.
Only local finiteness, finite balls of bounded size, unbounded
recurrence, and blocking of genuinely placed gains are used here.
This does not construct the stationary limit or its successful tests.
-/
import Endgame
set_option autoImplicit false
set_option maxHeartbeats 4000000
namespace PancakeAudit.Placement
open Final Internal
variable {V L M : Type} {P : V → V} {q : Axis V L} {A B : L}

structure Coordinates (P : V → V) (q : Axis V L) where
  point : L → Int → V
  line : ∀ l z, q.tag (point l z) = l
  pos : ∀ l z, q.coord (point l z) = z
  back : ∀ x, point (q.tag x) (q.coord x) = x
  succ : V → V
  undo : ∀ x, succ (P x) = x

/-- All points whose predecessors are in the bounded span of a line. -/
def covered (c : Coordinates P q) (l : L) (lo hi : Int) :=
  (List.range (hi-lo+1).toNat).map (fun k : Nat => c.succ (c.point l (lo + k)))

theorem inside (c : Coordinates P q) {l : L} {lo hi : Int} {x : V}
    (tag : q.tag (P x) = l) (le : lo ≤ q.coord (P x)) (ge : q.coord (P x) ≤ hi) :
    x ∈ covered c l lo hi := by
  refine List.mem_map.mpr ⟨(q.coord (P x) - lo).toNat,List.mem_range.mpr (by omega),?_⟩
  simp only [show lo + ((q.coord (P x) - lo).toNat : Int) = q.coord (P x) by omega,← tag,c.back,c.undo]

theorem span (q : Axis V L) (ban : List V) :
    ∃ b : Int, ∀ x ∈ ban, -b ≤ q.coord x ∧ q.coord x ≤ b := by
  induction ban with
  | nil => exact ⟨0,by simp⟩
  | cons h t ih =>
    obtain ⟨b,hb⟩ := ih
    refine ⟨b.natAbs + (q.coord h).natAbs,?_⟩
    intro x hx
    rcases List.mem_cons.mp hx with e|hx
    · subst x; omega
    · have := hb x hx; omega

/-- A short gap of the required residue avoiding a whole list of
forbidden vertices. No order is imposed on its predecessors. -/
theorem short (c : Coordinates P q) (l : L) (i : Phase)
    (ban : List V) (lo hi : Int)
    (wide : lo + 3*((ban.length : Int) + 1) < hi) :
    ∃ t : V, q.tag t = l ∧ residue q t = i ∧ t ∉ ban ∧
      lo < q.coord t ∧ q.coord t < hi := by
  classical
  let z := lo + 1 + ((i.val : Int) - lo - 1) % 3
  let t := c.point l z
  have pos : q.coord t = z := c.pos l z
  have low : lo < q.coord t := by unfold z at *; omega
  have top : q.coord t ≤ lo + 3 := by unfold z at *; omega
  by_cases mem : t ∈ ban
  · have len := List.length_erase_of_mem mem
    have big : 0 < ban.length := List.length_pos_of_mem mem
    obtain ⟨w,tag,r,nm,low',high'⟩ := short c l i (ban.erase t) (lo+3) hi (by omega)
    have ne : w ≠ t := by intro e; subst w; omega
    exact ⟨w,tag,r,fun h => nm ((List.mem_erase_of_ne ne).mpr h),by omega,high'⟩
  · refine ⟨t,c.line l z,?_,mem,low,by omega⟩
    apply Fin.ext
    simp only [residue,res,pos,z]
    omega
termination_by ban.length
decreasing_by
  classical
  change (ban.erase t).length < ban.length
  rw [List.length_erase_of_mem mem]
  omega

structure Bounds (V : Type) where
  good : V → Prop
  ball : V → List V
  size : Nat
  margin : Nat
  bound : ∀ x, (ball x).length ≤ size

def Recurs (q : Axis V L) (R : Bounds V) (l : L) : Prop :=
  ∀ i : Phase, ∀ z : Int,
    (∃ x, R.good x ∧ q.tag x = l ∧ residue q x = i ∧ z < q.coord x) ∧
    (∃ x, R.good x ∧ q.tag x = l ∧ residue q x = i ∧ q.coord x < z)

theorem away (R : Bounds V) (h : Recurs q R A) (i : Phase) (ban : List V)
    (z : Int) (left : Bool) :
    ∃ x, R.good x ∧ q.tag x = A ∧ residue q x = i ∧ x ∉ ban ∧
      (if left then q.coord x < z else z < q.coord x) := by
  obtain ⟨b,hb⟩ := span q ban
  cases left with
  | false =>
    obtain ⟨x,g,l,r,u⟩ := (h i (max z b)).1
    refine ⟨x,g,l,r,?_,by simp; omega⟩
    intro hx
    have := hb x hx
    omega
  | true =>
    obtain ⟨x,g,l,r,u⟩ := (h i (min z (-b))).2
    refine ⟨x,g,l,r,?_,by simp; omega⟩
    intro hx
    have := hb x hx
    omega

/-- The margin protects local phases. Three balls can forbid at most
three times the ball-size bound of possible short centers. -/
def delta (R : Bounds V) : Int := 2*(R.margin : Int) + 3*(3*(R.size : Int)+1)
def dist (R : Bounds V) (u v : Int) : Prop :=
  u + delta R < v ∨ v + delta R < u
def pair (P : V → V) (q : Axis V L) (R : Bounds V) (x y : V) : Prop :=
  y ∉ R.ball x ∧ q.coord x + delta R < q.coord y ∧
    dist R (q.coord (P x)) (q.coord (P y))
def hit (q : Axis V L) (R : Bounds V) (l : L) (p : Phase) (x : V) :=
  R.good x ∧ q.tag x = l ∧ residue q x = p

/-- Arbitrarily many mutually separated centers in an arbitrary
prescribed order of residues. The opposite coordinates may occur in
any order. -/
theorem extend (c : Coordinates P q) (R : Bounds V) (h : Recurs q R A)
    (partner : ∀ x, q.tag x = A → q.tag (P x) = B)
    (i : Phase) (xs : List V) :
    ∃ y, hit q R A i y ∧ ∀ x ∈ xs, pair P q R x y := by
  let forbid := fun x => R.ball x ++ covered c B (q.coord (P x)-delta R) (q.coord (P x)+delta R)
  obtain ⟨b,hb⟩ := span q xs
  obtain ⟨y,g,l,r,nm,higher⟩ := away R h i (xs.flatMap forbid) (b+delta R) false
  change b + delta R < q.coord y at higher
  refine ⟨y,⟨g,l,r⟩,?_⟩
  intro x hx
  have excl : y ∉ forbid x := fun hy => nm (List.mem_flatMap.mpr ⟨x,hx,hy⟩)
  have := hb x hx
  refine ⟨fun hy => excl (List.mem_append.mpr (Or.inl hy)),by omega,?_⟩
  unfold dist
  apply Classical.byContradiction
  intro small
  apply excl
  exact List.mem_append.mpr (Or.inr (inside c (partner y l) (by omega) (by omega)))

#print axioms short
#print axioms extend
end PancakeAudit.Placement
