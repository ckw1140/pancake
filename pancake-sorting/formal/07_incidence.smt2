; One P-line identifier per residue representative on a fixed Q-line.
; Equal P-line identifiers imply equal residues by the two-step invariant.
(set-logic QF_LIA)
(declare-const l0 Int)
(declare-const l1 Int)
(declare-const l2 Int)
(declare-const u Int)
(declare-const v Int)
(assert (=> (= l0 l1) (= 0 1)))
(assert (=> (= l1 l2) (= 1 2)))
(assert (=> (= l0 l2) (= 0 2)))
(check-sat)
; The negation of "no two lines cover all representatives".
(assert (and (or (= l0 u) (= l0 v)) (or (= l1 u) (= l1 v))
             (or (= l2 u) (= l2 v))))
(check-sat)
(exit)
