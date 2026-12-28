"""Computational checks for main.tex. Run make check-divisibility from the root."""

from collections import Counter, defaultdict
from itertools import combinations, permutations
from math import comb, gcd, lcm, prod
from pathlib import Path

from switch_blocks import decompose


def cells(q, rotate=False):
    """Generate all 2-plexes, or only those fixed by a plane rotation at q=16.

    The row pairs are chosen independently of the cycle types and divisors.
    A row orbit determines both entries in each of its rows.
    """
    if rotate:
        assert q == 16
    rot = [(x & 12) | (0, 2, 3, 1)[x & 3] if rotate else x for x in range(q)]
    options = []
    for x in range(q):
        orbit = [x] if rot[x] == x else [x, rot[x], rot[rot[x]]]
        if x != min(orbit):
            continue
        choices = []
        for y, z in combinations(range(q), 2):
            if len(orbit) == 1 and {rot[y], rot[z]} != {y, z}:
                continue
            batch = []
            for r in orbit:
                batch.extend(((r, y, r ^ y), (r, z, r ^ z)))
                y, z = rot[y], rot[z]
            cols = sorted(c for _, c, _ in batch)
            syms = sorted(s for _, _, s in batch)
            if max(Counter(cols).values()) > 2 or max(Counter(syms).values()) > 2:
                continue
            choices.append((batch, cols, syms))
        options.append(choices)
    col = [0] * q
    sym = [0] * q
    path = []

    def visit(level):
        if level == len(options):
            yield tuple(path)
            return
        for batch, cols, syms in options[level]:
            if not rotate:
                if col[cols[0]] == 2 or col[cols[1]] == 2:
                    continue
                if sym[syms[0]] == 2 or sym[syms[1]] == 2:
                    continue
            elif any(col[c] + cols.count(c) > 2 for c in cols) or any(
                sym[s] + syms.count(s) > 2 for s in syms
            ):
                continue
            path.extend(batch)
            for c in cols:
                col[c] += 1
            for s in syms:
                sym[s] += 1
            yield from visit(level + 1)
            del path[-len(batch):]
            for c in cols:
                col[c] -= 1
            for s in syms:
                sym[s] -= 1

    yield from visit(0)


def cycle_type(D):
    """Each row is one vertex after contracting its edge in the cubic graph."""
    q = len(D) // 2
    owner = [-1] * (2 * q)
    parent = list(range(q))

    def find(x):
        while parent[x] != x:
            x = parent[x]
        return x

    for r, c, s in D:
        for j in (c, q + s):
            if owner[j] < 0:
                owner[j] = r
            else:
                parent[find(r)] = find(owner[j])
    return tuple(sorted(2 * m for m in Counter(find(x) for x in range(q)).values()))


def lifts(D):
    """Try all row-bit orientations. Find a reference by propagating pair rules."""
    q = len(D) // 2
    result = 0
    for mask in range(1 << q):
        bits = [((mask >> r) & 1) ^ (i & 1) for i, (r, _, _) in enumerate(D)]
        edges = [[] for _ in D]
        seen = {}
        for i, (_, c, s) in enumerate(D):
            for key in (c, q + s):
                if key not in seen:
                    seen[key] = i
                else:
                    j = seen[key]
                    delta = 1 if key < q else 1 ^ bits[i] ^ bits[j]
                    edges[i].append((j, delta))
                    edges[j].append((i, delta))
        y = {}
        blocks = []
        for start in range(len(D)):
            if start in y:
                continue
            stack = [start]
            y[start] = 0
            block = set()
            while stack:
                i = stack.pop()
                block.add(i)
                for j, delta in edges[i]:
                    if j not in y:
                        y[j] = y[i] ^ delta
                        stack.append(j)
            blocks.append(frozenset(block))
        if any(y[i] ^ y[j] != delta for i in y for j, delta in edges[i]):
            continue

        def bundle(i, z):
            _, c, s = D[i]
            return {(c, z), (q + s, bits[i] ^ z)}

        plan = decompose([(bundle(i, y[i]), bundle(i, 1 ^ y[i])) for i in range(len(D))])
        assert not plan.fixed and set(plan.blocks) == set(blocks)
        result += plan.count
    return result


def projected(T):
    """Delete the low bit in each of the three labels."""
    return frozenset((x >> 1, y >> 1, (x ^ y) >> 1) for x, y in enumerate(T))


def direct(q):
    """Enumerate all permutations for actual table orders 4 and 8."""
    return Counter(projected(T) for T in permutations(range(2*q))
                   if len({x ^ y for x, y in enumerate(T)}) == 2*q)


def direct_total(n):
    """Count by columns and symbols without using the projection or lift formula."""
    assert n in (4, 8, 16)

    def pair(x, y):
        return (1 << y) | (1 << (n + (x ^ y)))

    # Translate f(0) to 0. The stabilizer of the vector 1 in GL is
    # transitive on the remaining n-2 possibilities for f(1).
    initial = pair(0, 0) | pair(1, 2)
    ways = {initial: 1}
    for x in range(2, n):
        pairs = (pair(x, y) for y in range(n))
        options = [bits for bits in pairs if not (bits & initial)]
        advanced = defaultdict(int)
        for used, count in ways.items():
            for choice in options:
                if not (used & choice):
                    advanced[used | choice] += count
        ways = advanced
    return n * (n - 2) * ways[(1 << (2*n)) - 1]


def intercalates(q):
    """Count the all-four type by exact cover, independently of the TSV."""
    # A block uses one pair in each role, all of the same difference u.
    # Store the 3q labels as bits. Index each block by its smaller row.
    blocks = []
    positions = []
    by_row = [0] * q
    for u in range(1, q):
        pairs = {x: (1 << x) | (1 << (x ^ u)) for x in range(q) if x < (x ^ u)}
        for x, rows in pairs.items():
            for y, cols in pairs.items():
                z = x ^ y
                syms = (1 << z) | (1 << (z ^ u))
                by_row[x] |= 1 << len(blocks)
                blocks.append(rows | (cols << q) | (syms << (2*q)))
                positions.append(tuple(q*r+c for r in (x, x ^ u) for c in (y, y ^ u)))

    compatible = [sum(1 << i for i, other in enumerate(blocks) if not (block & other))
                  for block in blocks]

    def covers(rows_left, available):
        if not rows_left:
            yield ()  # q/2 disjoint blocks exhaust the other two roles too.
            return
        # The least uncovered row must be the smaller row of its block.
        row = (rows_left & -rows_left).bit_length() - 1
        choices = by_row[row] & available
        while choices:
            bit = choices & -choices
            choices ^= bit
            i = bit.bit_length() - 1
            for rest in covers(rows_left & ~blocks[i], available & compatible[i]):
                yield (i,) + rest

    # Check every possible first block, including the symmetry prediction.
    full = (1 << q) - 1
    counts = []
    marked = set()
    for i, block in enumerate(blocks):
        if not block & 1:
            continue
        count = 0
        for rest in covers(full & ~block, compatible[i]):
            count += 1
            if q == 16 and 0 in positions[i]:
                marked.add(bytes(sorted(a for j in (i,) + rest for a in positions[j])))
        counts.append(count)
    assert len(blocks) == (q-1) * (q//2)**2
    assert len(counts) == (q-1) * (q//2) and len(set(counts)) == 1
    print(f"q={q}, intercalates={len(blocks)}, all-four type="
          f"{len(counts)} * {counts[0]} = {sum(counts)}")
    if q == 16:
        check_stabilizers(q, marked, sum(counts))
    return sum(counts)


def v2(a):
    assert a > 0
    return (a & -a).bit_length() - 1


def loss(d, t):
    """Lemma 4.2, the logarithmic bound for a 2-subgroup fixing a t-space."""
    assert 1 <= t <= d
    p, delta = divmod(d - t, 2)
    return p * (d - p) + delta


def marked_span(q, cells_at_origin):
    """Compute the span of the component of (0,0,0) directly by closure."""
    rows, cols, syms = {0}, {0}, {0}
    while True:
        before = len(rows) + len(cols) + len(syms)
        for cell in cells_at_origin:
            x, y = divmod(cell, q)
            if x in rows or y in cols or (x ^ y) in syms:
                rows.add(x)
                cols.add(y)
                syms.add(x ^ y)
        if before == len(rows) + len(cols) + len(syms):
            break
    span = {0}
    for x in rows | cols:
        span |= {x ^ v for v in span}
    return len(span).bit_length() - 1


def check_stabilizers(q, marked, total):
    """Test Lemma 4.2 by orbit sizes, with the marked cell translated to zero.

    Each object is a sorted byte string of cell indices q*x+y for q <= 16.
    Binary elementary row additions generate GL(d,2).
    """
    d = q.bit_length() - 1
    order = prod(q - (1 << i) for i in range(d))
    # All q^2 possible marks occur equally often, with 2q per object.
    assert q * len(marked) == 2 * total
    generators = []
    for i, j in permutations(range(d), 2):
        A = [x ^ (((x >> i) & 1) << j) for x in range(q)]
        generators.append(bytes(q*x+y for x in A for y in A).ljust(256, b'\0'))

    remaining = marked.copy()
    orbits = 0
    while remaining:
        representative = remaining.pop()
        t = marked_span(q, representative)
        stack = [representative]
        size = 0
        while stack:
            cells_at_origin = stack.pop()
            size += 1
            for action in generators:
                image = bytes(sorted(cells_at_origin.translate(action)))
                assert image in marked
                if image in remaining:
                    remaining.remove(image)
                    stack.append(image)
        assert order % size == 0
        assert v2(order // size) <= loss(d, t)
        orbits += 1
    print(f"q={q}, marked at origin={len(marked)}, GL orbits={orbits}")


def exponent(d, sizes):
    """Power of 2 in the marked-cell estimate, before lifting."""
    q = 1 << d

    def bound(size, multiplicity):
        m = size // 2
        t = d if 4*m > q else (m - 1).bit_length()
        return 2*d + comb(d, 2) - loss(d, t) - v2(size * multiplicity)

    return max(bound(s, a) for s, a in Counter(sizes).items())


def uniform(d):
    """Theorem 1.1, including the loss from the connected exponent."""
    delta = max([0] + [p*(d-p) - 4**p - 1 for p in range(1, d//2)])
    return 2**d + comb(d+1, 2) - delta


def previous_uniform(d):
    """The span-only bound in the first draft (7ead2a8), for comparison."""
    q = 1 << d
    terms = [1 + comb(d, 2), q // 2]
    terms += [2**j + 2 + comb(d-j, 2) for j in range(2, d-1)]
    return q + d - 1 + min(terms)


def odd(d):
    """The lcm over all summands of equal dimension from Theorem 1.1."""
    return lcm(*((2**e - 1)**(d//e) for e in range(1, d+1) if d % e == 0))


def check_bounds():
    for d in range(1, 513):
        # Maximize the sum of index bounds over all one/two-step paths.
        cost = [0] * (d + 1)
        for s in range(d-1, 0, -1):
            cost[s] = 1 + cost[s+1]
            if s + 2 <= d:
                cost[s] = max(cost[s], s + 1 + cost[s+2])
            assert cost[s] == loss(d, s), (d, s)

        q = 1 << d
        target = uniform(d)
        base = q + comb(d+1, 2) - 1
        assert target >= previous_uniform(d) + (2 if d >= 5 else 0)
        assert target >= q + d + (d >= 2)
        assert odd(d) % (q-1) == 0

        # Proposition 4.4. Beyond d=18 test the least k of each case in
        # each dyadic interval. Within a case the estimate increases with k.
        assert q + q//2 + d - 1 >= target
        for j in range(d-1):
            t = d - j
            first = 1 << j
            stop = 2*first if d <= 18 else min(2*first, first+2)
            for k in range(first, stop):
                if k <= 3:
                    bound = base + k
                elif j % 2:
                    bound = base + k - cost[t]
                elif k > first:
                    bound = base + k + 1 - cost[t]
                else:
                    high_span = base + k - cost[t+1]
                    saturated = q + k * comb(t+1, 2)
                    bound = min(high_span, saturated)
                assert bound >= target, (d, k, bound, target)
    print("Index recurrence and case bounds verified through d=512 (all k through d=18)")
    for d in range(1, 9):
        print(f"order={2**(d+1)}, DJWW=2^{2**d+d} * {2**d-1}, "
              f"previous exponent={previous_uniform(d)}, new=2^{uniform(d)} * {odd(d)}")


def check_rotation():
    # The order-three map rotates one binary plane and fixes the other.
    count = Counter()
    for D in cells(16, rotate=True):
        # No separation into fixed and moving symbols is assumed by cells().
        assert all((x % 4 == 0) == (y % 4 == 0) == (s % 4 == 0) for x, y, s in D)
        count[cycle_type(D)] += 1
    valid = {shape: n for shape, n in count.items() if all(s%4 == 0 for s in shape)}
    assert valid == {(8, 24): 35712, (8, 8, 8, 8): 1152}
    assert all(n % 9 == 0 for n in valid.values())
    assert sum(valid.values()) == 36864
    assert sum(count.values()) == 49248
    print(f"q=16, rotation-fixed={sum(count.values())}, liftable={sum(valid.values())}, "
          f"types={dict(sorted(valid.items()))}")


def check_small():
    for d in (1, 2, 3):
        q = 1 << d
        counts = Counter()
        marked = set()
        actual = direct(q) if q <= 4 else None
        total = 0
        for D in cells(q):
            if D[0][1] == 0:  # Row pairs are sorted, starting with row zero.
                marked.add(bytes(q*x+y for x, y, _ in D))
            shape = cycle_type(D)
            per = 0 if any(s % 4 for s in shape) else 2**(q + len(shape))
            if actual is not None:
                assert actual.pop(frozenset(D), 0) == per
            if q <= 4 or not counts[shape]:
                assert lifts(D) == per
            counts[shape] += 1
            total += per
        assert not actual
        check_stabilizers(q, marked, sum(counts.values()))
        assert direct_total(2*q) == total == {2: 8, 4: 384, 8: 244744192}[q]
        assert intercalates(q) == counts[(4,) * (q//2)]
        if q == 4:
            assert counts == {(8,): 12}
        if q == 8:
            assert counts == {(4, 4, 4, 4): 56, (4, 12): 8960, (8, 8): 2688, (16,): 454272}
        for sizes, count in counts.items():
            assert count % ((q-1) * 2**exponent(d, sizes)) == 0
            contribution = count * 2**(q + len(sizes))
            assert contribution % (odd(d) * 2**uniform(d)) == 0
        assert total % (odd(d) * 2**uniform(d)) == 0
        print(f"q={q}, types={dict(sorted(counts.items()))}, lifts and direct count={total}")


def check_published_data():
    """Recount the all-four entry only. Use DJWW Table 1 for the full comparison."""
    all_four = intercalates(16)
    assert all_four == 351360
    terms = {}
    path = Path(__file__).with_name("order32.tsv")
    for row in path.read_text(encoding="utf-8").splitlines()[1:]:
        parts, value = row.split("\t")
        sizes = tuple(4 * int(x) for x in parts.split("+"))
        count = int(value)
        assert sizes == tuple(sorted(sizes)) and sum(sizes) == 32
        assert all(x > 0 for x in sizes) and sizes not in terms and count > 0
        assert count % (15 * 2**exponent(4, sizes)) == 0
        assert count % odd(4) == 0
        terms[sizes] = count * 2**(16 + len(sizes))
        assert terms[sizes] % (2**uniform(4) * odd(4)) == 0
    assert len(terms) == 21
    common = gcd(*terms.values())
    assert common == 2**31 * 45
    tight = [shape for shape, term in terms.items() if v2(term) == v2(common)]
    assert tight == [(4,) * 8]
    assert terms[tight[0]] == all_four * 2**24 == common * 61
    assert sum(terms.values()) == 935373426152330923868160
    print(f"DJWW Table 1: {len(terms)} nonzero terms, total={sum(terms.values())}, "
          f"gcd=2^{v2(common)} * {common >> v2(common)}, only v2=31 type={tight[0]}")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled")
    check_bounds()
    check_small()
    check_rotation()
    check_published_data()
