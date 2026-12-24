#!/usr/bin/env python3
"""Finite checks for rectangular injection permanents. Python 3.8+, no dependencies.

Run: python3 rect_checks.py

Ratios are a_i/Q. The tensor search uses ordered positions of entries 1 and
a_i/Q in each first-index slice. A zero-weight position may be filled in
arbitrarily. Relabeling each coordinate by order of first appearance and
permuting slices do not change the maximum. No cycle or tree structure is
assumed. These tests do not prove the extreme-point reduction or theorem.
"""

from functools import lru_cache
from itertools import combinations_with_replacement, product
from math import prod

Q = 4


def vectors(n):
    """One representative of every ratio vector up to slice permutation."""
    return combinations_with_replacement(range(Q + 1), n)


def allocations(a, t):
    """All t labeled star assignments, scaled by Q**t."""
    for assignment in product(range(t), repeat=len(a)):
        bins = [Q] * t
        for index, weight in zip(assignment, a):
            bins[index] += weight
        yield prod(bins)


@lru_cache(None)
def unrestricted(a, t):
    """All partial matchings, with all remaining rows assigned to stars.

    Scores are scaled by Q**(n+t). With no stars, unpaired rows have
    factor 1 and contribute a single Q each to the scaled score.
    """
    def visit(rows, single, factor):
        if not rows:
            values = max(allocations(single, t)) if t else 1
            return factor * Q ** len(single) * values
        first, rest = rows[0], rows[1:]
        best = visit(rest, single + (first,), factor)
        for j, weight in enumerate(rest):
            reduced = rest[:j] + rest[j + 1:]
            best = max(best, visit(reduced, single,
                                    factor * (Q * Q + first * weight)))
        return best

    return visit(a, (), 1)


def prefix(a, t):
    """Adjacent pairs on a sorted prefix, with all suffix allocations."""
    a = sorted(a, reverse=True)
    best, factor = 0, 1
    for k in range(0, len(a) + 1, 2):
        if k:
            factor *= Q * Q + a[k - 2] * a[k - 1]
        score = max(allocations(a[k:], t)) if t else 1
        best = max(best, factor * Q ** (len(a) - k) * score)
    return best


def one_spare(a):
    """All candidates by a single scan after sorting, scaled by Q**(n+1)."""
    a = sorted(a, reverse=True)
    factor, scale, suffix = 1, Q ** len(a), Q + sum(a)
    yield factor * scale * suffix
    for i in range(1, len(a), 2):
        factor *= Q * Q + a[i - 1] * a[i]
        scale //= Q * Q
        suffix -= a[i - 1] + a[i]
        yield factor * scale * suffix


def axis_words(length, size):
    """All words of the given length on at most size labels, up to renaming."""
    def extend(word, used):
        if len(word) == length:
            yield word
            return
        for x in range(min(used + 1, size)):
            yield from extend(word + (x,), max(used, x + 1))

    yield from extend((), 0)


@lru_cache(None)
def axis_patterns(n, spare):
    """Encode one coordinate by its valid choices and distinguished rows.

    In word[2*i:2*i+2] the two labels are allowed to be equal, provided
    a different coordinate separates these positions in the full tensor.
    Bit b of valid represents the choice of second entries in the rows
    indicated by the binary expansion of b.
    """
    result = set()
    choices = [tuple(2 * i + ((b >> i) & 1) for i in range(n))
               for b in range(1 << n)]
    for word in axis_words(2 * n, n + spare):
        valid = sum(1 << b for b, indices in enumerate(choices)
                    if len({word[j] for j in indices}) == n)
        if valid:
            separated = sum(1 << i for i in range(n)
                            if word[2*i] != word[2*i + 1])
            result.add((valid, separated))
    return result


def tensor_patterns(n, spares):
    """Intersect valid choices and unite separated rows across coordinates."""
    states = {((1 << (1 << n)) - 1, 0)}
    for spare in spares:
        states = {(a & b, x | y) for a, x in states
                  for b, y in axis_patterns(n, spare) if a & b}
    # Zero-score layouts cannot improve a positive feasible diagonal.
    return [tuple(b for b in range(1 << n) if valid & (1 << b))
            for valid, separated in states if separated == (1 << n) - 1]


def check_formula():
    cases = 0
    for n in range(2, 7):
        for a in vectors(n):
            for t in range(4):
                expected = unrestricted(a, t)
                if prefix(a, t) != expected:
                    raise AssertionError(("prefix", a, t))
                if t == 1 and max(one_spare(a)) != expected:
                    raise AssertionError(("one spare", a))
                cases += 1
    print(f"PASS: {cases} unrestricted vs sorted-prefix cases, including t=1 scan")


def check_tensors():
    cases = 0
    for n in range(2, 5):
        for d in range(1, 4):
            for spares in combinations_with_replacement(range(3), d):
                t = sum(spares)
                if t > 2:
                    continue
                patterns = tensor_patterns(n, spares)
                for a in vectors(n):
                    values = [prod(x if b & (1 << i) else Q
                                   for i, x in enumerate(a))
                              for b in range(1 << n)]
                    actual = max(sum(values[b] for b in p) for p in patterns)
                    if actual * Q ** t != unrestricted(a, t):
                        raise AssertionError(("tensor", a, spares, actual))
                    cases += 1
    print(f"PASS: {cases} exhaustive support optima vs unrestricted formula")


def check_example():
    # Rows 0,1 and 2,3 exchange their own columns. Rows 4,5 share column 6.
    alternatives = (1, 0, 3, 2, 6, 6)
    feasible = sum(len(set(columns)) == 6
                   for columns in product(*enumerate(alternatives)))
    candidates = list(one_spare((Q,) * 6))
    if candidates != [v * Q ** 7 for v in (7, 10, 12, 8)] or feasible != 12:
        raise AssertionError(("6 x 7", candidates, feasible))
    print("PASS: 6 x 7 candidates 7, 10, 12, 8; explicit layout attains 12")


if __name__ == "__main__":
    check_example()
    check_formula()
    check_tensors()
