; Transition invariant for an arbitrary walk on two alternating lines.
; On A a point of residue x has predecessor (B,alpha x).
; On B a point of residue y has predecessor (A,beta y).
; A transition can run either forward or backward on either line.
(set-logic QF_LIA)
(declare-const a0 Int)
(declare-const a1 Int)
(declare-const a2 Int)
(declare-const b0 Int)
(declare-const b1 Int)
(declare-const b2 Int)
(define-fun phase ((r Int)) Bool (and (<= 0 r) (< r 3)))
(define-fun perm ((i Int) (j Int) (k Int)) Bool
  (and (phase i) (phase j) (phase k) (distinct i j k)))
(define-fun alpha ((i Int)) Int (ite (= i 0) a0 (ite (= i 1) a1 a2)))
(define-fun beta ((i Int)) Int (ite (= i 0) b0 (ite (= i 1) b1 b2)))
(assert (and (perm a0 a1 a2) (perm b0 b1 b2)
             (= (beta a0) 0) (= (beta a1) 1) (= (beta a2) 2)))
(declare-const start Int)
(declare-const x Int)
(declare-const y Int)
(declare-const onA Bool)
(declare-const nextA Bool)
(define-fun inv ((line Bool) (r Int)) Bool
  (= r (ite line start (alpha start))))
(define-fun step ((line Bool) (r Int) (newLine Bool) (s Int)) Bool
  (and (distinct line newLine)
       (or (= s (ite line (alpha r) (beta r)))
           (= r (ite newLine (alpha s) (beta s))))))
(assert (and (phase start) (phase x) (phase y)))
(assert (and (inv onA x) (step onA x nextA y)))
(check-sat)
; Initialization, preservation, and the readout on returning to A.
(assert (not (and (inv true start)
                  (inv nextA y)
                  (=> nextA (= y start)))))
(check-sat)
(exit)
