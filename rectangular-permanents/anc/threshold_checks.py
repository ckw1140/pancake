#!/usr/bin/env python3
"""Finite tests of the fixed-threshold 3-PARTITION reduction, Python 3.8+.

Run: python3 threshold_checks.py. All arithmetic is integral. We enumerate
input multisets and optimize over arbitrary pairs and t stars, independently
of the prefix theorem. A separate recursion checks exact triple partitions.
"""

from functools import lru_cache
from itertools import combinations, combinations_with_replacement
from math import prod


def root_ceiling(Q, t):
    """Smallest q with (1 + q/Q)**t >= 2."""
    lo, hi = 0, Q
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if (Q + mid)**t >= 2 * Q**t:
            hi = mid
        else:
            lo = mid
    return hi


def triples(a, B):
    if not a:
        return True
    for i, j in combinations(range(1, len(a)), 2):
        if a[0] + a[i] + a[j] == B:
            if triples(a[1:i] + a[i+1:j] + a[j+1:], B):
                return True
    return False


def optimum(a, t, q, D):
    """With r_i = q*a_i/D, return the optimum scaled by D**(len(a)+t).

    Ties favor more pairs, so a zero pair count excludes every paired optimum.
    """
    @lru_cache(None)
    def visit(rows, loads):
        if not rows:
            return prod(D + q * w for w in loads), 0
        x, rest = rows[0], rows[1:]
        best = (0, 0)
        for j, w in enumerate(loads):
            updated = loads[:j] + (w + x,) + loads[j+1:]
            p, count = visit(rest, tuple(sorted(updated)))
            best = max(best, (D * p, count))
        for j, y in enumerate(rest):
            p, count = visit(rest[:j] + rest[j+1:], loads)
            best = max(best, ((D*D + q*q*x*y) * p, count + 1))
        return best

    result = visit(a, (0,) * t)
    visit.cache_clear()
    return result


def check(t, B):
    Q = 16 * t**3 * B**2
    q = root_ceiling(Q, t)
    D = Q * B
    # Scale the balanced score, overshoot and integer-load gap by D**t.
    balanced = (D + q*B)**t
    excess = balanced - 2 * D**t
    gap = q*q * (D + q*B)**(t-2)
    if not (2*t*q > Q >= t*q and (Q + q - 1)**t < 2 * Q**t
            and 0 <= excess * Q < 3*t * D**t
            and 12 * t**3 * B**2 < Q
            and D**t < 4 * t**2 * B**2 * gap):
        raise AssertionError(("rounding or gap", t, B, q))

    yes = no = 0
    domain = range(B//4 + 1, (B+1)//2)
    for a in combinations_with_replacement(domain, 3*t):
        if sum(a) != t*B:
            continue
        possible = triples(a, B)
        value, pairs = optimum(a, t, q, D)
        scale = D**len(a)
        if pairs or (value >= 2 * D**t * scale) != possible:
            raise AssertionError(("threshold or pairing", t, B, a))
        if possible:
            if value != balanced * scale:
                raise AssertionError(("YES score", t, B, a))
            yes += 1
        else:
            if value > (balanced - gap) * scale:
                raise AssertionError(("NO bound", t, B, a))
            no += 1
    return yes, no


if __name__ == "__main__":
    for t in (2, 3):
        counts = [check(t, B) for B in range(3, 25)]
        yes, no = map(sum, zip(*counts))
        if not (yes and no):
            raise AssertionError("Both outcomes must occur")
        print(f"PASS: t={t}, 3 <= B <= 24, {yes} YES and {no} NO instances")
