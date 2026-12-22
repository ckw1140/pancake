/-
§5 deterministic link between the two records of each center and
the stationary ticket argument. Block i contains 3i, 3i+1, 3i+2.
The two noncenter positions are identified with (i,false),(i,true).
The actual test classification leading to these records is external.
-/
import Stationary
import Residual
set_option autoImplicit false
set_option maxHeartbeats 4000000
namespace PancakeAudit.Records
open Stationary Residual
variable {V Ω W : Type} {L : Line V} {F : Int → Prop} {r : Slot → Int}

structure Recorded (L : Line V) (F : Int → Prop) (r : Slot → Int) : Prop where
  inside : ∀ s, D (r s)
  facing : ∀ i, F i →
    r (i,false) = 3*i-2 ∧ r (i,true) = 3*i+2 ∧
    E L (r (i,false)) (3*i+1) ∧ E L (r (i,true)) (3*i-1)
  other : ∀ i, ¬ F i →
    E L (r (i,false)) (3*i) ∧ E L (r (i,true)) (pair (r (i,false)))

def slotOf (x : Int) : Slot := (x/3,decide (x%3=2))
def pos (s : Slot) := 3*s.1 + if s.2 then 2 else 1

theorem position {x : Int} (dx : D x) : pos (slotOf x) = x := by
  unfold D at dx
  simp only [pos,slotOf,decide_eq_true_eq]
  split <;> omega

theorem target {x y a b : Int} (h : x=y) (p : E L x a) (q : E L y b) : a=b := by
  subst y
  exact L.pos_inj (p.symm.trans q)

theorem first (u : Recorded L F r) {i j : Int} {b : Bool} (ni : ¬ F i)
    (eq : r (i,false) = r (j,b)) : (i,false) = (j,b) := by
  have s := (u.other i ni).1
  by_cases fj : F j
  · obtain ⟨_,_,x,y⟩ := u.facing j fj
    cases b
    · have := target eq s x; omega
    · have := target eq s y; omega
  · obtain ⟨w,v⟩ := u.other j fj
    cases b
    · have := target eq s w
      exact Prod.ext (by simp; omega) rfl
    · have := target eq s v
      have d := (pair_laws (u.inside (j,false))).1
      unfold D at d
      omega

theorem uu (u : Recorded L F r) {i j : Int} {b c : Bool} (fi : F i) (fj : F j)
    (eq : r (i,b) = r (j,c)) : (i,b) = (j,c) := by
  obtain ⟨x,y,_⟩ := u.facing i fi
  obtain ⟨v,w,_⟩ := u.facing j fj
  cases b <;> cases c <;> simp_all <;> omega

theorem ut (u : Recorded L F r) {i j : Int} {b : Bool} (fi : F i) (nj : ¬ F j)
    (eq : r (i,b) = r (j,true)) : False := by
  obtain ⟨x,y,f,g⟩ := u.facing i fi
  have v := (u.other j nj).2
  have h : pair (r (j,false)) = pair (r (i,!b)) := by
    cases b
    · have a := target eq f v
      rw [← a]
      simp only [Bool.not_false,y,pair]
      split <;> omega
    · have a := target eq g v
      rw [← a]
      simp only [Bool.not_true,x,pair]
      split <;> omega
  have w := congrArg pair h
  rw [(pair_laws (u.inside (j,false))).2.1,(pair_laws (u.inside (i,!b))).2.1] at w
  have same : j=i := congrArg Prod.fst (first u nj w)
  exact nj (same.symm ▸ fi)

theorem unique (u : Recorded L F r) : Inj r := by
  rintro ⟨i,b⟩ ⟨j,c⟩ eq
  by_cases fi : F i
  · by_cases fj : F j
    · exact uu u fi fj eq
    · cases c
      · exact (first u fj eq.symm).symm
      · exact False.elim (ut u fi fj eq)
  · cases b
    · exact first u fi eq
    · by_cases fj : F j
      · exact False.elim (ut u fj fi eq.symm)
      · cases c
        · exact (first u fj eq.symm).symm
        · have h := target eq (u.other i fi).2 (u.other j fj).2
          have w := congrArg pair h
          rw [(pair_laws (u.inside (i,false))).2.1,(pair_laws (u.inside (j,false))).2.1] at w
          have ij : i=j := congrArg Prod.fst (first u fi w)
          rw [ij]

theorem injective (u : Recorded L F r) : Inj (fun i => slotOf (r i)) := by
  intro i j eq
  have p := congrArg pos eq
  rw [position (u.inside i),position (u.inside j)] at p
  exact unique u p

theorem covered (u : Recorded L F r) (sat : ∀ i, full (fun s => slotOf (r s)) i)
    {x : Int} (hx : D x) : ∃ a, r a = x := by
  obtain ⟨a,h⟩ := sat (slotOf x).1 (slotOf x).2
  change slotOf (r a) = slotOf x at h
  have p := congrArg pos h
  rw [position (u.inside a),position hx] at p
  exact ⟨a,p⟩

theorem roles_after_F (u : Recorded L F r) (sat : ∀ i, full (fun s => slotOf (r s)) i)
    (nf : ∀ i, ¬ F i) (far : ∀ i, Far (r (i,false)) (3*i)) :
    Saturated L (fun x => ∃ i, r (i,false) = x) := by
  constructor
  · rintro _ ⟨i,rfl⟩
    exact u.inside _
  · rintro _ ⟨i,rfl⟩
    exact ⟨3*i,by unfold C; omega,far i,(u.other i (nf i)).1⟩
  · intro v dv nov
    obtain ⟨⟨i,b⟩,e⟩ := covered u sat dv
    cases b
    · exact False.elim (nov ⟨i,e⟩)
    · subst v
      exact ⟨_,⟨i,rfl⟩,(u.other i (nf i)).2⟩

theorem almost_every_slot [Add W] [LE W] (μ : Law Ω W)
    (line : Ω → Line V) (faces : Ω → Int → Prop) (rec : Ω → Slot → Int)
    (valid : ∀ x, Recorded (line x) (faces x) (rec x))
    (obs : ∀ i j, μ.meas (fun x => traffic (fun s => slotOf (rec x s)) i j))
    (meas : ∀ j, μ.meas (fun x => cap (fun s => slotOf (rec x s)) j))
    (move : ∀ i j k x, traffic (fun s => slotOf (rec (μ.shift k x) s)) i j =
      traffic (fun s => slotOf (rec x s)) (i+k) (j+k)) :
    μ.ae (fun x => ∀ i, full (fun s => slotOf (rec x s)) i) :=
  saturation (d:=fun x s => slotOf (rec x s))
    ⟨fun x => injective (valid x),obs,meas,move⟩

#print axioms injective
#print axioms roles_after_F
#print axioms almost_every_slot
end PancakeAudit.Records
