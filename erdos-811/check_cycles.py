"""Additional finite and arithmetic checks for §§3–4 and §§7–9 of Rainbow Cycles."""

from fractions import Fraction
from itertools import combinations, permutations
from math import comb


def check_seven():
    exceptional = 2 * comb(7, 3) // 3
    deleted = exceptional + 6  # D/t at most this value.
    assert exceptional == 23 and deleted == 29
    # Positive at the left endpoint and increasing after division by S*t.
    assert 59 > 2 * deleted and 7*59 - 14*deleted == 7
    assert 7*59 + 1 == 414 and (11*59 + 2)//3 == 217
    assert 6 - Fraction(1, 3) - 2 == Fraction(11, 3)
    print("Seven colours: D <= 29t, at least 217 centres at t = 59")


def contains_cycle(pairs):
    # Reaching an edge within a connected component closes a cycle.
    labels = list(range(8))
    for i, j in pairs:
        a, b = labels[i], labels[j]
        if a == b:
            return True
        labels = [a if v == b else v for v in labels]
    return False


def check_eight():
    """Exhaust the two difficult permutation cases on page 9."""
    colours = range(8)
    bit = [1 << i for i in colours]
    triples = {sum(t) for t in combinations(bit, 3)}
    paired = cyclic = single = 0
    for p in permutations(colours):
        fixed = [i for i in colours if p[i] == i]
        if len(fixed) > 1:
            continue
        arrows = [bit[i] | bit[p[i]] for i in colours if p[i] != i]
        # Two disjoint arrows leave four colours. Each of their four
        # three-subsets lies in F, including when the mark is among them.
        forbidden = set()
        for a, b in combinations(arrows, 2):
            if not a & b:
                free = 255 ^ (a | b)
                forbidden.update(free ^ v for v in bit if free & v)
        possible = triples - forbidden
        if fixed:
            single += 1
            fixed_bit = bit[fixed[0]]
            partners = {v for t in possible if t & fixed_bit
                        for v in bit if v != fixed_bit and v & t}
            assert len(partners) <= 4
            continue
        pairs = [(i, j) for i, j in combinations(colours, 2)
                 if not any(t & bit[i] and t & bit[j] for t in possible)]
        if all(p[p[i]] == i for i in colours):
            paired += 1
            assert all((i, p[i]) in pairs for i in colours if i < p[i])
            # For J the mark and any disjoint matching edge give R meeting F.
            assert all((c | e) in forbidden for c in bit for e in arrows if not c & e)
        else:
            cyclic += 1
            assert contains_cycle(pairs)
    assert (paired, cyclic, single) == (105, 14728, 14832)
    print(f"Eight colours: {paired} matchings, {cyclic} other derangements, "
          f"{single} permutations with one fixed point")


def check_disjoint():
    deletion = 3 * (7 + 1) * comb(7, 3)
    upper = (6 * 10**5 + 1) * 2 * deletion
    assert deletion == 840 and upper == 1_008_001_680
    ramsey = 3
    for r in range(2, 8):
        ramsey = r * (ramsey - 1) + 2
    size = 21000
    triangles = size - ramsey + 1
    assert ramsey == 13701 and triangles == 7300
    # s >= 7t+1-105, so s-2 >= 6t for t >= 106.
    t = 10**16
    assert 7*t + 1 - 3*comb(7, 3) >= size and t >= 106
    lower = Fraction(6 * triangles * 6**2, size * (size-1) * (size-2))
    assert lower > Fraction(16, 10**8) > Fraction(upper, t)
    print(f"Disjoint cycles: Ramsey bound {ramsey}, equation (4) contradicted for t >= 10^16")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Assertions must be enabled")
    check_seven()
    check_eight()
    check_disjoint()
