#!/usr/bin/env python3
"""Test diagonal-preserving row menus in small addition tables. Standard library."""
from collections import Counter
from fractions import Fraction


def cyclic_transversals(n):
    """Exhaust every transversal, storing the rows differing from the diagonal."""
    hist = Counter()

    def visit(i, cols, syms, mask):
        if i == n:
            hist[mask] += 1
            return
        for y in range(n):
            col, sym = 1 << y, 1 << ((i + y) % n)
            if not (cols & col or syms & sym):
                visit(i + 1, cols | col, syms | sym, mask | ((y != i) << i))
    visit(0, 0, 0, 0)
    return hist


def packing(hist, n):
    """A submask DP. Transversals with disjoint supports may switch separately."""
    opt = [0] * (1 << n)
    for pool in range(1, 1 << n):
        sub = pool
        while sub:
            if sub in hist:
                opt[pool] = max(opt[pool], 1 + opt[pool ^ sub])
            sub = (sub - 1) & pool
    return opt[-1]


def check_small(p, k, expected):
    hist = cyclic_transversals(p)
    assert hist[0] == 1 and sum(hist.values()) == expected
    mindist = min(bin(s).count("1") for s in hist if s)
    pack = packing(hist, p)
    assert mindist == k and pack == (p - 1) // k
    wins = []
    for mask in range(1 << p):
        cols = [((-2*x if x else 1) % p) if mask >> x & 1 else x
                for x in range(p)]
        if len(set(cols)) == len({(x+y) % p for x,y in enumerate(cols)}) == p:
            wins.append(bin(mask).count("1"))
    assert len(wins) == 2**pack
    for m in (Fraction(1, 2), Fraction(2, 3), Fraction(9, 10), Fraction(1)):
        score = sum(m**(p-d)*(1-m)**d for d in wins)
        assert score == m*(m**k+(1-m)**k)**pack
    print(f"p={p}: transversals={expected}, minimum change={mindist}, "
          f"packing={pack}, successful masks={len(wins)}")


def check_orbits(p, a, k):
    """Represent F_p^a by vectors. Check nonzero orbits of -2."""
    from itertools import product
    assert all(p % i for i in range(2, int(p**0.5) + 1))
    assert k == (p-1).bit_length() + 1
    assert pow(-2, k, p) == 1
    unseen = set(product(range(p), repeat=a))
    unseen.remove((0,) * a)
    blocks = 0
    while unseen:
        first = unseen.pop()
        x = first
        for j in range(k):
            x = tuple((-2*t) % p for t in x)
            if j + 1 < k:
                unseen.remove(x)
        assert x == first
        blocks += 1
    assert k * blocks == p**a - 1
    print(f"p={p}, dimension={a}: {blocks} orbits of length {k}")


def check_characteristic_three(d):
    """For a vector space over F_3, test every menu choice for translation by e_1."""
    from itertools import product
    points = list(product(range(3), repeat=d))
    n = len(points)
    wins = []
    for mask in range(1 << n):
        cols = [((x[0]+((mask >> i) & 1)) % 3,) + x[1:]
                for i, x in enumerate(points)]
        syms = [tuple((a+b) % 3 for a, b in zip(x, y))
                for x, y in zip(points, cols)]
        if len(set(cols)) == len(set(syms)) == n:
            wins.append(bin(mask).count("1"))
    assert len(wins) == 2**(n//3)
    for m in (Fraction(1, 2), Fraction(2, 3), Fraction(9, 10), Fraction(1)):
        score = sum(m**(n-delta)*(1-m)**delta for delta in wins)
        assert score == (m**3 + (1-m)**3)**(n//3)
    print(f"p=3, dimension={d}: {len(wins)} successful translation masks")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O so assertions are enabled.")
    check_characteristic_three(1)
    check_characteristic_three(2)
    check_small(5, 4, 15)
    check_small(11, 5, 37851)
    for case in [(5, 2, 4), (11, 2, 5), (43, 1, 7), (43, 2, 7),
                 (683, 1, 11), (2731, 1, 13)]:
        check_orbits(*case)
    print("All diagonal checks passed.")
