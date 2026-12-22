#!/usr/bin/env python3
"""Exhaustive finite checks for the rectangular weighted SDR maximum.

Run with Python 3.8+ and no dependencies. Each row offers two distinct
subsets of size k_i with weights 1 and x_i. The universe has sum(k_i) + t
atoms. Score a layout by summing the product of weights over all choices
of one subset per row that are pairwise disjoint. For k_i = 1 this is
the rectangular permanent. Zero-weight alternatives are allowed.

The grid is x_i in {0, 1/4, 1/2, 3/4, 1}. All scores below are multiplied
by 4**n to use exact integer arithmetic. The search does not assume any
tree or cycle structure. Finite tests are not a proof.
"""

from functools import lru_cache
from itertools import combinations, combinations_with_replacement, product
from math import prod


Q = 4


def predicted(weights, t):
    """Sorted adjacent pairs on a prefix and up to t bins on the suffix."""
    a = sorted(weights, reverse=True)
    n = len(a)
    if t == 0:
        pairs = (Q * Q + a[i - 1] * a[i] for i in range(1, n, 2))
        return prod(pairs) * Q ** (n % 2)

    best, prefix = 0, 1
    for p in range(0, n + 1, 2):
        if p:
            prefix *= Q * Q + a[p - 2] * a[p - 1]
        for assignment in product(range(t), repeat=n - p):
            sums = [0] * t
            for row, b in enumerate(assignment, p):
                sums[b] += a[row]
            # Each bin contributes 1 + sum(x_i). Keep a common denominator
            # Q**t until the end and scale all n-p suffix rows by Q.
            best = max(best, prefix * Q ** (n - p) * prod(Q + s for s in sums))
    result, remainder = divmod(best, Q ** t)
    if remainder:
        raise ArithmeticError("The scaled score must be an integer")
    return result


@lru_cache(None)
def next_sets(used, size):
    """All ways to add a set, identifying layouts up to atom relabeling.

    Existing atoms are 0,...,used-1. Label any newly introduced atoms
    consecutively in order of first occurrence. All new atoms introduced
    together can be renamed arbitrarily within the set.
    """
    options = []
    for old_count in range(min(size, used) + 1):
        total = used + size - old_count
        new_mask = (1 << total) - (1 << used)
        for old in combinations(range(used), old_count):
            mask = new_mask | sum(1 << x for x in old)
            options.append((mask, total))
    return options


def enumerate_layouts(sizes):
    """Group feasible choice patterns by the minimum required surplus."""
    n = len(sizes)
    required = sum(sizes)
    patterns = [set() for _ in range(n + 1)]

    def visit(i, used, partial):
        # Each entry stores a mask of second options and the covered atoms.
        if i == n:
            patterns[used - required].add(tuple(m for m, _ in partial))
            return
        for first, count in next_sets(used, sizes[i]):
            for second, total in next_sets(count, sizes[i]):
                if first == second or total > required + n:
                    continue
                extended = []
                for mask, occupied in partial:
                    if not occupied & first:
                        extended.append((mask, occupied | first))
                    if not occupied & second:
                        extended.append((mask | (1 << i), occupied | second))
                if extended:
                    visit(i + 1, total, extended)

    visit(0, 0, [(0, 0)])
    return patterns


def check(sizes):
    n = len(sizes)
    patterns = enumerate_layouts(sizes)
    grid = range(Q + 1)
    # Weight permutations are redundant only between equal-size rows.
    vectors = (combinations_with_replacement(grid, n) if len(set(sizes)) == 1
               else product(grid, repeat=n))
    cases = 0
    for weights in vectors:
        values = [prod(a if mask >> i & 1 else Q for i, a in enumerate(weights))
                  for mask in range(1 << n)]
        actual = 0
        for t, bucket in enumerate(patterns):
            # Unused atoms are allowed, so the optimum is cumulative in t.
            for masks in bucket:
                actual = max(actual, sum(values[m] for m in masks))
            expected = predicted(weights, t)
            if actual != expected:
                raise AssertionError((sizes, weights, t, actual, expected))
            cases += 1
    print(f"PASS  sizes={sizes}  t=0..{n}  cases={cases}")
    return cases


if __name__ == "__main__":
    # In the one-row case two distinct options require t >= 1.
    for a in range(Q + 1):
        if predicted((a,), 1) != Q + a:
            raise AssertionError(("one row", a))
    singletons = sum(check((1,) * n) for n in range(2, 6))
    bundles = sum(check(sizes) for sizes in
                  ((2, 1), (2, 2), (2, 1, 1), (2, 2, 1), (2, 2, 2)))
    print(f"Passed {singletons} SDR cases, {bundles} bundle cases, "
          f"and {Q + 1} one-row checks.")
