"""Small exact tests for the companion notes. Python 3.10+, standard library."""

from fractions import Fraction as F
from itertools import combinations, permutations, product
from math import comb, prod

if not __debug__:
    raise RuntimeError("Run with Python assertions enabled.")


def laws(size, scale):
    return [a for a in product(range(scale + 1), repeat=size) if sum(a) == scale]


def product_bound(dims, scale):
    """Enumerate all zero-one tensors with at most one 1 on each line."""
    cells = list(product(*(range(d) for d in dims)))
    sparse = []
    for mask in range(1 << len(cells)):
        points = [x for i, x in enumerate(cells) if (mask >> i) & 1]
        if all(sum(u != v for u, v in zip(x, y)) >= 2
               for x, y in combinations(points, 2)):
            sparse.append(points)

    tests = 0
    den = scale ** len(dims)
    for rows in product(*(laws(d, scale) for d in dims)):
        mass = {x: prod(row[j] for row, j in zip(rows, x)) for x in cells}
        m = [max(row) for row in rows]
        modal = tuple(row.index(a) for row, a in zip(rows, m))
        bias = prod(max(2*a - scale, 0) for a in m)
        for family in sparse:
            b = sum(mass[x] for x in family)
            assert b * scale <= den * min(m)
            assert 2*b <= den + (bias if modal in family else -bias)
            if 2*b > den:
                assert modal in family
                assert mass[modal] ** 2 >= den * (2*b - den)
            tests += 1
    print(f"Product law {dims}: {len(sparse)} supports, {tests:,} instances")


def allocation(caps, scale, dimensions):
    """Exhaust two-point slices by extending injective partial assignments.

    The weights are integers in units of 1/scale. The only symmetry used
    for n=5, d=1 is to rename labels so row one's two alternatives are 0,1.
    Other cases are searched without any symmetry reduction.
    """
    n = len(caps)
    assert sorted(caps) == caps and 2*min(caps) >= scale and max(caps) <= scale
    masks = [sum(1 << (k*n + x) for k, x in enumerate(t))
             for t in product(range(n), repeat=dimensions)]
    choices = list(permutations(masks, 2))
    restricted = n == 5 and dimensions == 1
    count = 0
    best = -1

    def explore(i, partial):
        nonlocal count, best
        if i == n:
            count += 1
            best = max(best, sum(w for _, w in partial))
            return
        weight = caps[i]
        for x, y in choices[:1] if restricted and not i else choices:
            extended = []
            for used, w in partial:
                if not used & x:
                    extended.append((used | x, w*weight))
                if not used & y:
                    extended.append((used | y, w*(scale-weight)))
            explore(i+1, extended)

    explore(0, [(0, 1)])
    assert count == len(choices) ** (n - int(restricted))
    predicted = caps[-1] if n % 2 else 1
    for a, b in zip(caps[::2], caps[1::2]):
        predicted *= a*b + (scale-a)*(scale-b)
    assert best == predicted
    print(f"Allocation n={n}, d={dimensions}, caps={caps}/{scale}: "
          f"{count:,} arrays, maximum {F(best, scale**n)}"
          + (" (up to renaming)" if restricted else ""))
    return F(best, scale**n)


def exact_cover(sizes, caps, scale):
    """Test arbitrary bundles. Compute the objective by direct profiles."""
    n = len(sizes)
    universe = range(sum(sizes))
    options = []
    for size in sizes:
        bundles = [sum(1 << j for j in b) for b in combinations(universe, size)]
        options.append(list(permutations(bundles, 2)))
    profiles = list(product((0, 1), repeat=n))
    weights = [prod(scale-c if flag else c for flag, c in zip(s, caps))
               for s in profiles]
    best = tested = 0
    for array in product(*options):
        tested += 1
        value = 0
        for s, w in zip(profiles, weights):
            used = 0
            for i, flag in enumerate(s):
                bundle = array[i][flag]
                if used & bundle:
                    break
                used |= bundle
            else:
                value += w
        best = max(best, value)
    assert min(caps)*2 >= scale and len(caps) == n and max(caps) <= scale
    expected = max(caps) if n % 2 else 1
    ordered = sorted(caps)
    for a, b in zip(ordered[::2], ordered[1::2]):
        expected *= a*b + (scale-a)*(scale-b)
    assert best == expected
    print(f"Bundles {sizes}, caps={caps}/{scale}: {tested:,} arrays, maximum {F(best, scale**n)}")


def windows(q):
    """Test all offsets and both permutations.

    Any relative order of q+1 positions can be realized with the specified
    residues by spacing successive positions more than q apart. Only the
    two extrema in each window affect the test. Precompute the possible
    four endpoint indices by enumerating every relative order.
    """
    extrema = set()
    for order in permutations(range(q+1)):
        first = [i for i in order if i != q]
        second = [i for i in order if i != 0]
        extrema.add((first[0], first[-1], second[0], second[-1]))
    perms = list(permutations(range(q)))
    passed = 0

    # Work with inverse maps to find the forced index of each endpoint.
    for c in range(q):
        for ai in perms:
            # Inverse alpha maps each target label to the source residue.
            left = [(ai[(t-c) % q]-c) % q for t in range(q)]
            right = [(ai[(t+1-c) % q]-c) % q for t in range(q)]
            for bi in perms:
                for p in range(q):
                    t, u = bi[p], bi[(p+1) % q]
                    ends = ((left[t]-p) % q, (right[t]-p) % q,
                            (left[u]-p) % q or q, (right[u]-p) % q or q)
                    if ends not in extrema:
                        break
                else:
                    alpha = [ai.index(x) for x in range(q)]
                    beta = [bi.index(x) for x in range(q)]
                    a = beta[0]
                    reflection = all(alpha[x] == beta[x] == (a-x) % q for x in range(q))
                    translation = all(alpha[x] == (x+1-2*c-a) % q
                                      and beta[x] == (x+a) % q for x in range(q))
                    assert reflection or translation
                    if (2*c-1) % q == 0:
                        assert all(beta[alpha[x]] == x for x in range(q))
                    passed += 1
    assert passed == 2*q*q
    print(f"Windows q={q}: {q*len(perms)**2:,} pairs with offsets, {passed} admissible")


def transport(n):
    """All partial functions on n slots and all ranks in [1,n]."""
    tested = 0
    for f in product(range(-1, n), repeat=n):
        arrows = [(i, j) for i, j in enumerate(f) if j >= 0]
        missing = f.count(-1)
        excess = sum(max(f.count(i)-1, 0) for i in range(n))
        assert missing + excess == sum(i not in f for i in range(n))
        for ranks in product(range(1, n+1), repeat=n):
            rises = sum(ranks[i] < ranks[j] for i, j in arrows)
            drops = sum(ranks[i] > ranks[j] for i, j in arrows)
            for cutoff in range(1, n+1):
                tail = sum(x > cutoff for x in ranks)
                assert drops <= (cutoff-1)*(missing+excess+rises) + tail
            tested += 1
    print(f"Transport n={n}: {tested:,} maps with ranks, all thresholds")


def shortest_edges(limit=4, max_period=6):
    """Periodic partial directed edges on Z, with bounded jumps.

    A zero entry means no outgoing edge. Distinct image residues of
    occupied source residues are equivalent to indegree at most one.
    """
    total = good = 0
    for period in range(1, max_period+1):
        for shifts in product(range(-limit, limit+1), repeat=period):
            total += 1
            edges = [(i, i+d) for i, d in enumerate(shifts) if d]
            if len({y % period for x, y in edges}) < len(edges):
                continue
            # For each orientation and endpoint, retain the shortest edge
            # available there. Periodic extension realizes the exact endpoint.
            left, right = {}, {}
            edge_data = []
            for x, y in edges:
                a, b, sign = min(x, y) % period, max(x, y) % period, int(x < y)
                length = abs(x-y)
                edge_data.append((a, b, sign, length))
                left[a, sign] = min(length, left.get((a, sign), limit+1))
                right[b, sign] = min(length, right.get((b, sign), limit+1))
            forced = all(left.get(((a+1) % period, 1-sign), limit+1) <= length
                         and right.get(((b-1) % period, 1-sign), limit+1) <= length
                         for a, b, sign, length in edge_data)
            classified = (not edges or
                          (period % 2 == 0 and shifts[0] != 0 and shifts[0] % 2 == 0
                           and all(d == shifts[0]*(-1)**i for i, d in enumerate(shifts))))
            assert forced == classified
            good += int(forced)
    print(f"Periodic edges: {total:,} patterns, {good} satisfy both rules")


def max_cut():
    keep = sum(comb(3, i)*F(1, 4)**i*F(3, 4)**(3-i)*F(1, 1+i) for i in range(4))
    assert keep == F(175, 256)
    leading = (F(5, 4) + keep/24) * F(2, 3)
    boundary = (F(1, 2) + keep/12) * F(2, 3)
    assert (leading, boundary) == (F(7855, 9216), F(1711, 4608))
    print(f"Max-Cut constants: retention {keep}, limit {leading}, boundary {boundary}")


if __name__ == "__main__":
    product_bound((3, 3), 4)
    product_bound((2, 2, 2), 4)
    allocation([5, 7, 8, 9], 10, 1)
    assert allocation([3]*5, 5, 1) == F(16224, 100000)
    allocation([6, 7, 9], 10, 2)
    allocation([5, 7], 10, 3)
    exact_cover([1, 1, 2], [8, 5, 6], 10)
    exact_cover([1, 2, 2], [8, 7, 9], 10)
    for period in range(3, 7):
        windows(period)
    transport(4)
    shortest_edges()
    max_cut()
    print("All finite checks passed.")
