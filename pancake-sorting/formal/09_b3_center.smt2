; Lemma on S,S pairs, B3 normalized at b=0, v=-2, a=-1, c=1.
; H records a as v_H. The rejection of the distant case uses the
; actual P-successors and the failure archive, outside this arithmetic.
(set-logic QF_LIA)
(declare-const w Int)
(declare-const h Int)
(declare-const H Int)
(declare-const W Int)
(define-fun center ((b Int)) Bool (= (mod b 3) 0))
(define-fun J ((x Int)) Int (ite (= (mod x 3) 1) (+ x 1) (- x 1)))
(define-fun marked ((x Int) (b Int)) Bool
  (or (and (< x b) (= (mod (- b x) 3) 2))
      (and (> x b) (= (mod (- x b) 3) 2))))
(define-fun far ((x Int) (b Int)) Bool
  (and (marked x b) (or (<= x (- b 5)) (>= x (+ b 5)))))
(define-fun r () Int (J w))
(define-fun R () Int (J W))
; w and its mate r are in S. Their respective centers are 0 and h.
(assert (and (far w 0) (center h) (far r h)))
; W is the distant mark of H. Either a is adjacent to H or it is a mark.
(assert (and (center H) (not (= H 0)) (far W H)))
(assert (or (= (- 1) (- H 1)) (= (- 1) (+ H 1)) (marked (- 1) H)))
(check-sat)
(assert (not (and
  (marked (- 1) H) (<= H (- 3)) (or (= H (- 3)) (far (- 1) H))
  (not (= h (- 3))) (not (= r (- 1))) (not (= r (- 3)))
  (= (J (- 1)) (- 2)) (= (- (* 2 (J (- 1))) (- 1)) (- 3))
  (=> (= H (- 3))
      (and (not (marked R 0))
           (=> (= R 1) (and (= W 2) (= (- (* 2 R) W) 0))))))))
(check-sat)
(exit)
