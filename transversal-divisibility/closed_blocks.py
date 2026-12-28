"""Finite tests for the closed-block proof. Invoked from check.py.

A block is a triple of sets of labels. We find every closed block by
trying unions of components, independently of the growth argument.
"""

from collections import Counter
from functools import lru_cache
from itertools import combinations, permutations, product
from math import comb, factorial, prod


EMPTY = (frozenset(),) * 3


def v2(n):
    assert n > 0
    return (n & -n).bit_length() - 1


def dim(block):
    n = len(block[0])
    assert n and n & (n - 1) == 0
    return n.bit_length() - 1


def labels(cells):
    return tuple(frozenset(c[i] for c in cells) for i in range(3))


def sub(a, b):
    return all(x <= y for x, y in zip(a, b))


def combine(a, b):
    return tuple(x | y for x, y in zip(a, b))


def is_block(b):
    # All three cosets must have the same direction and compatible origins.
    x, y = min(b[0]), min(b[1])
    w = {x ^ u for u in b[0]}
    return (all(u ^ v in w for u in w for v in w)
            and b[1] == {y ^ u for u in w} and b[2] == {x ^ y ^ u for u in w})


def components(cells):
    neighbours = {}
    for c in cells:
        assert c[0] ^ c[1] == c[2]
        for i, x in enumerate(c):
            neighbours.setdefault((i, x), set()).add(c)
    assert all(len(pair) == 2 for pair in neighbours.values())
    left = set(cells)
    assert len(left) == len(cells)
    parts = []
    while left:
        part = {left.pop()}
        stack = list(part)
        while stack:
            for i, x in enumerate(stack.pop()):
                new = neighbours[i, x] & left
                stack.extend(new)
                part.update(new)
                left -= new
        parts.append(frozenset(part))
    return parts


def shape(parts):
    return tuple(sorted(map(len, parts)))


def unions(parts):
    for n in range(1, len(parts) + 1):
        for group in combinations(parts, n):
            yield labels(frozenset().union(*group))


def admitted(parts, flag):
    """Test the two local conditions via unions of whole components.

    With intersection K_j specified, all labels of the block outside
    the core have to be the labels of a nonempty union of components.
    """
    for b in unions(parts):
        if any(is_block(combine(b, earlier)) for earlier in flag[:-1]):
            return False
        if len(b[0]) * 2 < sum(map(len, parts)) and is_block(combine(b, flag[-1])):
            return False
    return True


def skeleton(cells):
    parts = components(cells)
    top = labels(cells)
    closed = {b for b in unions(parts) if is_block(b)}
    assert top in closed
    flag = [EMPTY]
    layers = []
    free = set(cells)
    while flag[-1] != top:
        core = flag[-1]
        above = {b for b in closed if b != core and sub(core, b)}
        covers = {b for b in above if not any(c != b and sub(c, b) for c in above)}
        join = min((b for b in above if all(sub(c, b) for c in covers)),
                   key=lambda b: len(b[0]))
        layer = set()
        for b in covers:
            region = tuple(x - y for x, y in zip(b, core))
            chunk = [p for p in parts if sub(labels(p), region)]
            assert admitted(chunk, flag)
            used = frozenset().union(*chunk)
            assert labels(used) == region and used <= free
            free -= used
            layer.add((b, shape(chunk)))
        layers.append((core, frozenset(layer)))
        flag.append(join)
    return tuple(layers), frozenset(free)


def weight(core, b):
    e = dim(b)
    if core == EMPTY:
        return comb(e+1, 2)
    k = dim(core)
    return comb(e, 2) - comb(k, 2) - (e-k) + 1


def fillings(region):
    """Enumerate a holey 2-plex directly from row pairs."""
    rows, cols, symbols = map(sorted, region)
    pairs = {x: list(combinations([y for y in cols if x ^ y in symbols], 2))
             for x in rows}
    quota = Counter()
    path = []

    def visit(i):
        if i == len(rows):
            yield frozenset(path)
            return
        x = rows[i]
        for a, b in pairs[x]:
            keys = ((1, a), (1, b), (2, x ^ a), (2, x ^ b))
            if any(quota[key] >= 2 for key in keys):
                continue
            quota.update(keys)
            path.extend(((x, a, x ^ a), (x, b, x ^ b)))
            yield from visit(i+1)
            del path[-2:]
            quota.subtract(keys)

    yield from visit(0)


@lru_cache(None)
def maps(q):
    d = q.bit_length() - 1
    identity = tuple(range(q))
    result = []
    for i, j in permutations(range(d), 2):
        g = tuple(x ^ (((x >> i) & 1) << j) for x in identity)
        result.append((g, g, g))
    for j in range(d):
        g = tuple(x ^ (1 << j) for x in identity)
        result.extend(((g, identity, g), (identity, g, g)))
    return result


def image(sigma, action):
    def move(b):
        return tuple(frozenset(g[x] for x in role) for role, g in zip(b, action))

    layers, free = sigma
    return (tuple((move(k), frozenset((move(b), t) for b, t in layer))
                  for k, layer in layers),
            frozenset(tuple(g[x] for g, x in zip(action, cell)) for cell in free))


def orbit(q, sigma):
    seen = {sigma}
    stack = [sigma]
    while stack:
        current = stack.pop()
        for g in maps(q):
            other = image(current, g)
            if other not in seen:
                seen.add(other)
                stack.append(other)
    return seen


def check_fibres(q, reps, counts):
    """Aggregate marked GL orbits into affine orbits of skeletons."""
    d = q.bit_length() - 1
    group = q*q*prod(q-(1 << i) for i in range(d))
    ids = {}
    mass = Counter()
    fibres = {}
    for representative, size in reps:
        cells = frozenset((x, y, x ^ y) for x, y in
                          (divmod(pos, q) for pos in representative))
        sig = skeleton(cells)
        if sig not in ids:
            family = orbit(q, sig)
            assert ids.keys().isdisjoint(family)
            ids.update(dict.fromkeys(family, sig))
            layers, free = sig
            assert group % len(family) == 0
            budget = d
            factor = 1
            for i, (core, layer) in enumerate(layers):
                flag = [k for k, _ in layers[:i+1]]
                for b, ty in layer:
                    budget += weight(core, b)
                    if core == EMPTY and len(b[0]) == q:
                        # For the single-atom types this equality is also
                        # checked against the aggregate marked orbit mass.
                        count = counts[ty]
                    else:
                        region = tuple(x-y for x, y in zip(b, core))
                        count = sum(shape(p) == ty and admitted(p, flag)
                                    for p in map(components, fillings(region)))
                    assert len(ty) + v2(count) >= weight(core, b)
                    factor *= count
            assert v2(group // len(family)) <= budget
            fibres[sig] = len(family) * factor
        # Each mark can be translated to the origin, and each object has 2q marks.
        mass[ids[sig]] += q * size // 2
    assert mass == fibres and sum(mass.values()) == sum(counts.values())
    print(f"q={q}, labelled skeletons={len(ids)}, affine orbits={len(fibres)}, "
          f"orbit and filling counts agree for {sum(mass.values())} objects")


def check_indices():
    """Re-evaluate the local and global index inequalities at boundary cases."""
    for n in range(1, 513):
        assert v2(factorial(n)) <= n-1 and 1 + v2(n) <= n
    for e in range(1, 65):
        b = comb(e, 2)
        for y in range(e+1):
            for r in range(3):
                # r independent offsets when adjoining one atom.
                cost = b - comb(y, 2) + r*e
                assert cost <= e-y+r + comb(e+1, 2)-1
            for k in range(1, e):
                w = b-comb(k, 2)-(e-k)+1
                assert w >= 1
                if y >= k:
                    assert b-comb(y, 2) <= e-y+w-1
                if y <= k:
                    # The weakest local bound uses dim K_1 = 1,
                    # v2(m)=t-1, k_E=1+v2(a). The variable t cancels.
                    assert 2+b-(e-k+1+comb(k, 2)+y-comb(y, 2))+1 >= w
    print("Block index inequalities checked through dimension 64, permutations through 512")


def flag_maps(d):
    """All affine maps preserving the standard flag in dimensions 1,3,...,d."""
    assert d in (3, 5)

    def extend(g):
        n = len(g)
        if n == 1 << d:
            for x, y in product((0, 1), repeat=2):
                yield tuple(a ^ x for a in g), tuple(a ^ y for a in g)
            return
        # Choose an ordered basis of the next 2-dimensional quotient,
        # including all possible lifts of both basis vectors.
        for u, v in permutations(range(n, 4*n), 2):
            if u ^ v >= n:
                yield from extend(g + [a ^ h for h in (u, v, u ^ v) for a in g])

    yield from extend([0, 1])


def check_local_orbits(d, fillings_to_check):
    """Compute the full flag group and check marked orbits on connected regions."""
    flag_group = list(flag_maps(d))
    k = d - 2
    assert len(flag_group) == {3: 96, 5: 36864}[d]
    assert v2(len(flag_group)) == 2 + comb(d, 2)
    w = comb(d, 2) - comb(k, 2) - (d-k) + 1
    marked = 0
    for cells in fillings_to_check:
        assert len(components(cells)) == 1
        m = len(cells)//2
        assert m == 2**d - 2**k  # This forces t=d.
        stabilizers = Counter()
        fixed = 0
        for r, c in flag_group:
            if all((r[x], c[y], r[x] ^ c[y]) in cells for x, y, _ in cells):
                fixed += 1
                stabilizers.update(v for v in cells if r[v[0]] == v[0] and c[v[1]] == v[1])
        assert len(flag_group) % fixed == 0
        assert 1 + v2(len(flag_group) // fixed) >= w
        assert set(stabilizers) == set(cells)
        assert all(v2(n) <= -k + 1 + comb(k, 2) + 1 for n in stabilizers.values())
        marked += len(cells)
    print(f"dim={d}, flag group order={len(flag_group)}, marked regional fillings={marked}")


def check_refillings():
    """Positive and negative controls for the two relative closure conditions."""
    core = frozenset((x, y, x ^ y) for x, y in product(range(2), repeat=2))
    k1 = labels(core)
    k2 = (frozenset(range(8)),) * 3
    options = list(fillings((frozenset(range(2, 8)),) * 3))
    allowed = [x for x in options if admitted(components(x), [EMPTY, k1])]
    assert len(options) == 82 and len(allowed) == 80
    assert all(shape(components(x)) == (12,) for x in allowed)
    assert all(shape(components(x)) == (4, 4, 4) for x in options if x not in allowed)

    check_local_orbits(3, allowed)

    # Five planes partition the nonzero vectors of F_2^4. Use their inverse
    # images modulo the line {0,1}. The first inverse image is K_2.
    planes = [(2, 4), (8, 16), (10, 20), (18, 28), (26, 12)]
    assert {x for u, v in planes for x in (u, v, u ^ v)} == set(range(2, 32, 2))

    def embed(cells, plane):
        u, v = plane
        g = tuple((x & 1) ^ (u if x & 2 else 0) ^ (v if x & 4 else 0) for x in range(8))
        return frozenset(tuple(g[x] for x in cell) for cell in cells)

    regions = [embed(allowed[0], plane) for plane in planes]
    base = frozenset().union(*regions)
    petals, free = skeleton(core | base)
    assert [len(s) for _, s in petals] == [1, 5] and not free
    for i, plane in enumerate(planes):
        for x in allowed:
            assert skeleton(core | (base - regions[i]) | embed(x, plane)) == (petals, free)

    # Merging all petals violates (P). Merging four above K_2 meets the
    # earlier core K_1, so (Q) is needed even for a nonempty intersection.
    assert not admitted(components(base), [EMPTY, k1])
    tail = components(base - regions[0])
    assert admitted(tail, [EMPTY, k2]) and not admitted(tail, [EMPTY, k1, k2])

    # Replace those four regions by one connected layer on V minus K_2.
    def twice(x):
        return (2*x) ^ (11 if x >= 4 else 0)  # modulo X^3+X+1

    outer = set()
    for i, j in ((1, 2), (2, 3), (3, 1)):
        for u in range(8):
            x = 8*i + u
            for y in (8*j + twice(u), 8*(i ^ j) + (twice(twice(u)) ^ int(i == 3))):
                outer.add((x, y, x ^ y))
    assert shape(components(outer)) == (48,)
    check_local_orbits(5, [outer])
    chain = skeleton(core | regions[0] | outer)
    assert [k for k, _ in chain[0]] == [EMPTY, k1, k2] and not chain[1]
    for x in allowed:
        assert skeleton(core | x | outer) == chain

    # Two atoms span a proper affine block. The 24 remaining cells force
    # its closure to be the entire table, and must all stay in the skeleton.
    atoms = core | {(x ^ 2, y ^ 4, z ^ 6) for x, y, z in core}
    pairs = [(8, 9), (8, 10), (10, 12), (9, 13), (3, 7), (7, 12),
             (2, 3), (2, 15), (14, 15), (6, 14), (6, 11), (11, 13)]
    outside = {(x, y, x ^ y) for x, pair in enumerate(pairs, 4) for y in pair}
    layers, free = skeleton(atoms | outside)
    assert [len(s) for _, s in layers] == [2] and free == outside
    print("Refillings: 80 of 82 over a line, 400 five-petal trials, 80 nested trials, "
          "both exclusions and 24 free cells checked")
