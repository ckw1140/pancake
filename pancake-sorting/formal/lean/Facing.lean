/-
Independent audit of §5.3 (eliminating F) up to reflection, with the
arbitrary predecessor d and its partner e allowed to be off the line.
Uses only the lists, coordinate geometry, and next-step interface.
-/
import Residual
set_option autoImplicit false
set_option maxHeartbeats 4000000
set_option maxRecDepth 4000
namespace PancakeAudit.Residual
variable {V : Type} (L : Line V)

theorem wordsB12_next : ∀ x ∈ archiveB12,
    (has x "rw" || has x "rf" || has x "ra" || has x "rc") = true := by
  decide

theorem at_front {b x t : Int} {z : V} (walk : Via L.pos L.s b (L.pos x) z)
    (succ : E L x t) (unm : ¬ marked t b) : z = L.pos t := by
  cases walk with
  | one eq => exact eq.symm.trans succ
  | more eq sk _ => exact False.elim (unm (sk t (succ.symm.trans eq)))

theorem at_end {b t y : Int} {z : V} (walk : Via L.pos L.s b z (L.pos y))
    (pred : E L t y) (unm : ¬ marked t b) : z = L.pos t := by
  rcases end_cut L walk pred with eq|⟨_,sk⟩
  · exact eq
  · exact False.elim (unm (sk t rfl))

/- At a nonfacing center k with w = 1, r = 2, u = 3, these are the
   necessary conditions for the secondary failure. For B3 we need no
   part of its failure word, just the two actual P edges. -/
def Secondary (k : Int) : Prop :=
  (∃ a, (a-k).natAbs = 1 ∧ Aword L 1 k a (2*k-a)) ∨
  (∃ v, Far v k ∧ ∃ word ∈ archiveB12,
    (has word "rw" = true → Tr L k 2 1) ∧
    (has word "rf" = true → Tr L k 2 (Out v)) ∧
    (has word "ra" = true → Tr L k 2 (k-1)) ∧
    (has word "rc" = true → Tr L k 2 (k+1))) ∨
  (∃ v, (v-k).natAbs = 2 ∧ E L v 2 ∧ E L 3 (pair v))

theorem secondary_impossible {k : Int} (ck : C k) (distant : 6 ≤ k)
    (pred0 : E L k 0) (preda : E L 2 (-1)) (sec : Secondary L k)
    (be : Tr L 0 0 (k+1)) (ey : Tr L 0 (k+1) 2) : False := by
  have nem : ¬ marked (-1) k := by unfold C at ck; unfold marked; omega
  have zero : ¬ marked 0 k := by unfold C at ck; unfold marked; omega
  have out2 : ∀ {z}, Tr L k 2 z → z = -1 :=
    fun t => L.pos_inj (at_front L t preda nem)
  have outk : ∀ {z}, Tr L k k z → z = 0 :=
    fun t => L.pos_inj (at_front L t pred0 zero)
  rcases sec with ⟨a,ha,word,mem,ru,rc,rw,_,_,bc,bu⟩ | ⟨v,fv,word,mem,rw,rf,ra,rc⟩ | ⟨v,near,vy,ut⟩
  · have sel := (wordsA word mem).2
    simp only [Bool.or_eq_true,beq_iff_eq] at sel
    have u : Out 1 = 3 := by decide
    rcases sel with (((h|h)|h)|h)|h
    · have := out2 (ru h)
      omega
    · have := out2 (rc h)
      omega
    · have := out2 (rw h)
      omega
    · have := outk (bc h).1
      omega
    · have := outk (bu h).1
      omega
  · have sel := wordsB12_next word mem
    simp only [Bool.or_eq_true] at sel
    rcases sel with ((h|h)|h)|h
    · have := out2 (rw h)
      omega
    · have z := (pair_laws (markD ck fv.1)).2.2.2
      rw [out2 (rf h)] at z
      exact (by decide : ¬ C (-1)) z
    · have := out2 (ra h)
      omega
    · have := out2 (rc h)
      omega
  · by_cases left : v = k - 2
    · have unmarked : ¬ marked v 0 := by unfold C at ck; unfold marked; omega
      have eq := L.pos_inj (at_end L ey vy unmarked)
      omega
    · have pv : pair v = k + 1 := by unfold C at ck; unfold pair; split <;> omega
      rw [pv] at ut
      have eq := L.pos_inj (at_end L be ut (by unfold marked; decide))
      omega

/- At c = 1: U means a facing center at 3, S gives the secondary
   failure, T identifies v = 1 at a nonfacing center h ≠ 0. In the
   latter case h is A or B. In B we have its edge u → J(v) = 2. -/
def Role : Prop :=
  E L 1 4 ∨ (∃ k, C k ∧ Far 1 k ∧ E L 1 k ∧ Secondary L k) ∨
  (∃ h, C h ∧ h ≠ 0 ∧ ((1-h).natAbs = 1 ∨ ∃ w, D w ∧ E L (Out w) (pair 1)))

def NormalizedF (d e : V) : Prop :=
  Tr L 0 1 2 ∨
  (Via L.pos L.s 0 (L.pos 1) d ∧ Via L.pos L.s 0 (L.pos 0) e ∧ Via L.pos L.s 0 e (L.pos 2))

theorem no_facing {d e : V} (p : L.s d = L.pos 0) (ya : E L 2 (-1))
    (don : ∀ i, d = L.pos i → C i) (eon : ∀ i, e = L.pos i → D i)
    (partner : ∀ i, d = L.pos i → 6 ≤ i → e = L.pos (i+1))
    (role : Role L) (fail : NormalizedF L d e) : False := by
  rcases role with u|⟨k,ck,fk,cw,sec⟩|⟨h,ch,ne,b⟩
  · rcases fail with cy|⟨cd,_,_⟩
    · have eq := L.pos_inj (at_front L cy u (by unfold marked; decide))
      omega
    · exact (by decide : ¬ C 4) (don 4 (at_front L cd u (by unfold marked; decide)))
  · have um : ¬ marked k 0 := fun m => markD (by decide : C 0) m ck
    rcases fail with cy|⟨cd,be,ey⟩
    · have eq := L.pos_inj (at_front L cy cw um)
      exact (by decide : ¬ C 2) (eq.symm ▸ ck)
    · have dk := at_front L cd cw um
      have dist : 6 ≤ k := by
        unfold C at ck
        unfold Far marked at fk
        omega
      have ek := partner k dk dist
      rw [dk] at p
      rw [ek] at be ey
      exact secondary_impossible L ck dist p ya sec be ey
  · rcases b with adj|⟨w,dw,uy⟩
    · unfold C at ch
      omega
    · have cu := (pair_laws dw).2.2.2
      have um : ¬ marked (Out w) 0 := fun m => markD (by decide : C 0) m cu
      rcases fail with cy|⟨_,_,ey⟩
      · have eq := L.pos_inj (at_end L cy (y:=2) uy um)
        exact (by decide : ¬ C 1) (eq.symm ▸ cu)
      · exact eon (Out w) (at_end L ey (y:=2) uy um) cu

#print axioms wordsB12_next
#print axioms secondary_impossible
#print axioms no_facing
end PancakeAudit.Residual
