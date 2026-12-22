"""Reproduce the finite examples of the addendum. Standard Python 3.9+ only."""
from fractions import Fraction
from math import factorial, isqrt
from itertools import product


def check_multiplier(p, a):
    assert p >= 5 and all(p % t for t in range(2, isqrt(p)+1))
    k = 1+(p-1).bit_length()
    g = 3
    while 3 * 2**(g-3) < p:
        g += 1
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


def check_edges(D):
    # One-factorization of K6 on the labels 0,...,4 and infinity (=5).
    factors = [[(5,j), ((j+1)%5,(j-1)%5), ((j+2)%5,(j-2)%5)]
               for j in range(5)]
    assert len({tuple(sorted(e)) for F in factors for e in F}) == 15
    edges = [(u,v,j,j^1 if (j^1)<D else 0)
             for j in range(D) for u,v in factors[j]]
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
    assert len(wins) == 2**(D//2)
    for m in (Fraction(1,2), Fraction(2,3), Fraction(9,10), Fraction(1)):
        score = sum(m**(3*D-j)*(1-m)**j for j in wins)
        assert score == m**(3*D)*(1+((1-m)/m)**6)**(D//2)
    print(f"v=6  D={D}  all {2**len(edges)} list assignments  successes={len(wins)}")


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit("Run without -O.")
    for data in [(13,4), (29,16), (109,16), (127,37), (397,31), (1613,126), (2003,22)]:
        check_multiplier(*data)
    for degree in range(2,6):
        check_edges(degree)
    candidates = [2**h * (7-2*h) for h in range(4)]
    assert candidates == [7,10,12,8]
    print("6 by 7: candidates", candidates, "Sra direct bound", 8*factorial(7)**(1/7))
    print("All checks passed.")
