; The abstract letters W,C,U denote next letters w,c,u.
; END is a list boundary, and V is the letter v.
; Each disjunct is (next r, next a) from one failed B3 family.
; verification/check.py matches these comments and values to the enumeration.
(set-logic QF_LIA)
(define-fun END () Int 0)
(define-fun W () Int 1)
(define-fun C () Int 2)
(define-fun U () Int 3)
(define-fun V () Int 4)
(declare-const nr Int)
(declare-const na Int)
(declare-const aInS Bool)
(declare-const rInS Bool)
(define-fun pair ((x Int) (y Int)) Bool (and (= nr x) (= na y)))
(assert (or
  (pair U C)     ; wbvruac
  (pair W C)     ; vrwbuac
  (pair C W)     ; uawbvrc
  (pair W V)     ; uavrwbc
  (pair W C)     ; uacvrwb
  (pair END C)   ; uac|wbvr
  (pair W C)     ; uac|vrwb
  (pair END C)   ; uac|vr|wb
  (pair W END)   ; vrwbcua
  (pair W END)   ; cua|vrwb
  (pair W END)   ; ua|vrwbc
  (pair W END)   ; c|vrwbua
  (pair W V)     ; c|uavrwb
  (pair W END)   ; c|ua|vrwb
))
; r cannot trace to its mate. From S the next listed letter cannot be
; in D. In this local alphabet u is the only possible C-center after a.
(assert (distinct nr W))
(assert (=> aInS (or (= na END) (= na U))))
; If r is in S, c lies in D and u is a common neighbor of r.
(assert (=> rInS (and (distinct nr C) (distinct nr U))))
(check-sat)
(assert (not (and (not aInS) (or (= na C) (= na W))
                  (=> rInS (and (= nr END) (= na C))))))
(check-sat)
(exit)
