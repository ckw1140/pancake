"""Compare the decomposition with direct occupancy tests on small menus."""

from fractions import Fraction
from itertools import chain, combinations, product
from math import prod

from . import count_bound, decompose, probability_bound


def check_layouts(sizes):
    # Relabel the reference partition as consecutive intervals. Try every
    # distinct alternative of the prescribed size, including partial overlaps.
    n = len(sizes)
    resources = list(range(sum(sizes)))
    labels = iter(resources)
    base = [tuple(next(labels) for _ in range(k)) for k in sizes]
    choices = [[b for b in combinations(resources, len(a)) if b != a] for a in base]
    p = [Fraction(i + 1, n + 1) for i in range(n)]
    weights = {}
    for bits in product((0, 1), repeat=n):
        changed = frozenset(i for i, bit in enumerate(bits) if bit)
        weights[changed] = prod(1 - x if i in changed else x for i, x in enumerate(p))

    total = 0
    for alt in product(*choices):
        wins = set()
        for changed in weights:
            bundles = (alt[i] if i in changed else base[i] for i in range(n))
            if sorted(chain.from_iterable(bundles)) == resources:
                wins.add(changed)
        minimal = {s for s in wins if s and not any(t and t < s for t in wins)}
        result = decompose(zip(base, alt), resources=resources)
        assert set(result.blocks) == minimal, (base, alt)
        assert result.fixed == set(range(n)).difference(*wins)
        assert result.minimum_change == min(map(len, minimal), default=None)
        assert result.count == len(wins) and set(result.changes()) == wins
        assert result.probability(p) == sum(weights[s] for s in wins)
        total += 1
    print(f"sizes={sizes}  menus={total}  direct enumeration passed")


def check_bounds():
    half = Fraction(1, 2)
    assert count_bound(7) == 8
    assert count_bound(6, g=3, b0=1) == 2
    assert count_bound(3, g=4) == count_bound(8, b0=0) == 1
    caps = [1, half, Fraction(3, 4), Fraction(2, 3), half, Fraction(4, 5)]
    # After sorting, the leading triple has masses 1/6 and 1/12.
    assert probability_bound(caps, g=3) == Fraction(1, 4) * Fraction(3, 5)
    assert probability_bound(caps, g=2, b0=1) == Fraction(1, 2) * Fraction(2, 5)
    assert probability_bound(caps, b0=0) == prod(caps)
    assert probability_bound([half] * 11, g=3) * 2**11 == count_bound(11, g=3)
    print("Sorted caps, zero ratios and block limits verified")


def check_notes():
    # Section 3. One row participates in two exchanges that must happen together.
    menus = [((0, 1), (2, 3)), ((2,), (0,)), ((3,), (1,))]
    result = decompose(menus)
    assert result.blocks == (frozenset({0, 1, 2}),)
    assert result == decompose((b, a) for a, b in menus)
    assert result.probability([1, 0, 1]) == 0
    assert result.count == count_bound(3, g=3) == 2

    # Section 4. Each row chooses a machine and a time slot.
    def bundle(j):
        return {("machine", j), ("time", j)}

    alt = (1, 0, 3, 2, 0)
    plan = decompose((bundle(i), bundle(j)) for i, j in enumerate(alt))
    assert plan.blocks == ({0, 1}, {2, 3}) and plan.fixed == {4}
    caps = [Fraction(3, 5)] * 5
    score = plan.probability(caps)
    assert score == probability_bound(caps) == Fraction("0.16224")
    print(f"Sections 3-4  linked exchanges={result.count} covers  machines and slots={score}")


def check_boundary():
    # Row 0 retains resource 0 even if it changes. Row 1 cannot take it.
    locked = decompose([((0, 1), (0, 2)), ((2,), (0,))])
    assert locked.fixed == {0, 1} and locked.minimum_change is None
    assert locked.count == 1 and list(locked.changes()) == [frozenset()]

    # Allow a single spare: either row can take it but they cannot both do so.
    spare = [((0,), (2,)), ((1,), (2,))]
    assert sum(x != y for x, y in product((0, 2), (1, 2))) == 3
    invalid = [
        lambda: decompose(spare),
        lambda: decompose([({0}, {1}), ({1}, {0})], resources=range(3)),
        lambda: decompose([((0,), (1,)), ((0,), (1,))]),
        lambda: decompose([((0, 1), (0, 0))]),
        lambda: decompose([((0,), (0,))]),
        lambda: decompose([((0, 1), (1,))]),
        lambda: decompose([((), ())]),
        lambda: decompose([((0,), (1,), (2,))]),
        lambda: locked.probability([1]),
        lambda: locked.probability([1, 2]),
        lambda: probability_bound([0, 1]),
        lambda: probability_bound([1, 2]),
        lambda: count_bound(5, g=1),
        lambda: count_bound(5, b0=-1),
    ]
    for call in invalid:
        try:
            call()
        except ValueError:
            continue
        raise AssertionError(f"Invalid input accepted at line {call.__code__.co_firstlineno}")
    print("Fixed rows, spare resource and invalid inputs verified")


def check_large():
    # Long dependency chains must not require recursion or enumeration.
    n = 4096
    chain_to_pair = decompose(({i}, {i - 1 if i else 1}) for i in range(n))
    assert chain_to_pair.blocks == (frozenset({0, 1}),)
    assert chain_to_pair.fixed == set(range(2, n))
    cycle = decompose(({i}, {(i + 1) % n}) for i in range(n))
    assert cycle.minimum_change == n and cycle.count == 2
    pairs = decompose(({i}, {i ^ 1}) for i in range(n))
    assert pairs.count == 2 ** (n // 2)
    print(f"n={n}  chain, cycle and {n // 2} independent exchanges verified")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O so assertions are enabled.")
    for size in range(2, 6):
        check_layouts((1,) * size)
    for sizes in ((1, 1, 2), (1, 2, 3), (2, 2, 2)):
        check_layouts(sizes)
    check_bounds()
    check_notes()
    check_boundary()
    check_large()
