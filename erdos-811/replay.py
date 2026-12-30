"""Replay both Rainbow Cycles certificates without importing either checker.

Triples are represented by 7-bit masks and families by 35-bit masks.
Every path is tested against the original list of individual permutations.
"""

from itertools import combinations, permutations, product
import json
from pathlib import Path

C = range(7)
P = tuple(permutations(C))
TRIPLES = tuple(sum(1 << i for i in t) for t in combinations(C, 3))
BIT = {t: 1 << i for i, t in enumerate(TRIPLES)}


def family(*strings):
    return sum(BIT[sum(1 << int(c) for c in s)] for s in strings)


def image(s):
    """Induced permutation on the indices of the 35 triples."""
    return [TRIPLES.index(sum(1 << s[c] for c in C if t & (1 << c))) for t in TRIPLES]


def move(mask, mapping):
    return sum(1 << j for i, j in enumerate(mapping) if mask & (1 << i))


def indices(mask):
    return tuple(i for i in range(35) if mask & (1 << i))


def data(c, p):
    # Start with the marked orbit. Keep both directions of a transposition.
    lengths = []
    seen = set()
    for g in (c, *C):
        if g in seen:
            continue
        start = len(seen)
        while g not in seen:
            seen.add(g)
            g = p[g]
        lengths.append(len(seen) - start)
    kind = (lengths[0], *sorted(lengths[1:]))
    edges = [(1 << i) | (1 << j) for i, j in enumerate(p) if i != j]
    r = f = 0
    for e in edges:
        if not e & (1 << c):
            r |= BIT[e | (1 << c)]
    for left, right in combinations(edges, 2):
        if (left | right).bit_count() == 4:
            f |= BIT[127 ^ (left | right)]
    return kind, r, f


def fan_cases(rows):
    u = family("012", "034", "056")
    maps = [image(p) for p in P]
    sym = [s for s in maps if move(u, s) == u]
    assert len(sym) == 48
    pool = [row for row in rows if not (row[3] | row[4]) & u]
    keys = set()
    witnesses = 0
    for c, _, kind, r, f in pool:
        fixed = kind.count(1)
        if fixed == 0 or (fixed == 1 and c == 0):
            witnesses += 1
            keys.add(min((fixed, indices(move(r, s)), indices(move(f, s))) for s in sym))
    assert len(keys) == 11 and witnesses == 720
    for fixed, r, f in sorted(keys):
        yield (u | sum(1 << i for i in r), sum(1 << i for i in f),
               [row for row in pool if row[2].count(1) >= fixed])


def ordinary_cases(rows):
    kinds = [(4, 3), (2, 5), (2, 2, 3), (1, 3, 3)]
    assert {k for _, _, k, _, _ in rows if 1 not in k} == set(kinds[:3])
    assert {k for _, _, k, _, _ in rows if k[0] == 1 and k.count(1) == 1} == {kinds[3]}
    reps = ("6542301", "6542130", "6542310", "0652134")
    for pos, rep in enumerate(reps):
        kind, r, f = data(0, tuple(map(int, rep)))
        assert kind == kinds[pos] and not r & f
        pool = [a for a in rows if a[2] not in kinds[:pos]
                and (pos != 3 or a[2].count(1) == 1)]
        if pos != 1:
            yield r, f, pool
            continue
        # Extra witnesses on the pentagon and its complement, page 5.
        q = (1, 5, 3, 2, 4)
        second = r | sum(BIT[64 | (1 << v) | (1 << q[i-2])] for i, v in enumerate(q))
        assert all((t & 65).bit_count() == 1 for t in TRIPLES if BIT[t] & second)
        sym = []
        for step, start in product((-1, 1), range(5)):
            s = list(C)
            for i, v in enumerate(q):
                s[v] = q[(start + i * step) % 5]
            mapping = image(s)
            assert move(r, mapping) == r and move(f, mapping) == f
            sym.append(mapping)
        extras = [family("012"), family("146"), family("123", "126"),
                  family("126", "134"), family("126", "345")]
        first_out = [BIT[t] for t in TRIPLES if t & 64 and not BIT[t] & f]
        second_out = [v for v in BIT.values() if not v & (second | f)]
        assert len(first_out) * len(second_out) == 150
        for x, y in product(first_out, second_out):
            assert any(not a & ~(r | move(x | y, s)) for a in extras for s in sym)
        for a in extras:
            yield r | a, f, pool


def paths(node, yes, no):
    assert type(node) is list and not yes & no
    if len(node) == 3:
        i, left, right = node
        assert type(i) is int and 0 <= i < 35 and not (yes | no) & (1 << i)
        yield from paths(left, yes | (1 << i), no)
        yield from paths(right, yes, no | (1 << i))
    else:
        assert len(node) == 147 and all(type(x) is int for x in node)
        yield node, yes, no


def replay(rows, fan):
    name = "fan_59" if fan else "c3_c4"
    cases = fan_cases(rows) if fan else ordinary_cases(rows)
    path = Path(__file__).with_name(f"cert_811_{name}.json")
    trees = json.loads(path.read_text(encoding="utf-8"))
    assert type(trees) is list and len(trees) == (11 if fan else 8)
    count = leaves = unrestricted = 0
    lowest = None
    for tree, (must, avoid, pool) in zip(trees, cases, strict=True):
        for values, yes, no in paths(tree, must, avoid):
            leaves += 1
            if not fan:
                assert max(map(abs, values)) <= 100000
            scores = [[[0]*7 for _ in C] for _ in C]
            it = iter(values)
            for c in C:
                for g in range(c+1, 7):
                    for h in C:
                        v = next(it)
                        scores[c][g][h], scores[g][c][h] = v, -v
            if fan:
                # No compatibility, cycle-type or mark restrictions here.
                for a, b, d, e, f, g, h in scores:
                    low = min(a[i] + b[j] + d[k] + e[m] + f[n] + g[o] + h[q]
                              for i, j, k, m, n, o, q in P)
                    assert low >= -13 * 9997, (name, leaves, low)
                    unrestricted += len(P)
                    lowest = low if lowest is None else min(lowest, low)
            for c, p, _, r, forbidden in pool:
                if r & no or forbidden & yes:
                    continue
                total = sum(cost[col] for cost, col in zip(scores[c], p))
                assert total >= (9997 if fan else int(p[c] == c)), (name, leaves, c, p)
                count += 1
    print(f"Replay {name}: {leaves} leaves, {count} survivor scores")
    if fan:
        print(f"Unrestricted: {unrestricted} individual scores, minimum {lowest}")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Assertions must be enabled")
    rows = []
    for c, p in product(C, P):
        kind, r, f = data(c, p)
        if not r & f:
            rows.append((c, p, kind, r, f))
    assert len(rows) == 24255
    replay(rows, fan=False)
    replay(rows, fan=True)
    print("PASS")
