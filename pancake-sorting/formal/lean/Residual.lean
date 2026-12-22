/-
Independent proof for selected deterministic obstructions of §§5–6.
The executable plan classification supplies the archive of words.
Passing from a stationary model to a saturated line and interpreting
words as geometric paths require separate hypotheses. All coordinates and walk lengths are unbounded.
-/
import PancakeAudit
import Archive
set_option autoImplicit false
set_option maxHeartbeats 5000000
set_option maxRecDepth 4000
namespace PancakeAudit
namespace Residual

def pair (x : Int) := if x % 3 = 1 then x+1 else x-1
abbrev C (x : Int) := x % 3 = 0
abbrev D (x : Int) := x % 3 ≠ 0
def Far (w b : Int) := marked w b ∧ 5 ≤ (w-b).natAbs
def Out (w : Int) := 2 * pair w - w

theorem pair_laws {x : Int} (hx : D x) :
    D (pair x) ∧ pair (pair x) = x ∧ (pair x - x).natAbs = 1 ∧ C (Out x) := by
  unfold C Out D pair at *
  split <;> split <;> omega

theorem markD {x b : Int} (cb : C b) (hx : marked x b) : D x := by
  unfold marked C D at *
  omega

/- All finite P-walks whose strictly intermediate vertices are allowed
   to be skipped. A point of the principal line can only be skipped
   when it is marked in this particular test. External points can always
   be skipped, intentionally weakening the necessary condition. -/
variable {V : Type}
def Skippable (ι : Int → V) (b : Int) (v : V) :=
  ∀ z, ι z = v → marked z b

inductive Via (ι : Int → V) (s : V → V) (b : Int) : V → V → Prop
  | one {x y} : s x = y → Via ι s b x y
  | more {x y z} : s x = z → Skippable ι b z → Via ι s b z y → Via ι s b x y

def Trace (ι : Int → V) (s : V → V) (b x y : Int) :=
  Via ι s b (ι x) (ι y)

structure Line (V : Type) where
  pos : Int → V
  s : V → V
  pos_inj : Inj pos
  s_inj : Inj s

variable (L : Line V)
abbrev E := fun (x y : Int) => L.s (L.pos x) = L.pos y
abbrev Tr := Trace L.pos L.s

theorem start {b x y z : Int} (t : Tr L b x y) (h : E L x z) :
    z = y ∨ (marked z b ∧ Tr L b z y) := by
  cases t with
  | one e => exact Or.inl (L.pos_inj (h.symm.trans e))
  | more e sk rest =>
    rw [← e, h] at sk rest
    exact Or.inr ⟨sk z rfl, rest⟩

theorem start_fixed {b x y z : Int} (t : Tr L b x y) (h : E L x z)
    (cb : C b) (cz : C z) : z = y := by
  rcases start L t h with eq | ⟨mk,_⟩
  · exact eq
  · exact False.elim (markD cb mk cz)

/- These are precisely the outgoing roles needed after excluding F.
   In particular, neither mate exclusion nor the B3 conclusion is assumed. -/
structure Saturated (L : Line V) (S : Int → Prop) : Prop where
  inside : ∀ {w}, S w → D w
  fromS : ∀ {w}, S w → ∃ b, C b ∧ Far w b ∧ E L w b
  fromT : ∀ {v}, D v → ¬ S v → ∃ w, S w ∧ E L v (pair w)

variable {S : Int → Prop}

theorem end_in_pair (sat : Saturated L S) {b : Int} (cb : C b)
    {u v : V} (walk : Via L.pos L.s b u v) :
    ∀ x y, u = L.pos x → v = L.pos y → D x → D y → S (pair y) := by
  induction walk with
  | one e =>
    intro x y xu yv dx dy
    rw [xu,yv] at e
    by_cases hx : S x
    · obtain ⟨z,cz,_,ez⟩ := sat.fromS hx
      have eq : z = y := L.pos_inj (ez.symm.trans e)
      exact False.elim (dy (eq ▸ cz))
    · obtain ⟨w,sw,ew⟩ := sat.fromT dx hx
      have eq : pair w = y := L.pos_inj (ew.symm.trans e)
      rw [← eq,(pair_laws (sat.inside sw)).2.1]
      exact sw
  | @more u v z e sk rest ih =>
    intro x y xu yv dx dy
    rw [xu] at e
    by_cases hx : S x
    · obtain ⟨k,ck,_,ek⟩ := sat.fromS hx
      have mk := sk k (ek.symm.trans e)
      exact False.elim (markD cb mk ck)
    · obtain ⟨w,sw,ew⟩ := sat.fromT dx hx
      exact ih (pair w) y (e.symm.trans ew) yv (pair_laws (sat.inside sw)).1 dy

theorem cannot_start_S (sat : Saturated L S) {b x y : Int} (cb : C b)
    (sx : S x) (dy : D y) (tr : Tr L b x y) : False := by
  obtain ⟨z,cz,_,ez⟩ := sat.fromS sx
  have eq := start_fixed L tr ez cb cz
  exact dy (eq ▸ cz)

theorem mate_exclusion (sat : Saturated L S) {b x : Int} (cb : C b) (dx : D x) :
    ¬ Tr L b x (pair x) := by
  intro tr
  obtain ⟨dpx,eq,_⟩ := pair_laws dx
  have sx := end_in_pair L sat cb tr x (pair x) rfl rfl dx dpx
  rw [eq] at sx
  exact cannot_start_S L sat cb sx dpx tr

/- Verify finite consequences directly on the 134 strings, preserving
   list separators. Only Bool arithmetic is used before applying the
   consequences to actual paths. -/
def hasSub (sub : List Char) : List Char → Bool
  | [] => false
  | c::cs => sub.isPrefixOf (c::cs) || hasSub sub cs

def has (word part : String) := hasSub part.toList word.toList

theorem wordsF : ∀ x ∈ archiveF,
    (has x "xcya" || has x "yaxc" || x == "xcdbeya" || x == "yadbexc") = true := by
  decide

theorem wordsA : ∀ x ∈ archiveA,
    (has x "ru" || has x "rc" || has x "rw" || has x "ca" || has x "cw") = true ∧
    (has x "ru" || has x "rc" || has x "rw" ||
      x == "u|wbcar" || x == "wbucar") = true := by
  decide

theorem wordsB3 : ∀ x ∈ archiveB3,
    (has x "rw" || has x "ac" || (has x "aw" && has x "rc") ||
       (has x "ac" && has x "ru")) = true := by
  decide

theorem wordsB12 : ∀ x ∈ archiveB12,
    (has x "tw" || has x "tv" || has x "tf") = true ∧
    (has x "rw" || has x "tv" || has x "vrfutwb" ||
      (has x "ra" && has x "tf") || (has x "rc" && has x "tf")) = true := by
  decide

/- The interface below spells out the allowed transfer from failed words
   to the directed P paths required by the local proofs. It does not ask
   for any negative conclusion about such a path. -/
def B3word (w : Int) : Prop :=
  ∃ word ∈ archiveB3,
    (has word "rw" = true → Tr L 0 (pair w) w) ∧
    (has word "ac" = true → Tr L 0 (-1) 1) ∧
    (has word "aw" = true → Tr L 0 (-1) w) ∧
    (has word "rc" = true → Tr L 0 (pair w) 1)

def B12tail (W b v : Int) : Prop :=
  ∃ word ∈ archiveB12,
    (has word "tw" = true → Tr L b (pair v) W) ∧
    (has word "tv" = true → Tr L b (pair v) v) ∧
    (has word "tf" = true → Tr L b (pair v) (Out v))

theorem B12_options {W b v : Int} (data : B12tail L W b v) :
    Tr L b (pair v) W ∨ Tr L b (pair v) v ∨ Tr L b (pair v) (Out v) := by
  obtain ⟨word,mem,tw,tv,tf⟩ := data
  have h := (wordsB12 word mem).1
  simp only [Bool.or_eq_true] at h
  rcases h with (h|h)|h
  · exact Or.inl (tw h)
  · exact Or.inr (Or.inl (tv h))
  · exact Or.inr (Or.inr (tf h))

theorem B3_filter (sat : Saturated L S) {w : Int} (sw : S w)
    (data : B3word L w) :
    ¬ S (-1) ∧ (S (pair w) → Tr L 0 (-1) 1) := by
  obtain ⟨word,mem,rw,ac,aw,rc⟩ := data
  have choice := wordsB3 word mem
  have no_rw : has word "rw" ≠ true := by
    intro e
    have no := mate_exclusion L sat (b:=0) (by decide) (pair_laws (sat.inside sw)).1
    rw [(pair_laws (sat.inside sw)).2.1] at no
    exact no (rw e)
  have d1 : D 1 := by decide
  have c0 : C 0 := by decide
  have use_ac : Tr L 0 (-1) 1 → ¬ S (-1) ∧ (S (pair w) → Tr L 0 (-1) 1) :=
    fun tr => ⟨fun sy => cannot_start_S L sat c0 sy d1 tr, fun _ => tr⟩
  simp only [Bool.or_eq_true,Bool.and_eq_true] at choice
  rcases choice with ((h|h)|⟨h,k⟩)|⟨h,_⟩
  · exact False.elim (no_rw h)
  · exact use_ac (ac h)
  · exact ⟨fun sy => cannot_start_S L sat c0 sy (sat.inside sw) (aw h),
           fun sr => False.elim (cannot_start_S L sat c0 sr d1 (rc k))⟩
  · exact use_ac (ac h)

/- When v is the recorded second position of a nonfacing center,
   it is at a central endpoint (A) or a mark (B). For B there is
   an actual edge u → t. For a distant v, the B12 tail must occur. -/
structure ResidualRules (L : Line V) (S : Int → Prop) : Prop where
  form : ∀ {W H v}, S W → E L W H → D v → E L v (pair W) →
    (v-H).natAbs = 1 ∨ marked v H
  edge : ∀ {W H v}, S W → E L W H → E L v (pair W) → marked v H →
    E L (Out W) (pair v)
  far : ∀ {W H v}, S W → E L W H → E L v (pair W) → Far v H →
    B12tail L W H v

theorem first_two {b v r h y : Int} (cb : C b) (ch : C h)
    (evr : E L v r) (erh : E L r h) (t : Tr L b v y) : r = y ∨ h = y := by
  rcases start L t evr with eq | ⟨_,rest⟩
  · exact Or.inl eq
  · exact Or.inr (start_fixed L rest erh cb ch)

theorem b3_separation {w h : Int} (fw : Far w 0)
    (ch : C h) (fh : Far (pair w) h) : h ≠ -3 ∧ pair w ≠ -1 ∧ pair w ≠ -3 := by
  unfold Far marked C pair at *
  split <;> omega

theorem b3_source {H : Int} (ch : C H) (ne : H ≠ 0)
    (form : (-1-H).natAbs = 1 ∨ marked (-1) H) :
    marked (-1) H ∧ H ≤ -3 ∧ (H = -3 ∨ Far (-1) H) := by
  unfold Far marked C at *
  omega

theorem b3_last {W : Int} (fw : Far W (-3)) :
    ¬ marked (pair W) 0 ∧ (pair W = 1 → Out W = 0) := by
  unfold Far marked Out pair at *
  split <;> omega

/- The B3 argument uses the center recording a = -1.
   Once the B3 configuration is normalized, even its conclusion is an
   actual edge 0 → -2, not merely a longer P path. -/
theorem b3_short (sat : Saturated L S) (rules : ResidualRules L S)
    {w : Int} (sw : S w) (sr : S (pair w))
    (ew : E L w 0) (ev : E L (-2) (pair w)) (bad : B3word L w) :
    E L 0 (-2) := by
  obtain ⟨nt,ac⟩ := B3_filter L sat sw bad
  have tr := ac sr
  obtain ⟨k,_,fw,ek⟩ := sat.fromS sw
  have k0 : k = 0 := L.pos_inj (ek.symm.trans ew)
  subst k
  obtain ⟨h,ch,fh,er⟩ := sat.fromS sr
  obtain ⟨nh,nr,nr'⟩ := b3_separation fw ch fh
  have da : D (-1) := by decide
  obtain ⟨W,sW,ea⟩ := sat.fromT da nt
  obtain ⟨H,cH,fW,eW⟩ := sat.fromS sW
  have ne : H ≠ 0 := by
    intro eq
    subst H
    have same : W = w := L.pos_inj (L.s_inj (eW.trans ew.symm))
    subst W
    have eq' : (-1 : Int) = -2 := L.pos_inj (L.s_inj (ea.trans ev.symm))
    omega
  obtain ⟨mk,_,alt⟩ := b3_source cH ne (rules.form sW eW da ea)
  have neR : pair w ≠ W := by
    intro eq
    rw [← eq, (pair_laws (sat.inside sw)).2.1] at ea
    have clash := first_two L (by decide : C 0) (by decide : C 0) ea ew tr
    have dw := fw.2
    omega
  have near : H = -3 := by
    rcases alt with near | distant
    · exact near
    · have opts := B12_options L (rules.far sW eW ea distant)
      have peq : pair (-1) = -2 := by decide
      have ueq : Out (-1) = -3 := by decide
      rw [peq,ueq] at opts
      have hne : h ≠ W := fun eq => sat.inside sW (eq ▸ ch)
      rcases opts with tw|tv|tf
      · exact False.elim ((first_two L cH ch ev er tw).elim neR hne)
      · have either := first_two L cH ch ev er tv
        unfold C at ch
        omega
      · exact False.elim ((first_two L cH ch ev er tf).elim nr' nh)
  subst H
  obtain ⟨nm,last⟩ := b3_last fW
  have R1 : pair W = 1 := (start L tr ea).elim id (fun h' => False.elim (nm h'.1))
  have e := rules.edge sW eW ea mk
  rw [last R1, show pair (-1) = -2 by decide] at e
  exact e

#print axioms mate_exclusion
#print axioms B3_filter
#print axioms b3_short

/- General local coordinates. The remainder of this file does not require
   one fixed orientation or one fixed origin for the S,S argument. -/
theorem nearD {b x : Int} (cb : C b) (near : (x-b).natAbs = 1) : D x := by
  unfold C D at *
  omega

theorem end_cut {b : Int} {x y z : V} (tr : Via L.pos L.s b x y)
    (e : L.s z = y) :
    x = z ∨ (Via L.pos L.s b x z ∧ Skippable L.pos b z) := by
  induction tr with
  | one h => exact Or.inl (L.s_inj (h.trans e.symm))
  | more h sk _ ih =>
    rcases ih e with eq|⟨t,k⟩
    · subst z
      exact Or.inr ⟨Via.one h,sk⟩
    · exact Or.inr ⟨Via.more h sk t,k⟩

theorem forced_last {x y z b : Int} (cb : C b)
    (tr : Tr L b x y) (e : E L z y) (cz : C z) : x = z := by
  rcases end_cut L tr e with eq|⟨_,sk⟩
  · exact L.pos_inj eq
  · exact False.elim (markD cb (sk z rfl) cz)

/- The strict order can be the lexicographic order of P lines and their
   integer coordinates. Only transitivity and the successor property are
   needed. Nothing probabilistic depends on choosing that order. -/
structure Order (L : Line V) where
  lt : V → V → Prop
  irr : ∀ x, ¬ lt x x
  trans : ∀ {x y z}, lt x y → lt y z → lt x z
  step : ∀ x, lt x (L.s x)
  immediate : ∀ {x z}, lt x z → L.s x = z ∨ lt (L.s x) z

variable (O : Order L)
abbrev Lt (x y : Int) := O.lt (L.pos x) (L.pos y)

theorem before {b : Int} {x y : V} (t : Via L.pos L.s b x y) : O.lt x y := by
  induction t with
  | one h => rw [← h]; exact O.step _
  | more h _ _ ih => rw [← h] at ih; exact O.trans (O.step _) ih

theorem avoid {b z : Int} (cb : C b) (cz : C z) {x y : V}
    (t : Via L.pos L.s b x y) (h : O.lt x (L.pos z)) (ne : y ≠ L.pos z) :
    O.lt y (L.pos z) := by
  induction t with
  | one e =>
    rcases O.immediate h with eq|lt
    · exact False.elim (ne (e.symm.trans eq))
    · rwa [e] at lt
  | more e sk _ ih =>
    rcases O.immediate h with eq|lt
    · exact False.elim (markD cb (sk z (eq.symm.trans e)) cz)
    · rw [e] at lt
      exact ih lt ne

theorem avoidC {b x y z : Int} (cb : C b) (cz : C z)
    (t : Tr L b x y) (h : Lt L O x z) (ne : y ≠ z) : Lt L O y z :=
  avoid L O cb cz t h (fun eq => ne (L.pos_inj eq))

def Aword (w b a c : Int) : Prop :=
  ∃ word ∈ archiveA,
    (has word "ru" = true → Tr L b (pair w) (Out w)) ∧
    (has word "rc" = true → Tr L b (pair w) c) ∧
    (has word "rw" = true → Tr L b (pair w) w) ∧
    (has word "ca" = true → Tr L b c a) ∧
    (has word "cw" = true → Tr L b c w) ∧
    (word = "u|wbcar" → Tr L b b c ∧ Tr L b c a) ∧
    (word = "wbucar" → Tr L b b (Out w) ∧ Tr L b (Out w) c ∧ Tr L b c a)

def B12word (w b v : Int) : Prop :=
  ∃ word ∈ archiveB12,
    (has word "rw" = true → Tr L b (pair w) w) ∧
    (has word "tv" = true → Tr L b (pair v) v) ∧
    (has word "ra" = true → Tr L b (pair w) (b-1)) ∧
    (has word "rc" = true → Tr L b (pair w) (b+1)) ∧
    (has word "vrfutwb" = true →
      Tr L b (pair w) (Out v) ∧ Tr L b (Out v) (Out w) ∧ Tr L b (pair v) w)

def NearBword (w b v : Int) : Prop :=
  ∃ word ∈ archiveB3,
    (has word "rw" = true → Tr L b (pair w) w) ∧
    (has word "ac" = true → Tr L b (pair v) (2*b-pair v)) ∧
    (has word "aw" = true → Tr L b (pair v) w) ∧
    (has word "rc" = true → Tr L b (pair w) (2*b-pair v))

structure Language (L : Line V) (S : Int → Prop) : Prop extends ResidualRules L S where
  source : ∀ {w}, S w → ∃ v, D v ∧ E L v (pair w)
  atA : ∀ {w b v}, S w → E L w b → E L v (pair w) →
    (v-b).natAbs = 1 → Aword L w b v (2*b-v)
  atB12 : ∀ {w b v}, S w → E L w b → E L v (pair w) →
    Far v b → B12word L w b v
  atB3 : ∀ {w b v}, S w → E L w b → E L v (pair w) →
    (v-b).natAbs = 2 → NearBword L w b v

theorem no_adjacent_center (sat : Saturated L S) {b x y : Int} (cb : C b)
    (sx : S x) (cy : C y) (adj : (x-y).natAbs = 1) (t : Tr L b x y) : False := by
  obtain ⟨z,cz,fz,ez⟩ := sat.fromS sx
  have eq := start_fixed L t ez cb cz
  have d := fz.2
  omega

theorem A_forced (sat : Saturated L S) {w b a c : Int}
    (cb : C b) (sw : S w) (sr : S (pair w)) (dc : D c)
    (data : Aword L w b a c) :
    (Tr L b b c ∨ (Tr L b b (Out w) ∧ Tr L b (Out w) c)) ∧ Tr L b c a := by
  obtain ⟨word,mem,ru,rc,rw,_,_,term1,term2⟩ := data
  have sel := (wordsA word mem).2
  simp only [Bool.or_eq_true,beq_iff_eq] at sel
  have pp := pair_laws (sat.inside sw)
  rcases sel with (((h|h)|h)|h)|h
  · have adj : (pair w - Out w).natAbs = 1 := by
      have := pp.2.2.1
      unfold Out
      omega
    exact False.elim (no_adjacent_center L sat cb sr pp.2.2.2 adj (ru h))
  · exact False.elim (cannot_start_S L sat cb sr dc (rc h))
  · exact False.elim (cannot_start_S L sat cb sr (sat.inside sw) (rw h))
  · exact ⟨Or.inl (term1 h).1,(term1 h).2⟩
  · obtain ⟨t,u,v⟩ := term2 h
    exact ⟨Or.inr ⟨t,u⟩,v⟩

theorem A_order (sat : Saturated L S) {w b a : Int}
    (cb : C b) (sw : S w) (sr : S (pair w))
    (ew : E L w b) (ea : E L a (pair w)) (near : (a-b).natAbs = 1)
    (data : Aword L w b a (2*b-a)) : Lt L O w (pair w) := by
  obtain ⟨bc,ca⟩ := A_forced L sat cb sw sr (nearD cb (x:=2*b-a) (by omega)) data
  have wb := before L O (Via.one (b:=b) ew)
  have ar := before L O (Via.one (b:=b) ea)
  have l : Lt L O b (2*b-a) := by
    rcases bc with t|⟨t,u⟩
    · exact before L O t
    · exact O.trans (before L O t) (before L O u)
  exact O.trans wb (O.trans l (O.trans (before L O ca) ar))

theorem A_avoid (sat : Saturated L S) {w b a z : Int}
    (cb : C b) (sw : S w) (sr : S (pair w))
    (ea : E L a (pair w)) (near : (a-b).natAbs = 1)
    (data : Aword L w b a (2*b-a))
    (cz : C z) (ne : Out w ≠ z) (lt : Lt L O b z) : Lt L O (pair w) z := by
  have dc := nearD cb (x:=2*b-a) (by omega)
  obtain ⟨bc,ca⟩ := A_forced L sat cb sw sr dc data
  have lc : Lt L O (2*b-a) z := by
    have cn : 2*b-a ≠ z := fun e => dc (e.symm ▸ cz)
    rcases bc with t|⟨t,u⟩
    · exact avoidC L O cb cz t lt cn
    · exact avoidC L O cb cz u (avoidC L O cb cz t lt ne) cn
  have an : a ≠ z := fun e => nearD cb near (e.symm ▸ cz)
  have rn : pair w ≠ z := fun e => sat.inside sr (e.symm ▸ cz)
  exact avoidC L O cb cz (Via.one ea) (avoidC L O cb cz ca lc an) rn

theorem B3_local (sat : Saturated L S) {b w v : Int}
    (cb : C b) (sw : S w) (_near : (v-b).natAbs = 2)
    (data : NearBword L w b v) :
    ¬ S (pair v) ∧ (S (pair w) → Tr L b (pair v) (2*b-pair v)) := by
  obtain ⟨word,mem,rw,ac,aw,rc⟩ := data
  have choice := wordsB3 word mem
  have no_rw : has word "rw" ≠ true := by
    intro e
    have no := mate_exclusion L sat cb (pair_laws (sat.inside sw)).1
    rw [(pair_laws (sat.inside sw)).2.1] at no
    exact no (rw e)
  have dc : D (2*b-pair v) := by
    unfold D C pair at *
    split <;> omega
  have use_ac : Tr L b (pair v) (2*b-pair v) →
      ¬ S (pair v) ∧ (S (pair w) → Tr L b (pair v) (2*b-pair v)) :=
    fun tr => ⟨fun sy => cannot_start_S L sat cb sy dc tr, fun _ => tr⟩
  simp only [Bool.or_eq_true,Bool.and_eq_true] at choice
  rcases choice with ((h|h)|⟨h,k⟩)|⟨h,_⟩
  · exact False.elim (no_rw h)
  · exact use_ac (ac h)
  · exact ⟨fun sy => cannot_start_S L sat cb sy (sat.inside sw) (aw h),
           fun sr => False.elim (cannot_start_S L sat cb sr dc (rc k))⟩
  · exact use_ac (ac h)

theorem tt (sat : Saturated L S) (lang : Language L S) {b w v : Int} (cb : C b)
    (sw : S w) (ew : E L w b) (ev : E L v (pair w)) (mv : marked v b) :
    ¬ S (pair v) := by
  have dv := markD cb mv
  by_cases h : (v-b).natAbs = 2
  · exact (B3_local L sat cb sw h (lang.atB3 sw ew ev h)).1
  have far : Far v b := ⟨mv, by unfold marked at mv; omega⟩
  intro sv
  rcases B12_options L (lang.far sw ew ev far) with t|t|t
  · exact cannot_start_S L sat cb sv (sat.inside sw) t
  · exact cannot_start_S L sat cb sv dv t
  · have pp := pair_laws dv
    have adj : (pair v - Out v).natAbs = 1 := by
      have := pp.2.2.1
      unfold Out
      omega
    exact no_adjacent_center L sat cb sv pp.2.2.2 adj t

theorem B12_forced (sat : Saturated L S) {b w v : Int}
    (cb : C b) (sw : S w) (sr : S (pair w)) (dv : D v)
    (data : B12word L w b v) :
    Tr L b (pair w) (Out v) ∧ Tr L b (Out v) (Out w) ∧ Tr L b (pair v) w := by
  obtain ⟨word,mem,rw,tv,ra,rc,long⟩ := data
  have sel := (wordsB12 word mem).2
  simp only [Bool.or_eq_true,Bool.and_eq_true] at sel
  rcases sel with (((h|h)|h)|⟨h,_⟩)|⟨h,_⟩
  · exact False.elim (cannot_start_S L sat cb sr (sat.inside sw) (rw h))
  · have no := mate_exclusion L sat cb (pair_laws dv).1
    rw [(pair_laws dv).2.1] at no
    exact False.elim (no (tv h))
  · exact long h
  · exact False.elim (cannot_start_S L sat cb sr (nearD cb (x:=b-1) (by omega)) (ra h))
  · exact False.elim (cannot_start_S L sat cb sr (nearD cb (x:=b+1) (by omega)) (rc h))

theorem B12_impossible (sat : Saturated L S) (lang : Language L S) (ord : Order L)
    {b w v : Int} (cb : C b) (sw : S w) (sr : S (pair w))
    (ew : E L w b) (ev : E L v (pair w)) (fv : Far v b) : False := by
  have dv := markD cb fv.1
  have dw := sat.inside sw
  obtain ⟨rf,fu,tw⟩ := B12_forced L sat cb sw sr dv (lang.atB12 sw ew ev fv)
  obtain ⟨h,ch,_,eh⟩ := sat.fromS sr
  have heq := start_fixed L rf eh cb ch
  subst h
  have eu := lang.edge sw ew ev fv.1
  obtain ⟨x,dx,ex⟩ := lang.source sr
  rcases lang.form sr eh dx ex with ax | bx
  · have diff : Out (pair w) ≠ Out w := by
      have pair2 := (pair_laws dw).2.1
      have dist := (pair_laws dw).2.2.1
      unfold Out
      rw [pair2]
      omega
    have lt := A_avoid L ord sat ch sr
      (show S (pair (pair w)) by rwa [(pair_laws dw).2.1]) ex ax
      (lang.atA sr eh ex ax) (pair_laws dw).2.2.2 diff (before L ord fu)
    rw [(pair_laws dw).2.1] at lt
    have ut := before L ord (Via.one (b:=b) eu)
    have uw := ord.trans ut (before L ord tw)
    exact ord.irr _ (ord.trans uw lt)
  · have n := tt L sat lang ch sr eh ex bx
    rw [(pair_laws dw).2.1] at ex
    rcases end_cut L tw ex with eq|⟨tx,_⟩
    · have eq' := L.pos_inj eq
      have dist := (pair_laws dv).2.2.1
      unfold marked Out at bx
      omega
    · exact n (end_in_pair L sat cb tx _ _ rfl rfl (pair_laws dv).1 dx)

/- Normalize only the arithmetic, by allowing both v=b-2 and v=b+2. -/
theorem near_positions {v b : Int} (cb : C b) (n : (v-b).natAbs = 2) :
    (pair v-b).natAbs = 1 ∧ (2*b-pair v-b).natAbs = 1 ∧
    (Out (pair v)-b).natAbs = 3 := by
  have dv : D v := by unfold D C at *; omega
  unfold Out
  rw [(pair_laws dv).2.1]
  unfold pair C at *
  split <;> omega

theorem companion_center {a b H : Int}
    (cb : C b) (ch : C H) (ne : H ≠ b) (near : (a-b).natAbs = 1)
    (form : (a-H).natAbs = 1 ∨ marked a H) :
    marked a H ∧ (H = Out a ∨ Far a H) := by
  unfold Far marked Out C pair at *
  split <;> omega

theorem second_distant {w b h : Int} (cb : C b) (fw : Far w b)
    (ch : C h) (fh : Far (pair w) h) :
    9 ≤ (h-b).natAbs ∧ 4 ≤ (pair w-b).natAbs := by
  unfold C Far marked pair at *
  split <;> omega

theorem near_last {a b W : Int} (cb : C b) (near : (a-b).natAbs = 1)
    (fw : Far W (Out a)) :
    ¬ marked (pair W) b ∧ (pair W = 2*b-a → Out W = b) := by
  unfold Far Out marked pair C at *
  split <;> split at fw <;> omega

theorem B3_general (sat : Saturated L S) (lang : Language L S)
    {w v b : Int} (cb : C b) (sw : S w) (sr : S (pair w))
    (ew : E L w b) (ev : E L v (pair w)) (n : (v-b).natAbs = 2) :
    E L b v := by
  have dv : D v := by unfold D C at *; omega
  obtain ⟨da,pa,_⟩ := pair_laws dv
  obtain ⟨near,nc,nf⟩ := near_positions cb n
  obtain ⟨nt,ac⟩ := B3_local L sat cb sw n (lang.atB3 sw ew ev n)
  have tr := ac sr
  obtain ⟨j,_,fw,ej⟩ := sat.fromS sw
  have jeq : j = b := L.pos_inj (ej.symm.trans ew)
  subst j
  obtain ⟨h,ch,fh,er⟩ := sat.fromS sr
  obtain ⟨nh,nr⟩ := second_distant cb fw ch fh
  obtain ⟨W,sW,ea⟩ := sat.fromT da nt
  obtain ⟨H,cH,fW,eW⟩ := sat.fromS sW
  have ne : H ≠ b := by
    intro eq
    subst H
    have same : W = w := L.pos_inj (L.s_inj (eW.trans ew.symm))
    subst W
    have eq' : pair v = v := L.pos_inj (L.s_inj (ea.trans ev.symm))
    omega
  obtain ⟨mk,alt⟩ := companion_center cb cH ne near (lang.form sW eW da ea)
  have neR : pair w ≠ W := by
    intro eq
    rw [← eq, (pair_laws (sat.inside sw)).2.1] at ea
    have clash := first_two L cb cb ea ew tr
    have dw := fw.2
    omega
  have nearH : H = Out (pair v) := by
    rcases alt with nearH | distant
    · exact nearH
    · have opts := B12_options L (lang.far sW eW ea distant)
      rw [pa] at opts
      have hne : h ≠ W := fun eq => sat.inside sW (eq ▸ ch)
      rcases opts with tw|tv|tf
      · exact False.elim ((first_two L cH ch ev er tw).elim neR hne)
      · have either := first_two L cH ch ev er tv
        omega
      · have either := first_two L cH ch ev er tf
        omega
  subst H
  obtain ⟨nm,last⟩ := near_last cb near fW
  have R1 : pair W = 2*b-pair v := (start L tr ea).elim id (fun h' => False.elim (nm h'.1))
  have e := lang.edge sW eW ea mk
  rw [last R1,pa] at e
  exact e

theorem SS_order (sat : Saturated L S) (lang : Language L S)
    {w : Int} (sw : S w) (sr : S (pair w)) : Lt L O w (pair w) := by
  obtain ⟨b,cb,_,ew⟩ := sat.fromS sw
  obtain ⟨v,dv,ev⟩ := lang.source sw
  rcases lang.form sw ew dv ev with a|m
  · exact A_order L O sat cb sw sr ew ev a (lang.atA sw ew ev a)
  · by_cases n : (v-b).natAbs = 2
    · have bv := B3_general L sat lang cb sw sr ew ev n
      exact O.trans (O.step (L.pos w) |> (fun h => ew ▸ h))
        (O.trans (before L O (Via.one (b:=b) bv)) (before L O (Via.one (b:=b) ev)))
    · have far : Far v b := ⟨m, by unfold marked at m; omega⟩
      exact False.elim (B12_impossible L sat lang O cb sw sr ew ev far)

theorem no_SS (sat : Saturated L S) (lang : Language L S)
    (ord : Order L) {w : Int} (sw : S w) : ¬ S (pair w) := by
  intro sr
  have h1 := SS_order L ord sat lang sw sr
  have h2 := SS_order L ord sat lang sr
    (show S (pair (pair w)) by rwa [(pair_laws (sat.inside sw)).2.1])
  rw [(pair_laws (sat.inside sw)).2.1] at h2
  exact ord.irr _ (ord.trans h1 h2)

#print axioms A_order
#print axioms tt
#print axioms B12_impossible
#print axioms B3_general
#print axioms no_SS

theorem end_in_T (sat : Saturated L S) (lang : Language L S) (ord : Order L)
    {b : Int} {u v : V} (walk : Via L.pos L.s b u v) :
    ∀ x y, u = L.pos x → v = L.pos y → D x → ¬ S x → D y ∧ ¬ S y := by
  induction walk with
  | one e =>
    intro x y hx hy dx nx
    obtain ⟨w,sw,ew⟩ := sat.fromT dx nx
    rw [hx,hy] at e
    have eq := L.pos_inj (e.symm.trans ew)
    rw [eq]
    exact ⟨(pair_laws (sat.inside sw)).1,no_SS L sat lang ord sw⟩
  | @more u v z e _ _ ih =>
    intro x y hx hy dx nx
    obtain ⟨w,sw,ew⟩ := sat.fromT dx nx
    rw [hx] at e
    exact ih (pair w) y (e.symm.trans ew) hy (pair_laws (sat.inside sw)).1
      (no_SS L sat lang ord sw)

end Residual
end PancakeAudit
