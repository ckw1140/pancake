"""Certificates and exhaustive packing tests for diagonal addition tables."""

from fractions import Fraction
from itertools import combinations, product
from math import comb, isqrt, prod
from pathlib import Path

from addendum.check import balanced, balanced_bound, balanced_candidates, smallest_balanced_set
from lift import lift
from switch_blocks import count_bound, decompose


def reported_minimum(p):
    """Nedev and Quas (2008), Section 6, restricted to the primes in this note."""
    assert 3 <= p <= 127
    # First primes attaining sizes 3 through 9. The sole dip here is at 43.
    first = (3, 5, 7, 13, 23, 41, 79)
    return 7 if p == 43 else 2 + sum(t <= p for t in first)


def witnesses():
    """Each comma-separated cycle maps a row to the next column, wrapping around."""
    lines = Path(__file__).with_name("cycles.txt").read_text().splitlines()
    primes = [p for p in range(3, 128, 2) if all(p % d for d in range(2, isqrt(p) + 1))]
    for p, line in zip(primes, lines, strict=True):
        label, *cycles = line.split()
        assert int(label) == p
        yield p, [tuple(map(int, c.split(","))) for c in cycles]


def check_menu(p, cycles, sizes):
    """Test the two permutations directly, then recover the blocks from the menu."""
    assert sorted(map(len, cycles)) == sizes
    fallback = {}
    for cycle in cycles:
        rows = set(cycle)
        assert len(rows) == len(cycle) and rows <= set(range(p))
        assert rows.isdisjoint(fallback)
        successor = dict(zip(cycle, cycle[1:] + cycle[:1]))
        assert set(successor.values()) == rows
        assert {(x + y) % p for x, y in successor.items()} == {2*x % p for x in rows}
        fallback.update(successor)

    # Unlisted rows point into a cycle. No fallback covers an unlisted column.
    def cell(x, y):
        return {("column", y), ("symbol", (x + y) % p)}

    menu = [(cell(x, x), cell(x, fallback.get(x, cycles[0][0]))) for x in range(p)]
    result = decompose(menu)
    assert set(result.blocks) == set(map(frozenset, cycles))
    assert result.fixed == set(range(p)) - fallback.keys()
    assert result.count == count_bound(p, sizes[0], len(sizes))
    for m in (Fraction(1, 2), Fraction(2, 3), Fraction(9, 10), Fraction(1)):
        r = (1 - m) / m
        exact = m**p * prod(1 + r**s for s in sizes)
        assert result.probability([m] * p) == exact
    return result.count


def mask(points):
    return sum(1 << x for x in points)


def remainders(p, seed, copies):
    """Leave the seed fixed. List every unordered disjoint extension, once each."""
    root = mask(seed)
    images = {mask((a*x + b) % p for x in seed) for a in range(1, p) for b in range(p)}
    normalized = {mask(c) for c in balanced_candidates(p, len(seed))}
    assert balanced(seed, p) and normalized <= images
    assert len(normalized) == 2 * len(seed) and len(images) == p * (p - 1)
    blocks = sorted(c for c in images if not c & root)
    print(f"p={p}  normalized={len(normalized)}  images={len(images)}  disjoint={len(blocks)}")

    # Bits in 'pool' stand for field elements. Bits in 'choices' index blocks.
    # Only later disjoint neighbours can follow block i in increasing order.
    n = len(blocks)
    later = [mask(j for j in range(i + 1, n) if not c & blocks[j])
             for i, c in enumerate(blocks)]

    def visit(choices, need, pool):
        while choices:
            bit = choices & -choices
            choices ^= bit
            i = bit.bit_length() - 1
            if need == 1:
                yield pool ^ blocks[i]
            else:
                rest = choices & later[i]
                if rest.bit_count() >= need - 1:
                    yield from visit(rest, need - 1, pool ^ blocks[i])

    yield from visit((1 << n) - 1, copies - 1, ((1 << p) - 1) ^ root)


def check_obstruction(p, seed, copies, test_sizes, expected):
    total = 0
    for pool in remainders(p, seed, copies):
        rows = [i for i in range(p) if pool >> i & 1]
        assert len(rows) == 9
        for s in test_sizes:
            assert not any(balanced(c, p) for c in combinations(rows, s)), (p, rows, s)
        total += 1
    assert total == expected
    print(f"p={p}  packings through seed={total}  balanced extensions of sizes {test_sizes}=0")


def check_lift(p, cycles, d):
    """Check the actual vectors in each cycle, independently of the construction."""
    g = len(cycles[0])
    holes = [(i,) + (0,) * (d - 1) for i in range(pow(p, d, g))]
    remaining = set(product(range(p), repeat=d)) - set(holes)
    count = 0
    for cycle in lift(p, cycles, d, holes):
        assert len(cycle) == len(set(cycle)) == g
        assert remaining.issuperset(cycle)
        remaining.difference_update(cycle)
        midpoints = {tuple((a + b) * ((p+1)//2) % p for a, b in zip(x, y))
                     for x, y in zip(cycle, cycle[1:] + cycle[:1])}
        assert midpoints == set(cycle)
        count += 1
    assert not remaining and count == p**d // g
    print(f"p={p}  d={d}  cycles={count}  fixed={len(holes)}")


def main():
    if not __debug__:
        raise SystemExit("Run without -O so assertions are enabled.")
    print("p  general bound  minimum size  optimal sizes  exact count")
    for p, cycles in witnesses():
        g = len(smallest_balanced_set(p))
        # Compare after the search. No published value prunes a branch.
        assert g == reported_minimum(p), (p, g, reported_minimum(p))
        sizes = [g] * (p // g)
        if p == 37:
            assert g == 7
            sizes[-1] = 8
        if p == 73:
            assert g == 8
            sizes.pop()
        count = check_menu(p, cycles, sizes)
        previous = count_bound(p, balanced_bound(p))
        profile = "+".join(map(str, sizes))
        print(f"{p}  {previous}  {g}  {profile}  {count}")

    print("All 30 minimum sizes agree with Nedev and Quas, Section 6")
    check_obstruction(37, (0, 1, 2, 4, 7, 13, 24), 4, (7,), 1584)
    check_obstruction(73, (0, 1, 2, 4, 7, 21, 38, 66), 8, (8, 9), 24430)
    print("Vector-space constructions")
    for p, cycles in witnesses():
        g = len(cycles[0])
        if p % g in (1, 2) and p not in (37, 73):
            assert len(cycles) == p // g and all(len(c) == g for c in cycles)
            if p % g == 2:
                assert g >= 5 and p > comb(g - 1, 2)
            check_lift(p, cycles, 2)
            if p in (7, 23):
                check_lift(p, cycles, 3)
            if p == 7:
                check_lift(p, cycles, 4)


if __name__ == "__main__":
    main()
