"""Search for minimum balanced sets and check the addendum's constructions."""
from fractions import Fraction
from math import factorial, isqrt
from itertools import combinations, product


MULTIPLIERS = [(13, 4), (29, 16), (109, 16), (127, 37),
               (397, 31), (1613, 126), (2003, 22)]


def balanced_bound(p):
    """Nedev's lower bound, evaluated with integer arithmetic."""
    g = 3
    while 3 * 2**(g-3) < p:
        g += 1
    return g


def balanced(points, p):
    """Direct definition using all unordered pairs of distinct endpoints."""
    midpoints = {(a + b) * ((p + 1) // 2) % p for a, b in combinations(points, 2)}
    return bool(points) and all(x in midpoints for x in points)


def balanced_candidates(p, size):
    """Yield normalized candidates, stopping a branch as soon as it balances.

    The endpoint recursion appears in Cuong, Nedev, Tin and Tu (2013),
    Section 3.2, Algorithm 1. See ../diagonal-packing/literature.md.
    At the minimum size this reaches every balanced set containing -1, 0, 1.
    Different orders of adding endpoints can reach the same set.
    """
    def extend(points, slots):
        # Every balanced superset must supply a pair for this missing center.
        for x in points:
            if not any(y != x and (2*x - y) % p in points for y in points):
                break
        else:
            yield points
            return

        if slots >= 1:
            # One endpoint is present. Its reflection must be new.
            for y in points:
                if y != x:
                    yield from extend(points + ((2*x - y) % p,), slots - 1)
        if slots >= 2:
            # Neither endpoint is present. Differences d and -d give one pair.
            for d in range(1, (p + 1) // 2):
                a, b = (x - d) % p, (x + d) % p
                if a not in points and b not in points:
                    yield from extend(points + (a, b), slots - 2)

    # A midpoint triple x-d, x, x+d can be translated and scaled to -1, 0, 1
    # over a prime field. Both operations preserve all midpoint relations.
    yield from extend((0, 1, p - 1), size - 3)


def smallest_balanced_set(p):
    """Exhaust smaller sizes without using a lower bound or a subgroup."""
    for size in range(3, p + 1):
        found = next(balanced_candidates(p, size), None)
        if found:
            assert len(set(found)) == size and balanced(found, p)
            return sorted(found)
    raise AssertionError("The full field must be balanced")


def check_balanced_sets():
    for p in range(3, 128, 2):
        if any(p % t == 0 for t in range(2, isqrt(p) + 1)):
            continue
        witness = smallest_balanced_set(p)
        size, g = len(witness), balanced_bound(p)
        assert size >= g, (p, witness, g)
        if p <= 19:
            # Cross-check the symmetry reduction on every nonempty subset.
            direct = min(k for k in range(1, p + 1)
                         for subset in combinations(range(p), k) if balanced(subset, p))
            assert direct == size, (p, direct, size)
        print(f"p={p}  lower bound={g}  minimum={size}  witness={witness}")


def check_multiplier(p, a):
    assert p >= 5 and all(p % t for t in range(2, isqrt(p)+1))
    k = 1+(p-1).bit_length()
    g = balanced_bound(p)
    b = ((1+a)*pow(2, -1, p)) % p
    H = {i for i in range(1, p) if pow(i, g, p) == 1}
    assert len(H) == g and a in H and b in H and a != 1
    assert (p-1) % g == 0
    remaining = set(range(1, p))
    blocks = []
    while remaining:
        y = min(remaining)
        orbit = {y*u % p for u in H}
        assert len(orbit) == g and orbit <= remaining
        assert {a*x % p for x in orbit} == orbit
        assert {(x+a*x) % p for x in orbit} == {2*x % p for x in orbit}
        remaining -= orbit
        blocks.append(orbit)
    assert len(blocks) == (p-1)//g
    print(f"p={p}  k={k}  g={g}  a={a}  b={b}  "
          f"old exponent={p//k}  attained exponent={len(blocks)}")

    def valid(changed):
        cols = [(a*x % p if x else 1) if x in changed else x for x in range(p)]
        return len(set(cols)) == p and len({(x+y) % p for x,y in enumerate(cols)}) == p

    if p == 13:
        # Check all 8192 row subsets for the chosen menu, independently of grouping.
        wins = []
        for mask in range(1 << p):
            changed = {x for x in range(p) if mask & (1 << x)}
            if valid(changed):
                wins.append(len(changed))
        assert sorted(wins) == [0, 6, 6, 12]
        for m in (Fraction(1,2), Fraction(2,3), Fraction(9,10), Fraction(1)):
            assert sum(m**(p-j)*(1-m)**j for j in wins) == m*(m**6+(1-m)**6)**2
        print("  p=13 all row masks tested. Four successes, exact rational scores agree.")
    if p in (29, 109, 127):
        count = 0
        for selectors in product((0,1), repeat=len(blocks)):
            changed = set().union(*(C for C, take in zip(blocks, selectors) if take))
            assert valid(changed)
            assert not valid(changed | {0})
            count += 1
        print(f"  checked all {count} block subsets and their row-zero variants")


def six_vertex_edges(D):
    # One-factorization of K6 on the labels 0,...,4 and infinity (=5).
    factors = [[(5,j), ((j+1)%5,(j-1)%5), ((j+2)%5,(j-2)%5)]
               for j in range(5)]
    assert len({tuple(sorted(e)) for F in factors for e in F}) == 15
    return [(u, v, j, j^1 if (j^1) < D else 0)
            for j in range(D) for u, v in factors[j]]


def check_edges(D):
    edges = six_vertex_edges(D)
    assert all(a != b for _,_,a,b in edges)
    wins = []
    for mask in range(1 << len(edges)):
        used = [0]*6
        for i,(u,v,a,b) in enumerate(edges):
            color = 1 << (b if mask & (1 << i) else a)
            if (used[u] | used[v]) & color:
                break
            used[u] |= color
            used[v] |= color
        else:
            wins.append(bin(mask).count("1"))
    old_bound = 2**(6 * (D//2) // 4)
    assert len(wins) == 2**(D//2)
    if D in (4, 5):
        assert (old_bound, len(wins)) == (8, 4)
    for m in (Fraction(1,2), Fraction(2,3), Fraction(9,10), Fraction(1)):
        score = sum(m**(3*D-j)*(1-m)**j for j in wins)
        assert score == m**(3*D)*(1+((1-m)/m)**6)**(D//2)
    print(f"v=6  D={D}  all {2**len(edges)} binary choices  "
          f"old bound={old_bound}  successes={len(wins)}")


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit("Run without -O.")
    print("Minimum balanced sets for every odd prime through 127")
    check_balanced_sets()
    print("Constructions for seven primes")
    for data in MULTIPLIERS:
        check_multiplier(*data)
    for degree in range(2,6):
        check_edges(degree)
    candidates = [2**h * (7-2*h) for h in range(4)]
    assert candidates == [7,10,12,8]
    print("6 by 7: candidates", candidates, "Sra direct bound", 8*factorial(7)**(1/7))
    print("All checks passed.")
