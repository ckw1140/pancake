/- Independent interface check. Pass from the named coordinates and all
   consecutive P-list transitions to the predicates in Residual and Facing.
   List bars impose no transitions. The geometric argument is still needed
   to show that a failed finite program supplies such a word. -/
import Facing
import AfterSaturation
import Records
set_option autoImplicit false
set_option maxHeartbeats 5000000
set_option maxRecDepth 4000
namespace PancakeAudit.Residual.Bridge
variable {V : Type} (L : Line V)

def Realizes (center : Int) (names : Char → V) (word : String) : Prop :=
  ∀ x y : Char, x ≠ '|' → y ≠ '|' →
    has word (String.mk [x,y]) = true → Via L.pos L.s center (names x) (names y)

def namA (w b a : Int) : Char → V
  | 'w' => L.pos w
  | 'b' => L.pos b
  | 'r' => L.pos (pair w)
  | 'u' => L.pos (Out w)
  | 'a' => L.pos a
  | 'c' => L.pos (2*b-a)
  | _ => L.pos 0

def nam12 (w b v : Int) : Char → V
  | 'w' => L.pos w
  | 'b' => L.pos b
  | 'r' => L.pos (pair w)
  | 'u' => L.pos (Out w)
  | 'a' => L.pos (b-1)
  | 'c' => L.pos (b+1)
  | 'v' => L.pos v
  | 't' => L.pos (pair v)
  | 'f' => L.pos (Out v)
  | _ => L.pos 0

def nam3 (w b v : Int) : Char → V
  | 'w' => L.pos w
  | 'b' => L.pos b
  | 'r' => L.pos (pair w)
  | 'u' => L.pos (Out w)
  | 'a' => L.pos (pair v)
  | 'c' => L.pos (2*b-pair v)
  | 'v' => L.pos v
  | _ => L.pos 0

def namF (d e : V) : Char → V
  | 'x' => L.pos (-2)
  | 'a' => L.pos (-1)
  | 'b' => L.pos 0
  | 'c' => L.pos 1
  | 'y' => L.pos 2
  | 'd' => d
  | 'e' => e
  | _ => L.pos 0

theorem bridgeA {w b a : Int} {word : String} (mem : word ∈ archiveA)
    (m : Realizes L b (namA L w b a) word) : Aword L w b a (2*b-a) := by
  refine ⟨word,mem,m 'r' 'u' (by decide) (by decide),
    m 'r' 'c' (by decide) (by decide),
    m 'r' 'w' (by decide) (by decide),
    m 'c' 'a' (by decide) (by decide),
    m 'c' 'w' (by decide) (by decide),?_,?_⟩
  · intro eq
    subst word
    exact ⟨m 'b' 'c' (by decide) (by decide) (by decide),
    m 'c' 'a' (by decide) (by decide) (by decide)⟩
  · intro eq
    subst word
    exact ⟨m 'b' 'u' (by decide) (by decide) (by decide),
    m 'u' 'c' (by decide) (by decide) (by decide),
    m 'c' 'a' (by decide) (by decide) (by decide)⟩

theorem bridge3 {w b v : Int} {word : String} (mem : word ∈ archiveB3)
    (m : Realizes L b (nam3 L w b v) word) : NearBword L w b v :=
  ⟨word,mem,m 'r' 'w' (by decide) (by decide),
    m 'a' 'c' (by decide) (by decide),
    m 'a' 'w' (by decide) (by decide),
    m 'r' 'c' (by decide) (by decide)⟩

theorem bridge3zero {w : Int} {word : String} (mem : word ∈ archiveB3)
    (m : Realizes L 0 (nam3 L w 0 (-2)) word) : B3word L w :=
  bridge3 L mem m

private theorem sub12 : ∀ z ∈ archiveB12,
    has z "vrfutwb" = true → has z "rf" = true ∧ has z "fu" = true ∧ has z "tw" = true := by
  decide

theorem bridge12 {w b v : Int} {word : String} (mem : word ∈ archiveB12)
    (m : Realizes L b (nam12 L w b v) word) :
    B12word L w b v ∧ B12tail L w b v := by
  refine ⟨⟨word,mem,m 'r' 'w' (by decide) (by decide),
    m 't' 'v' (by decide) (by decide),
    m 'r' 'a' (by decide) (by decide),
    m 'r' 'c' (by decide) (by decide),?_⟩,
    ⟨word,mem,m 't' 'w' (by decide) (by decide),
    m 't' 'v' (by decide) (by decide),
    m 't' 'f' (by decide) (by decide)⟩⟩
  intro h
  obtain ⟨rf,fu,tw⟩ := sub12 word mem h
  exact ⟨m 'r' 'f' (by decide) (by decide) rf, m 'f' 'u' (by decide) (by decide) fu, m 't' 'w' (by decide) (by decide) tw⟩


def reflect : Line V where
  pos := fun i => L.pos (-i)
  s := L.s
  pos_inj := by
    intro i j eq
    have : -i = -j := L.pos_inj eq
    omega
  s_inj := L.s_inj

theorem reflectVia {x y : V} (v : Via L.pos L.s 0 x y) :
    Via (reflect L).pos (reflect L).s 0 x y := by
  induction v with
  | one e => exact Via.one e
  | more e sk _ ih =>
    refine Via.more e ?_ ih
    intro i hi
    have m := sk (-i) hi
    unfold marked at *
    omega

private theorem optionsF : ∀ z ∈ archiveF,
    has z "cy" = true ∨ has z "ax" = true ∨
    (has z "cd" = true ∧ has z "be" = true ∧ has z "ey" = true) ∨
    (has z "ad" = true ∧ has z "be" = true ∧ has z "ex" = true) := by
  decide

theorem bridgeF {d e : V} {word : String} (mem : word ∈ archiveF)
    (m : Realizes L 0 (namF L d e) word) :
    NormalizedF L d e ∨ NormalizedF (reflect L) d e := by
  rcases optionsF word mem with cy | ax | ⟨cd,be,ey⟩ | ⟨ad,be,ex⟩
  · exact Or.inl (Or.inl (m 'c' 'y' (by decide) (by decide) cy))
  · exact Or.inr (Or.inl (reflectVia L (m 'a' 'x' (by decide) (by decide) ax)))
  · exact Or.inl (Or.inr ⟨m 'c' 'd' (by decide) (by decide) cd,
      m 'b' 'e' (by decide) (by decide) be,
      m 'e' 'y' (by decide) (by decide) ey⟩)
  · exact Or.inr (Or.inr ⟨reflectVia L (m 'a' 'd' (by decide) (by decide) ad),
      reflectVia L (m 'b' 'e' (by decide) (by decide) be),
      reflectVia L (m 'e' 'x' (by decide) (by decide) ex)⟩)

#print axioms bridgeF

/- A single concrete failure has its actual P edges, its distances, and
   one archived word with all consecutive-letter paths. No role-specific
   exclusion, impossibility or already-filtered word is assumed. -/
def Failure (w b v : Int) : Prop :=
  ((v-b).natAbs = 1 ∧ ∃ z ∈ archiveA, Realizes L b (namA L w b v) z) ∨
  (E L (Out w) (pair v) ∧
    (((v-b).natAbs = 2 ∧ ∃ z ∈ archiveB3, Realizes L b (nam3 L w b v) z) ∨
     (Far v b ∧ ∃ z ∈ archiveB12, Realizes L b (nam12 L w b v) z)))

structure FailedLine (S : Int → Prop) : Prop where
  centers : ∀ {w}, S w → ∃ b v, C b ∧ Far w b ∧ E L w b ∧ D v ∧ E L v (pair w) ∧ Failure L w b v
  cover : ∀ {v}, D v → ¬ S v → ∃ w, S w ∧ E L v (pair w)

variable {S : Int → Prop}

theorem asSaturated (p : FailedLine L S) : Saturated L S where
  inside := by
    intro w sw
    obtain ⟨b,_,cb,fw,_⟩ := p.centers sw
    exact markD cb fw.1
  fromS := by
    intro w sw
    obtain ⟨b,_,cb,fw,ew,_⟩ := p.centers sw
    exact ⟨b,cb,fw,ew⟩
  fromT := p.cover

private theorem atGiven (p : FailedLine L S) {w b v : Int} (sw : S w)
    (ew : E L w b) (ev : E L v (pair w)) : Failure L w b v := by
  obtain ⟨k,x,_,_,ek,_,ex,fail⟩ := p.centers sw
  have b' : k = b := L.pos_inj (ek.symm.trans ew)
  have v' : x = v := L.pos_inj (L.s_inj (ex.trans ev.symm))
  subst k x
  exact fail

private theorem getFar {w b v : Int} (t : Failure L w b v) (f : Far v b) :
    ∃ z ∈ archiveB12, Realizes L b (nam12 L w b v) z := by
  have dist := f.2
  rcases t with ⟨n,_⟩|⟨_,(⟨n,_⟩|⟨_,x⟩)⟩
  · omega
  · omega
  · exact x

theorem asLanguage (p : FailedLine L S) : Language L S where
  form := by
    intro w b v sw ew _ ev
    rcases atGiven L p sw ew ev with ⟨n,_⟩|⟨_,(⟨n,_⟩|⟨f,_⟩)⟩
    · exact Or.inl n
    · exact Or.inr (by unfold marked; rw [n])
    · exact Or.inr f.1
  edge := by
    intro w b v sw ew ev m
    rcases atGiven L p sw ew ev with ⟨n,_⟩|⟨e,_⟩
    · unfold marked at m
      omega
    · exact e
  far := by
    intro w b v sw ew ev f
    obtain ⟨_,mem,real⟩ := getFar L (atGiven L p sw ew ev) f
    exact (bridge12 L mem real).2
  source := by
    intro w sw
    obtain ⟨_,v,_,_,_,dv,ev,_⟩ := p.centers sw
    exact ⟨v,dv,ev⟩
  atA := by
    intro w b v sw ew ev n
    rcases atGiven L p sw ew ev with ⟨_,_,mem,real⟩|⟨_,(⟨n2,_⟩|⟨f,_⟩)⟩
    · exact bridgeA L mem real
    · omega
    · have := f.2
      omega
  atB12 := by
    intro w b v sw ew ev f
    obtain ⟨_,mem,real⟩ := getFar L (atGiven L p sw ew ev) f
    exact (bridge12 L mem real).1
  atB3 := by
    intro w b v sw ew ev n
    rcases atGiven L p sw ew ev with ⟨a,_⟩|⟨_,(⟨_,_,mem,real⟩|⟨f,_⟩)⟩
    · omega
    · exact bridge3 L mem real
    · have := f.2
      omega

/- On the event without facing centers, every center has a recorded w.
   Positive reachability is a strict order because P has no cycles. -/
theorem noFailedLine (p : FailedLine L S)
    (onto : ∀ b, C b → ∃ w, S w ∧ E L w b)
    (acyclic : ∀ x, ¬ Ahead L.s x x) : False :=
  after_saturation L (asSaturated L p) (asLanguage L p) (reachabilityOrder L acyclic) onto

open Records Stationary in
theorem noRecordedFailures {F : Int → Prop} {r : Slot → Int}
    (u : Recorded L F r) (sat : ∀ i, full (fun s => slotOf (r s)) i)
    (nf : ∀ i, ¬ F i) (far : ∀ i, Far (r (i,false)) (3*i))
    (bad : ∀ i, Failure L (r (i,false)) (3*i) (r (i,true)))
    (acyclic : ∀ x, ¬ Ahead L.s x x) : False := by
  let S : Int → Prop := fun x => ∃ i, r (i,false) = x
  have p : FailedLine L S := by
    constructor
    · rintro w ⟨i,rfl⟩
      obtain ⟨ew,ev⟩ := u.other i (nf i)
      exact ⟨3*i,r (i,true),by unfold C; omega,far i,ew,u.inside _,ev,bad i⟩
    · exact (roles_after_F u sat nf far).fromT
  refine noFailedLine L p ?_ acyclic
  intro b cb
  refine ⟨r (b/3,false),⟨b/3,rfl⟩,?_⟩
  have h := (u.other (b/3) (nf _)).1
  rwa [show 3*(b/3) = b by unfold C at cb; omega] at h

#print axioms noRecordedFailures

theorem asSecondary {k v : Int} (ev : E L v 2) (f : Failure L 1 k v) :
    Secondary L k := by
  rcases f with ⟨n,_,mem,m⟩ | ⟨e, (⟨n,_⟩|⟨far,z,mem,m⟩)⟩
  · exact Or.inl ⟨v,n,bridgeA L mem m⟩
  · exact Or.inr (Or.inr ⟨v,n,ev,e⟩)
  · exact Or.inr (Or.inl ⟨v,far,z,mem,
      m 'r' 'w' (by decide) (by decide),m 'r' 'f' (by decide) (by decide),
      m 'r' 'a' (by decide) (by decide),m 'r' 'c' (by decide) (by decide)⟩)

#print axioms asLanguage
#print axioms noFailedLine
#print axioms asSecondary

/- The three concrete ways in which the position 1 can have been recorded
   in the presence of an F center at 0. In the last case h is nonfacing,
   so h is different from zero. -/
def RecordedOne : Prop :=
  (∃ h, C h ∧ ((1 = h-2 ∧ E L 1 (h+1)) ∨ (1 = h+2 ∧ E L 1 (h-1)))) ∨
  (∃ k v, C k ∧ Far 1 k ∧ E L 1 k ∧ E L v (pair 1) ∧ Failure L 1 k v) ∨
  (∃ h w, C h ∧ h ≠ 0 ∧ Far w h ∧ E L w h ∧ E L 1 (pair w) ∧ Failure L w h 1)

theorem asRole (p : RecordedOne L) : Role L := by
  rcases p with ⟨h,ch,(⟨e,f⟩|⟨e,f⟩)⟩|⟨k,v,ck,far,ew,ev,bad⟩|⟨h,w,ch,ne,far,_,_,bad⟩
  · have d : h+1 = 4 := by omega
    rw [d] at f
    exact Or.inl f
  · unfold C at ch
    omega
  · exact Or.inr (Or.inl ⟨k,ck,far,ew,asSecondary L ev bad⟩)
  · refine Or.inr (Or.inr ⟨h,ch,ne,?_⟩)
    rcases bad with ⟨n,_⟩|⟨e,_⟩
    · exact Or.inl n
    · exact Or.inr ⟨w,markD ch far.1,e⟩

/- An outside partner need not be placed in principal coordinates. -/
def Partners (d e : V) : Prop :=
  ((∀ i, d ≠ L.pos i) ∧ (∀ j, e ≠ L.pos j)) ∨
  ∃ i, C i ∧ i ≠ 0 ∧ d = L.pos i ∧ e = L.pos (if 0 < i then i+1 else i-1)

theorem reflectPartners {d e : V} (p : Partners L d e) : Partners (reflect L) d e := by
  rcases p with ⟨hd,he⟩|⟨i,ci,ni,di,ei⟩
  · exact Or.inl ⟨fun j => hd (-j), fun j => he (-j)⟩
  · unfold C at ci
    refine Or.inr ⟨-i,by unfold C; omega, by omega, ?_, ?_⟩
    · change d = L.pos (- -i)
      simpa using di
    · change e = L.pos (-(if 0 < -i then -i+1 else -i-1))
      rw [ei]
      exact congrArg L.pos (by split <;> split <;> omega)

private theorem applyFacing {d e : V} (p : Partners L d e)
    (d0 : L.s d = L.pos 0) (ya : E L 2 (-1))
    (r : RecordedOne L) (f : NormalizedF L d e) : False := by
  apply no_facing L d0 ya _ _ _ (asRole L r) f
  · intro j dj
    rcases p with ⟨hd,_⟩ | ⟨i,ci,_,di,_⟩
    · exact False.elim (hd j dj)
    · rw [← L.pos_inj (di.symm.trans dj)]
      exact ci
  · intro j ej
    rcases p with ⟨_,he⟩ | ⟨i,ci,ni,_,ei⟩
    · exact False.elim (he j ej)
    · rw [← L.pos_inj (ei.symm.trans ej)]
      unfold D C at *
      split <;> omega
  · intro j dj dist
    rcases p with ⟨hd,_⟩ | ⟨i,_,_,di,ei⟩
    · exact False.elim (hd j dj)
    · have h : i = j := L.pos_inj (di.symm.trans dj)
      subst i
      rwa [if_pos (by omega)] at ei

theorem impossibleF {d e : V} (p : Partners L d e)
    (d0 : L.s d = L.pos 0) (xc : E L (-2) 1) (ya : E L 2 (-1))
    (right : RecordedOne L) (left : RecordedOne (reflect L))
    {word : String} (mem : word ∈ archiveF) (f : Realizes L 0 (namF L d e) word) : False := by
  rcases bridgeF L mem f with h|h
  · exact applyFacing L p d0 ya right h
  · exact applyFacing (reflect L) (reflectPartners L p) d0 xc left h

#print axioms asRole
#print axioms impossibleF
end PancakeAudit.Residual.Bridge
