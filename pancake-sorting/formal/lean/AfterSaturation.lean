/-
The endpoint argument in §6 needs only the first saturation step.
Keep s(S) = C after eliminating F. A center adjacent to S cannot fail.
-/
import Residual
set_option autoImplicit false
set_option maxHeartbeats 4000000
namespace PancakeAudit.Residual
variable {V : Type} (L : Line V) {S : Int → Prop}
variable (sat : Saturated L S) (lang : Language L S) (ord : Order L)

include sat lang ord in
theorem both_endpoints_T {b w x : Int} (cb : C b) (sw : S w) (ew : E L w b)
    (adj : (x-b).natAbs = 1) : ¬ S x := by
  intro sx
  obtain ⟨v,dv,ev⟩ := lang.source sw
  obtain ⟨dt,pv,_,cf⟩ := pair_laws dv
  rcases lang.form sw ew dv ev with a|m
  · have nv : ¬ S v := by
      intro sv
      obtain ⟨j,cj,_,ej⟩ := sat.fromS sv
      have eq := L.pos_inj (ej.symm.trans ev)
      exact (pair_laws (sat.inside sw)).1 (eq ▸ cj)
    have dx : x ≠ v := by intro h; subst x; exact nv sx
    have eq : x = 2*b-v := by omega
    have sc : S (2*b-v) := eq ▸ sx
    obtain ⟨word,mem,ru,rc,rw,ca,cw,_,_⟩ := lang.atA sw ew ev a
    have dr := (pair_laws (sat.inside sw)).1
    have nr := no_SS L sat lang ord sw
    have choice := (wordsA word mem).1
    simp only [Bool.or_eq_true] at choice
    rcases choice with (((h|h)|h)|h)|h
    · exact (end_in_T L sat lang ord (ru h) _ _ rfl rfl dr nr).1
        (pair_laws (sat.inside sw)).2.2.2
    · exact (end_in_T L sat lang ord (rc h) _ _ rfl rfl dr nr).2 sc
    · exact (end_in_T L sat lang ord (rw h) _ _ rfl rfl dr nr).2 sw
    · exact cannot_start_S L sat cb sc dv (ca h)
    · exact cannot_start_S L sat cb sc (sat.inside sw) (cw h)
  · have nt := tt L sat lang cb sw ew ev m
    have stop : ∀ {y}, Tr L b (pair v) y → D y ∧ ¬ S y :=
      fun tr => end_in_T L sat lang ord tr _ _ rfl rfl dt nt
    by_cases near : (v-b).natAbs = 2
    · obtain ⟨av,_,_⟩ := near_positions cb near
      have dx : x ≠ pair v := by intro h; subst x; exact nt sx
      have eq : x = 2*b-pair v := by omega
      rw [eq] at sx
      obtain ⟨word,mem,rw,ac,aw,_⟩ := lang.atB3 sw ew ev near
      have sel := wordsB3 word mem
      simp only [Bool.or_eq_true,Bool.and_eq_true] at sel
      rcases sel with ((h|h)|⟨h,_⟩)|⟨h,_⟩
      · have no := mate_exclusion L sat cb (pair_laws (sat.inside sw)).1
        rw [(pair_laws (sat.inside sw)).2.1] at no
        exact no (rw h)
      · exact (stop (ac h)).2 sx
      · exact (stop (aw h)).2 sw
      · exact (stop (ac h)).2 sx
    · have far : Far v b := ⟨m, by unfold marked at m; omega⟩
      rcases B12_options L (lang.far sw ew ev far) with t|t|t
      · exact (stop t).2 sw
      · exact mate_exclusion L sat cb dt (by rwa [pv])
      · exact (stop t).1 cf

/- Onto is precisely the recording rule for nonfacing centers. -/
include sat lang ord in
theorem after_saturation (onto : ∀ b, C b → ∃ w, S w ∧ E L w b) : False := by
  obtain ⟨x,sx,_⟩ := onto 0 (by decide)
  have dx := sat.inside sx
  have exists_adj : ∃ b, C b ∧ (x-b).natAbs = 1 := by
    unfold D at dx
    by_cases m : x % 3 = 1
    · exact ⟨x-1,by unfold C; omega, by omega⟩
    · exact ⟨x+1,by unfold C; omega, by omega⟩
  obtain ⟨b,cb,a⟩ := exists_adj
  obtain ⟨w,sw,ew⟩ := onto b cb
  exact both_endpoints_T L sat lang ord cb sw ew a sx

#print axioms both_endpoints_T
#print axioms after_saturation

/- Strict positive reachability on P suffices. No global ordering of
   distinct P-lines, choice of origins or stationarity of an order is used. -/
inductive Ahead (s : V → V) : V → V → Prop
  | one {x : V} : Ahead s x (s x)
  | more {x z : V} : Ahead s (s x) z → Ahead s x z

theorem ahead_trans {s : V → V} {x y z : V}
    (u : Ahead s x y) (v : Ahead s y z) : Ahead s x z := by
  induction u with
  | one => exact Ahead.more v
  | more _ ih => exact Ahead.more (ih v)

def reachabilityOrder (L : Line V) (acyclic : ∀ x, ¬ Ahead L.s x x) : Order L where
  lt := Ahead L.s
  irr := acyclic
  trans := ahead_trans
  step := fun _ => Ahead.one
  immediate := by
    intro x z h
    cases h with
    | one => exact Or.inl rfl
    | more u => exact Or.inr u

end PancakeAudit.Residual
