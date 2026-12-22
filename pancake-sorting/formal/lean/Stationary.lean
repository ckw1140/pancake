/-
§5. Saturation without a finite expected displacement. There are two
tickets at each integer block. They are sent injectively to the two
slots per block. We explicitly use stationarity for bounded observables,
linearity, bounded convergence and the basic zero-deficit rule. These
are fields below, not a postulated mass-transport equality. The actual
probability space, measurability and the ticket map are external.
-/
import PancakeAudit
set_option autoImplicit false
set_option maxHeartbeats 4000000
namespace PancakeAudit.Stationary
variable {Ω W : Type}

abbrev Slot := Int × Bool
abbrev Map := Slot → Slot

def traffic (d : Map) (i j : Int) : Nat :=
  (if (d (i,false)).1 = j then 1 else 0) +
  (if (d (i,true)).1 = j then 1 else 0)
def toSlot (d : Map) (i : Int) (t : Slot) : Nat :=
  (if d (i,false) = t then 1 else 0) +
  (if d (i,true) = t then 1 else 0)
def hits (d : Map) (is : List Int) (t : Slot) :=
  ∃ i ∈ is, ∃ b, d (i,b) = t
def full (d : Map) (j : Int) : Prop :=
  ∀ b : Bool, ∃ s, d s = (j,b)
noncomputable def cap (d : Map) (j : Int) : Nat := by
  classical
  exact if full d j then 2 else 1

theorem decompose (d : Map) (i j : Int) :
    traffic d i j = toSlot d i (j,false) + toSlot d i (j,true) := by
  unfold traffic toSlot
  cases d (i,false) with
  | mk a b =>
    cases d (i,true) with
    | mk c e =>
      cases b <;> cases e <;> simp <;> omega

theorem one (d : Map) (inj : Inj d) (t : Slot) (is : List Int) (nd : is.Nodup) :
    (is.map (fun i => toSlot d i t)).sum ≤ 1 ∧
    ((is.map (fun i => toSlot d i t)).sum ≠ 0 → hits d is t) := by
  induction is with
  | nil => simp
  | cons i is ih =>
    obtain ⟨fresh,tail⟩ := List.nodup_cons.mp nd
    obtain ⟨small,got⟩ := ih tail
    have kill : ∀ b, d (i,b) = t → (is.map (fun j => toSlot d j t)).sum = 0 := by
      intro b atHead
      apply Classical.byContradiction
      intro ne
      obtain ⟨j,mem,c,atTail⟩ := got ne
      have eq : i = j := congrArg Prod.fst (inj (atHead.trans atTail.symm))
      exact fresh (eq.symm ▸ mem)
    have distinct : d (i,false) ≠ t ∨ d (i,true) ≠ t := by
      by_cases h : d (i,false) = t
      · exact .inr (fun g => by have := inj (h.trans g.symm); simp at this)
      · exact .inl h
    rw [List.map_cons,List.sum_cons]
    by_cases h : d (i,false) = t
    · have ne := distinct.resolve_left (fun f => f h)
      rw [kill false h]
      exact ⟨by simp [toSlot,h,ne],fun _ => ⟨i,by simp,false,h⟩⟩
    by_cases g : d (i,true) = t
    · rw [kill true g]
      exact ⟨by simp [toSlot,h,g],fun _ => ⟨i,by simp,true,g⟩⟩
    rw [show toSlot d i t = 0 by simp [toSlot,h,g],Nat.zero_add]
    refine ⟨small,?_⟩
    intro ne
    obtain ⟨j,mem,c,e⟩ := got ne
    exact ⟨j,List.mem_cons_of_mem _ mem,c,e⟩

theorem arriving (d : Map) (inj : Inj d) (j : Int) (is : List Int) (nd : is.Nodup) :
    (is.map (fun i => traffic d i j)).sum ≤ cap d j := by
  have eq : (is.map (fun i => traffic d i j)).sum =
      (is.map (fun i => toSlot d i (j,false))).sum +
      (is.map (fun i => toSlot d i (j,true))).sum := by
    clear nd
    induction is with
    | nil => simp
    | cons i is ih =>
      simp only [List.map_cons,List.sum_cons,ih]
      rw [decompose]
      omega
  obtain ⟨h0,f⟩ := one d inj (j,false) is nd
  obtain ⟨h1,g⟩ := one d inj (j,true) is nd
  rw [eq]
  unfold cap
  split
  · omega
  · rename_i fail
    apply Classical.byContradiction
    intro no
    apply fail
    intro b
    cases b with
    | false =>
      obtain ⟨i,_,s,h⟩ := f (by omega)
      exact ⟨(i,s),h⟩
    | true =>
      obtain ⟨i,_,s,h⟩ := g (by omega)
      exact ⟨(i,s),h⟩

theorem once (k : Int) (is : List Int) (nd : is.Nodup) :
    (is.map (fun i => if k=i then 1 else 0 : Int → Nat)).sum =
      if k ∈ is then 1 else 0 := by
  induction is with
  | nil => simp
  | cons i is ih =>
    obtain ⟨fresh,tail⟩ := List.nodup_cons.mp nd
    rw [List.map_cons,List.sum_cons,ih tail]
    by_cases eq : k = i
    · subst k; simp [fresh]
    · simp [eq]

theorem leaving (d : Map) (i : Int) (js : List Int) (nd : js.Nodup) :
    (js.map (traffic d i)).sum ≤ 2 ∧
    ((∀ b, (d (i,b)).1 ∈ js) → (js.map (traffic d i)).sum = 2) := by
  have eq : (js.map (traffic d i)).sum =
       (js.map (fun j => if (d (i,false)).1=j then 1 else 0 : Int → Nat)).sum +
       (js.map (fun j => if (d (i,true)).1=j then 1 else 0 : Int → Nat)).sum := by
    clear nd
    induction js with
    | nil => simp
    | cons j js ih =>
      simp only [List.map_cons,List.sum_cons,ih]
      rw [traffic]
      omega
  rw [eq,once _ _ nd,once _ _ nd]
  refine ⟨by split <;> split <;> decide,?_⟩
  intro h
  simp [h]

def offsets (j : Int) (n : Nat) :=
  (List.range (2*n+1)).map (fun k : Nat => j + k - n)

theorem distinct (j : Int) (n : Nat) : (offsets j n).Nodup := by
  unfold offsets List.Nodup
  exact List.Pairwise.map _ (fun a b ne e => ne (by omega)) List.nodup_range

theorem appears (j k : Int) {n : Nat} (big : (k-j).natAbs ≤ n) : k ∈ offsets j n := by
  exact List.mem_map.mpr ⟨(k-j+n).toNat,List.mem_range.mpr (by omega),by omega⟩

#print axioms arriving
#print axioms leaving
end PancakeAudit.Stationary

namespace PancakeAudit.Stationary
variable {Ω W : Type} [Add W] [LE W]

/-- A bounded-observable interface. "meas" can be interpreted as
bounded and measurable. Values outside the domain are never used.
The bounded convergence field is restricted to an eventual constant
of two, with no rate uniform in the sample. -/
structure Law (Ω W : Type) [Add W] [LE W] where
  meas : (Ω → Nat) → Prop
  mean : (Ω → Nat) → W
  ae : (Ω → Prop) → Prop
  shift : Int → Ω → Ω
  unit0 : meas (fun _ => 0)
  add : ∀ f g, meas f → meas g → meas (fun x => f x + g x)
  lin : ∀ f g, meas f → meas g → mean (fun x => f x + g x) = mean f + mean g
  mono : ∀ f g, meas f → meas g → (∀ x, f x ≤ g x) → mean f ≤ mean g
  inv : ∀ k f, meas f → mean f = mean (fun x => f (shift k x))
  converge : ∀ (u : Nat → Ω → Nat) (v : W), (∀ n, meas (u n)) →
    (∀ n x, u n x ≤ 2) → (∀ x, ∃ N, ∀ n ≥ N, u n x = 2) →
    (∀ n, mean (u n) ≤ v) → mean (fun _ => 2) ≤ v
  at_max : ∀ f, meas f → (∀ x, f x ≤ 2) → mean (fun _ => 2) ≤ mean f →
    ae (fun x => f x = 2)
  simultaneous : ∀ (p : Int → Ω → Prop), (∀ i, ae (p i)) → ae (fun x => ∀ i, p i x)

structure Tickets (μ : Law Ω W) (d : Ω → Map) : Prop where
  injective : ∀ x, Inj (d x)
  observe : ∀ i j, μ.meas (fun x => traffic (d x) i j)
  capacity : ∀ j, μ.meas (fun x => cap (d x) j)
  equivariant : ∀ i j k x, traffic (d (μ.shift k x)) i j = traffic (d x) (i+k) (j+k)

def outgoing (d : Ω → Map) (i : Int) (js : List Int) (x : Ω) :=
  (js.map (traffic (d x) i)).sum
def arrivingFrom (d : Ω → Map) (i : Int) (js : List Int) (x : Ω) :=
  (js.map (fun j => traffic (d x) (2*i-j) i)).sum

variable {μ : Law Ω W} {d : Ω → Map}

/-- Finite displacement sums. Each term comes from one shift. -/
theorem finite_sums (t : Tickets μ d) (i : Int) (js : List Int) :
    μ.meas (outgoing d i js) ∧ μ.meas (arrivingFrom d i js) ∧
    μ.mean (outgoing d i js) = μ.mean (arrivingFrom d i js) := by
  induction js with
  | nil => exact ⟨μ.unit0,μ.unit0,rfl⟩
  | cons j js ih =>
    obtain ⟨m,n,e⟩ := ih
    have entry : μ.mean (fun x => traffic (d x) i j) =
                 μ.mean (fun x => traffic (d x) (2*i-j) i) := by
      rw [μ.inv (i-j) _ (t.observe i j)]
      simp only [t.equivariant,show i+(i-j)=2*i-j by omega,show j+(i-j)=i by omega]
    refine ⟨μ.add _ _ (t.observe i j) m,μ.add _ _ (t.observe _ _) n,?_⟩
    change μ.mean (fun x => traffic (d x) i j + outgoing d i js x) =
      μ.mean (fun x => traffic (d x) (2*i-j) i + arrivingFrom d i js x)
    rw [μ.lin _ _ (t.observe _ _) m,μ.lin _ _ (t.observe _ _) n,entry,e]

theorem two_earned (t : Tickets μ d) (i : Int) :
    μ.mean (fun _ => 2) ≤ μ.mean (fun x => cap (d x) i) := by
  refine μ.converge (fun n => outgoing d i (offsets i n)) _
    (fun n => (finite_sums t i _).1) ?_ ?_ ?_
  · exact fun n x => (leaving (d x) i _ (distinct i n)).1
  · intro x
    refine ⟨((d x (i,false)).1-i).natAbs + ((d x (i,true)).1-i).natAbs,?_⟩
    intro n hn
    apply (leaving (d x) i _ (distinct i n)).2
    intro b
    cases b <;> apply appears <;> omega
  · intro n
    obtain ⟨_,mi,eq⟩ := finite_sums t i (offsets i n)
    rw [eq]
    refine μ.mono _ _ mi (t.capacity i) ?_
    intro x
    have nd : ((offsets i n).map (fun j => 2*i-j)).Nodup :=
      List.Pairwise.map _ (fun a b ne e => ne (by omega)) (distinct i n)
    have h := arriving (d x) (t.injective x) i _ nd
    simpa only [arrivingFrom,List.map_map,Function.comp_def] using h

/-- Every slot in every block is hit almost surely. The displacement
to a ticket's destination need not have a finite first moment. -/
theorem saturation (t : Tickets μ d) :
    μ.ae (fun x => ∀ i, full (d x) i) := by
  apply μ.simultaneous (fun i x => full (d x) i)
  intro i
  have h := μ.at_max _ (t.capacity i) (by intro x; unfold cap; split <;> decide) (two_earned t i)
  have eq : (fun x => cap (d x) i = 2) = (fun x => full (d x) i) := by
    funext x
    apply propext
    unfold cap
    split <;> simp_all
  rwa [eq] at h

#print axioms finite_sums
#print axioms two_earned
#print axioms saturation
end PancakeAudit.Stationary
