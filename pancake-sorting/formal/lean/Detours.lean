/-
Construct the two possible detours on the partner line for each of
two overlapping windows on the principal line. A fixed clearance
can be imposed even when the forbidden neighborhoods are unrelated
to the coordinate order on either line.
-/
import Placement
set_option autoImplicit false
set_option maxHeartbeats 4000000
namespace PancakeAudit.Placement
open Final Internal
variable {V L M : Type} {P : V → V} {q : Axis V L} {A B : L}

def mid (a b c : Int) := a + b + c - ends true a b c - ends false a b c
def low (s : Bool) (a b c : Int) := if s then ends true a b c else mid a b c
def high (s : Bool) (a b c : Int) := if s then mid a b c else ends false a b c

theorem wide {R : Bounds V} {a b c : Int} (ab : dist R a b)
    (bc : dist R b c) (ac : dist R a c) (s : Bool) :
    low s a b c + delta R < high s a b c := by
  unfold dist at *
  cases s <;> simp only [low,high,mid,ends,↓reduceIte,Bool.false_eq_true] <;> omega

def three (P : V → V) (q : Axis V L) (R : Bounds V)
    (A : L) (p : Phase) (x y z : V) :=
  hit q R A (prev p) x ∧ hit q R A p y ∧ hit q R A (next p) z ∧
  pair P q R x y ∧ pair P q R y z ∧ pair P q R x z

/-- t is the letter inside the short gap, h is the additional long center.
Their residues agree. Both gaps have the required clearance. -/
def route (P : V → V) (q : Axis V L) (R : Bounds V)
    (A B : L) (s : Bool) (x y z t h : V) :=
  let a := q.coord (P x)
  let b := q.coord (P y)
  let c := q.coord (P z)
  let e := ends s a b c
  let ban := R.ball x ++ R.ball y ++ R.ball z
  q.tag t = B ∧ residue q t = extra s e ∧ t ∉ ban ∧
  low s a b c + R.margin < q.coord t ∧ q.coord t < high s a b c - R.margin ∧
  hit q R B (extra s e) h ∧ h ∉ ban ∧ h ∉ R.ball t ∧
  (if s then q.coord h < e - delta R else e + delta R < q.coord h) ∧
  (q.tag (P h) = A →
    q.coord (P h) < q.coord x - R.margin ∨ q.coord z + R.margin < q.coord (P h))

theorem construct (co : Coordinates P q) (R : Bounds V) (other : Recurs q R B)
    {p : Phase} {x y z : V} (T : three P q R A p x y z) (s : Bool) :
    ∃ t h, route P q R A B s x y z t h := by
  let a := q.coord (P x)
  let b := q.coord (P y)
  let c := q.coord (P z)
  let e := ends s a b c
  let ban := R.ball x ++ R.ball y ++ R.ball z
  have few : ban.length ≤ 3*R.size := by
    have := R.bound x
    have := R.bound y
    have := R.bound z
    simp only [ban,List.length_append]
    omega
  obtain ⟨_,_,_,xy,yz,xz⟩ := T
  have space : low s a b c + delta R < high s a b c :=
    wide xy.2.2 yz.2.2 xz.2.2 s
  unfold delta at space
  obtain ⟨t,lt,rt,nt,lower,upper⟩ := short co B (extra s e) ban
    (low s a b c + R.margin) (high s a b c - R.margin) (by omega)
  let around := covered co A (q.coord x - R.margin) (q.coord z + R.margin)
  obtain ⟨h,g,l,r,nm,beyond⟩ := away R other (extra s e) (ban ++ R.ball t ++ around)
    (if s then e-delta R else e+delta R) s
  have out : h ∉ around := fun bad => nm (List.mem_append.mpr (.inr bad))
  refine ⟨t,h,lt,rt,nt,lower,upper,⟨g,l,r⟩,?_,?_,?_,?_⟩
  · exact fun bad => nm (List.mem_append.mpr (.inl (List.mem_append.mpr (.inl bad))))
  · exact fun bad => nm (List.mem_append.mpr (.inl (List.mem_append.mpr (.inr bad))))
  · cases s <;> exact beyond
  · intro same
    apply Classical.byContradiction
    intro no
    apply out
    exact inside co same (by omega) (by omega)

/-- Mathematical input: an actual separated route with compatible
phases cannot escape the bound. This is precisely where the transfer
argument from the finite permutations is still needed. -/
def NoEscape (P : V → V) (q : Axis V L) (R : Bounds V) (A B : L) :=
  ∀ (p : Phase) (x y z : V), three P q R A p x y z →
  q.tag (P x) = B → q.tag (P y) = B → q.tag (P z) = B →
  ∀ (s : Bool) (t h : V), route P q R A B s x y z t h →
  ∀ f : L → Phase, f A = p →
    free s (q.coord (P x)) (q.coord (P y)) (q.coord (P z)) →
    f (q.tag (P h)) = residue q (P h)

theorem use_route (co : Coordinates P q) (R : Bounds V)
    (other : Recurs q R B)
    (partner : ∀ x, q.tag x = A → q.tag (P x) = B)
    (no : NoEscape P q R A B)
    {p : Phase} {x y z : V} (T : three P q R A p x y z) :
    stopped P q A p x y z := by
  intro s
  obtain ⟨t,h,good⟩ := construct co R other T s
  have px := partner x T.1.2.1
  have py := partner y T.2.1.2.1
  have pz := partner z T.2.2.1.2.1
  refine ⟨h,?_,good.2.2.2.2.2.1.2.2,no p x y z T px py pz s t h good⟩
  exact good.2.2.2.2.2.1.2.1.trans px.symm

theorem windows (co : Coordinates P q) (R : Bounds V)
    (main : Recurs q R A) (other : Recurs q R B)
    (partner : ∀ x, q.tag x = A → q.tag (P x) = B)
    (no : NoEscape P q R A B) (p : Phase) :
    ∃ x y z w : V,
    q.tag x = A ∧ q.tag y = A ∧ q.tag z = A ∧ q.tag w = A ∧
    residue q x = prev p ∧ residue q y = p ∧ residue q z = next p ∧
    residue q w = prev p ∧ stopped P q A p x y z ∧ stopped P q A (next p) y z w := by
  obtain ⟨x,hx,_⟩ := extend co R main partner (prev p) []
  obtain ⟨y,hy,xy⟩ := extend co R main partner p [x]
  obtain ⟨z,hz,yz⟩ := extend co R main partner (next p) [x,y]
  obtain ⟨w,hw,zw⟩ := extend co R main partner (prev p) [x,y,z]
  refine ⟨x,y,z,w,hx.2.1,hy.2.1,hz.2.1,hw.2.1,
    hx.2.2,hy.2.2,hz.2.2,hw.2.2,use_route co R other partner no ?_,
    use_route co R other partner no ?_⟩
  · exact ⟨hx,hy,hz,xy x (by simp),yz y (by simp),yz x (by simp)⟩
  · have r1 := (by decide : ∀ i : Phase, prev (next i) = i) p
    have r2 := (by decide : ∀ i : Phase, next (next i) = prev i) p
    unfold three
    rw [r1,r2]
    exact ⟨hy,hz,hw,yz y (by simp),zw z (by simp),zw y (by simp)⟩

structure Facts (P : V → V) (q : Axis V L) (ok : Choices L) : Prop where
  internal : ∀ l, Every (onLine P q l)
  success : ∀ l i, ∃ a, ok l i a
  clash : ∀ l a b c, ok l 0 a → ok l 1 b → ok l 2 c → Clash a b c
  zero : ∀ x, q.tag (P x) ≠ q.tag x →
    ok (q.tag x) (residue q x) (some (q.tag (P x),residue q (P x)))
  coords : Nonempty (Coordinates P q)
  recur : ∀ A B, B ≠ A → (∀ x, q.tag x = A → q.tag (P x) = B) →
    ∃ R, Recurs q R A ∧ Recurs q R B ∧ NoEscape P q R A B

theorem recover {ok : Choices L} (hyp : Facts P q ok) : Inputs P q ok := by
  obtain ⟨co⟩ := hyp.coords
  have cross : ∀ x, q.tag (P x) ≠ q.tag x := by
    intro x eq
    exact no_internal (hyp.internal (q.tag x)) (x:=q.coord (P x)) (y:=q.coord x)
      ⟨x,rfl,eq,rfl,rfl⟩
  refine ⟨hyp.internal,hyp.success,hyp.clash,hyp.zero,?_⟩
  intro l p
  obtain ⟨B,π,_,only⟩ := fixed_exclusions (ok l) (hyp.success l) (hyp.clash l)
  have same : ∀ x, q.tag x = l → q.tag (P x) = B := by
    intro x hx
    have h := hyp.zero x (cross x)
    rw [hx] at h
    exact congrArg Prod.fst (Option.some.inj (only _ _ h))
  have diff : B ≠ l := by
    intro eq
    have ht := co.line l 0
    exact cross _ ((same _ ht).trans (eq.trans ht.symm))
  obtain ⟨R,main,other,no⟩ := hyp.recur l B diff same
  exact windows co R main other same no p

theorem contradiction (A : Axis V L) (B : Axis V M)
    (oa : Choices L) (ob : Choices M)
    (ha : Facts B.move A oa) (hb : Facts A.move B ob) (x : V) : False :=
  conclusion A B oa ob (recover ha) (recover hb) x

#print axioms construct
#print axioms windows
#print axioms recover
#print axioms contradiction
end PancakeAudit.Placement
