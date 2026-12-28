"""Computational checks for main.tex. Run make check-divisibility from the root."""

from collections import Counter
from itertools import combinations, permutations
from math import comb, gcd, lcm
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


def v2(a):
    return (a & -a).bit_length() - 1


def exponent(d, sizes):
    """Power of 2 in the marked-cell estimate, before lifting."""
    q = 1 << d

    def bound(size, multiplicity):
        m = size // 2
        t = d if 4*m > q else (m - 1).bit_length()
        return 2*d + comb(t, 2) - v2(size * multiplicity)

    return max(bound(s, a) for s, a in Counter(sizes).items())


def uniform(d):
    q = 1 << d
    terms = [1 + comb(d, 2), q // 2]
    terms += [2**j + 2 + comb(d-j, 2) for j in range(2, d-1)]
    return q + d - 1 + min(terms)


def odd(d):
    """The lcm over all summands of equal dimension from Theorem 1.1."""
    return lcm(*((2**e - 1)**(d//e) for e in range(1, d+1) if d % e == 0))


def check_bounds():
    # Worst case for fixed k: lower bound on the span from the largest size.
    # For power-of-two k in the middle range, test both rank alternatives.
    for d in range(1, 19):
        q = 1 << d
        for k in range(1, q//2 + 1):
            j = k.bit_length() - 1
            t = d-j
            if k < 4:
                lower = d-1 + comb(d, 2)
            elif k == q//2:
                lower = d-1
            elif k == 2**j:
                large_rank = d-1 + comb(t+1, 2)
                saturated = k*(t-1+comb(t, 2))
                lower = min(large_rank, saturated)
            else:
                lower = d + comb(t, 2)
            assert q+k+lower >= uniform(d)
        assert uniform(d) >= q+d + (d >= 2)
        assert odd(d) % (q-1) == 0
    print("Uniform bound arithmetic verified through d=18")
    for d in range(1, 7):
        print(f"order={2**(d+1)}, DJWW=2^{2**d+d} * {2**d-1}, "
              f"new=2^{uniform(d)} * {odd(d)}")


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
    assert sum(count.values()) == 49248
    print(f"q=16, rotation-fixed={sum(count.values())}, liftable={dict(sorted(valid.items()))}")


def check_small():
    for d in (1, 2, 3):
        q = 1 << d
        counts = Counter()
        actual = direct(q) if q <= 4 else None
        total = 0
        for D in cells(q):
            shape = cycle_type(D)
            per = 0 if any(s % 4 for s in shape) else 2**(q + len(shape))
            if actual is not None:
                assert actual.pop(frozenset(D), 0) == per
            if q <= 4 or not counts[shape]:
                assert lifts(D) == per
            counts[shape] += 1
            total += per
        assert not actual
        assert total == {2: 8, 4: 384, 8: 244744192}[q]
        if q == 4:
            assert counts == {(8,): 12}
        if q == 8:
            assert counts == {(4, 4, 4, 4): 56, (4, 12): 8960, (8, 8): 2688, (16,): 454272}
        for sizes, count in counts.items():
            assert count % ((q-1) * 2**exponent(d, sizes)) == 0
            contribution = count * 2**(q + len(sizes))
            assert contribution % (odd(d) * 2**uniform(d)) == 0
        assert total % (odd(d) * 2**uniform(d)) == 0
        print(f"q={q}, types={dict(sorted(counts.items()))}, transversals={total}")


def check_published_data():
    """Use DJWW Table 1 as external data. No order-32 enumeration is implied."""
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
    assert sum(terms.values()) == 935373426152330923868160
    print(f"DJWW Table 1: {len(terms)} nonzero terms, total={sum(terms.values())}, "
          f"gcd=2^{v2(common)} * {common >> v2(common)}")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled")
    check_bounds()
    check_small()
    check_rotation()
    check_published_data()
