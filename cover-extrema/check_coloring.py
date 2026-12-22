#!/usr/bin/env python3
"""Exact finite checks for capped independent edge colorings.

Run with python3 check_coloring.py. Only the standard library is used.
The small cubic search tests all two-color lists and both orders per edge.
The larger tests enumerate the proper colorings of the specified constructions
only. They verify attainment, not the general upper bound.
"""

from collections import Counter
from fractions import Fraction
from itertools import combinations, product


CAPS = (Fraction(1, 2), Fraction(2, 3), Fraction(4, 5), Fraction(1))


def proper_colorings(n, degree, edges):
    """Yield proper labeled colorings, one tuple in the input edge order."""
    used = [set() for _ in range(n)]
    chosen = []
    seen = set()
    for u, v, colors in edges:
        assert 0 <= u < n and 0 <= v < n and u != v
        assert tuple(sorted((u, v))) not in seen
        seen.add(tuple(sorted((u, v))))
        assert len(colors) == len(set(colors))
        assert all(0 <= c < degree for c in colors)
    counts = Counter(x for u, v, _ in edges for x in (u, v))
    assert all(counts[i] == degree for i in range(n))

    def search(i):
        if i == len(edges):
            yield tuple(chosen)
            return
        u, v, colors = edges[i]
        for c in colors:
            if c in used[u] or c in used[v]:
                continue
            used[u].add(c)
            used[v].add(c)
            chosen.append(c)
            yield from search(i + 1)
            chosen.pop()
            used[u].remove(c)
            used[v].remove(c)

    yield from search(0)


def cubic_optima(solutions):
    """Optimize over all ordered pairs per edge using integer weights.

    Every list system with a solution contains a base coloring from solutions.
    For each such base, try all second choices. A bit mask records which
    edges take the second choice in each valid coloring. Equal sets of masks
    give the same optimization over preference orders, so deduplicate them.
    """
    size = len(solutions[0])
    patterns = set()
    for base in solutions:
        masks = [sum(1 << i for i, c in enumerate(s) if c != base[i])
                 for s in solutions]
        for alt in product(*[set(range(3)) - {c} for c in base]):
            feasible = tuple(sorted(
                mask for s, mask in zip(solutions, masks)
                if all(c == a or c == b for c, a, b in zip(s, base, alt))))
            patterns.add(feasible)

    distances = [bin(mask).count("1") for mask in range(1 << size)]
    for m in CAPS:
        a, b = m.numerator, m.denominator
        weights = [a ** (size - j) * (b - a) ** j for j in range(size + 1)]
        best = max(sum(weights[distances[x ^ prefs]] for x in pattern)
                   for pattern in patterns for prefs in range(1 << size))
        yield Fraction(best, b ** size)


def check_cubic_graphs():
    triangles = list(combinations(range(3), 2)) + list(combinations(range(3, 6), 2))
    graphs = [
        ("K4", 4, list(combinations(range(4), 2)), 6),
        ("triangular prism", 6, triangles + [(i, i + 3) for i in range(3)], 6),
        ("K3,3", 6, list(product(range(3), range(3, 6))), 12),
    ]
    counts = []
    for name, n, pairs, expected in graphs:
        edges = [(u, v, range(3)) for u, v in pairs]
        solutions = list(proper_colorings(n, 3, edges))
        assert len(solutions) == expected
        counts.append(len(solutions))
        optima = list(cubic_optima(solutions))
        for m, p in zip(CAPS, optima):
            assert p == m ** len(edges) * (1 + ((1 - m) / m) ** n)
        print(name, "labeled count", expected, "capped maxima",
              ", ".join(map(str, optima)))
    assert counts[0] ** 3 == 216 > 144 == counts[2] ** 2
    print("At 12 vertices, three K4 copies give 216 vs two K3,3 copies giving 144.")


def alternating_cycle(vertices, a, b):
    for i, u in enumerate(vertices):
        v = vertices[(i + 1) % len(vertices)]
        yield u, v, (a, b) if i % 2 == 0 else (b, a)


def paired_graph(n, degree):
    """Blow up the first floor(degree/2) round-robin matchings by C4."""
    assert n % 4 == 0 and 2 <= degree < n
    modulus = n // 2 - 1
    for j in range(degree // 2):
        matching = [(modulus, j)] + [
            ((j - i) % modulus, (j + i) % modulus)
            for i in range(1, (modulus + 1) // 2)]
        for x, y in matching:
            cycle = (2 * x, 2 * y, 2 * x + 1, 2 * y + 1)
            yield from alternating_cycle(cycle, 2 * j, 2 * j + 1)
    if degree % 2:
        for u in range(0, n, 2):
            yield u, u + 1, (degree - 1, 0)


def remaining_cubic_graph(n):
    """Cubic examples at orders congruent to 2 modulo 4."""
    assert n >= 6 and n % 4 == 2
    if n == 6:
        yield from alternating_cycle(range(6), 0, 1)
        for i in range(3):
            yield i, i + 3, (2, 0)
        return
    x, y = n - 2, n - 1
    tail = x
    for j in range(n // 4):
        a = 4 * j
        missing = min(j, 2)
        colors = [c for c in range(3) if c != missing]
        yield from alternating_cycle(range(a, a + 4), *colors)
        stub = (missing, colors[0])
        yield a + 1, a + 3, stub
        if j < 2:
            yield x, a, stub
            yield y, a + 2, stub
        else:
            yield tail, a, stub
            tail = a + 2
    yield tail, y, (2, 0)


def check_construction(n, degree, edges):
    edges = list(edges)
    preferred = tuple(colors[0] for _, _, colors in edges)
    hist = Counter(sum(a != b for a, b in zip(s, preferred))
                   for s in proper_colorings(n, degree, edges))
    length = 6 if n == 6 else 4
    blocks = n * (degree // 2) // 4
    assert sum(hist.values()) == 2 ** blocks
    for m in CAPS:
        p = sum(count * m ** (len(edges) - k) * (1 - m) ** k
                for k, count in hist.items())
        expected = m ** len(edges) * (1 + ((1 - m) / m) ** length) ** blocks
        assert p == expected, (n, degree, m, p, expected)


def main():
    if not __debug__:
        raise SystemExit("Run without -O so assertions are enabled.")
    print("Caps", ", ".join(map(str, CAPS)))
    check_cubic_graphs()
    cases = [(n, d) for n in (4, 8, 12) for d in range(2, n)]
    for n, d in cases:
        check_construction(n, d, paired_graph(n, d))
    extra = (6, 10, 14, 18)
    for n in extra:
        check_construction(n, 3, remaining_cubic_graph(n))
    print("All checks passed for", len(cases) + len(extra), "weighted constructions.")


if __name__ == "__main__":
    main()
