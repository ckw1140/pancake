; Internal edge 0 -> b. The predecessor v of 1 is also internal here.
(set-logic QF_LIA)
(declare-const b Int)
(declare-const v Int)
(define-fun len () Int (ite (> v 1) (- v 1) (- 1 v)))
(assert (and (> b 0) (= (mod b 3) 2) (= (mod len 3) 2)))
; No ordinary unmarked partner outside the central endpoints.
; The central positions b-1 and b are included for completeness.
(define-fun marked () Bool
    (or (and (<= v (- b 2)) (= (mod (- b v) 3) 2))
        (and (>= v (+ b 2)) (= (mod (- v b) 3) 2))))
(assert (or marked (= v (- b 1)) (= v b) (= v (+ b 1))))
(check-sat)
(assert (not (and (> v 1) (= (mod v 3) 0) (<= len b)
                  (= (= len b) (= v (+ b 1))))))
(check-sat)
(exit)
