/-
The signed-lifting and cost calculations used in the common-adjacency
argument. The signed plan bound and compatible initial assignments must
be established BEFORE using this lemma. No reorientation of an item is
available for free.
-/
import Std
set_option autoImplicit false
namespace PancakeAudit.Prefix

variable {α : Type}

/-- k prefix moves. An empty or length-one unsigned move may be dropped. -/
inductive Reach (turn : α → α) : Nat → List α → List α → Prop
  | done (x : List α) : Reach turn 0 x x
  | first {k : Nat} {u v y : List α} :
      Reach turn k (u.reverse.map turn ++ v) y → Reach turn (k+1) (u ++ v) y

/-- The order of the blocks and the orientation inside every block both flip. -/
theorem flatten_move (u : List (List α)) :
    (u.reverse.map List.reverse).flatten = u.flatten.reverse := by
  induction u with
  | nil => rfl
  | cons h t ih =>
    simp only [List.reverse_cons,List.map_append,List.flatten_append,List.flatten_cons,
      List.reverse_append,ih,List.map_cons,List.map_nil,List.flatten_nil,List.append_nil]

theorem signed_lift {x y : List (List α)} {k : Nat}
    (p : Reach List.reverse k x y) : Reach id k x.flatten y.flatten := by
  induction p with
  | done x => exact Reach.done x.flatten
  | @first k u v y _ ih =>
    rw [List.flatten_append,flatten_move] at ih
    rw [List.flatten_append]
    apply Reach.first
    simpa only [List.map_id_fun] using ih

/-- Accounting uses three times the edge count. In a collection of
    complete gaps, one long gap gains one third and a short one loses it. -/
theorem gap_gain (long ordinary short : Int) :
    3 * (3*long + 2*ordinary + short) -
    2 * (4*long + 3*ordinary + 2*short) = long - short := by omega

/-- Deleting a common pair decreases the item count and edge count
    by exactly one. This estimates the physical reversal count using
    the signed plan estimate. Costs here use integer upper bounds. -/
theorem common_gain (n m edges loss overhead flips : Int)
    (base : 2*n - loss ≤ 3*edges)
    (bound : flips ≤ 2*(n-m) - (edges-m) + overhead) :
    3*flips ≤ 4*n - 3*m + loss + 3*overhead := by omega

/-- Conditional transfer accounting. gain and loss are in third-edge units. -/
theorem phase_gain (n edges gain loss overhead flips : Int)
    (base : 2*n + gain - loss ≤ 3*edges)
    (bound : flips ≤ 2*n - edges + overhead) :
    3*flips ≤ 4*n - gain + loss + 3*overhead := by omega

/-- Assembly of the conservative error constant from the estimates
    under the stated cost assumptions. q can be a rounded-up n/b.
    Counts for pieces/blocks before union are combined across both sides. -/
theorem accounting (n h parts q pieces common blocks discarded change d : Int)
    (prep : pieces ≤ 2*parts + 2*q)
    (miss : h - common ≤ 4*parts + q)
    (block : blocks ≤ 4*q + 2*(h - parts - common))
    (waste : discarded ≤ 2*q)
    (last : change ≤ h - common + blocks + discarded)
    (cost : d ≤ n+h + 3*pieces + 2*q + 3*change) :
    d ≤ n+h + 36*parts + 35*q := by omega

#print axioms signed_lift
#print axioms gap_gain
#print axioms common_gain
#print axioms phase_gain
#print axioms accounting
end PancakeAudit.Prefix
