"""Check Lemma 2.1 of the nearly balanced paper, also Lemma 2 of Rainbow Cycles."""

from collections import defaultdict
from dataclasses import dataclass
from itertools import combinations, permutations, product
import json
from pathlib import Path
import sys

C = range(7)
TRIPLES = tuple(map(frozenset, combinations(C, 3)))
PAIRS = tuple(combinations(C, 2))
TYPES = [(4, 3), (2, 5), (2, 2, 3), (1, 3, 3)]
REP = [tuple(map(int, s)) for s in ("6542301", "6542130", "6542310", "0652134")]
EXTRAS = [{frozenset(map(int, t)) for t in label.split()}
          for label in ("012", "146", "123 126", "126 134", "126 345")]


def conditions(c, p):
    """Required and forbidden triples, using sets of colours directly."""
    edges = {frozenset((g, p[g])) for g in C if g != p[g]}
    required = {edge | {c} for edge in edges if c not in edge}
    forbidden = {frozenset(C) - e - f for e, f in combinations(edges, 2)
                 if e.isdisjoint(f)}
    return required, forbidden


def cycles(p):
    """Start at each cycle's least element, and forget its direction."""
    unused = set(C)
    out = []
    while unused:
        v = min(unused)
        cycle = []
        while v in unused:
            unused.remove(v)
            cycle.append(v)
            v = p[v]
        assert v == cycle[0]
        out.append(tuple(min(cycle, cycle[:1] + cycle[:0:-1])))
    return tuple(out)


def marked_type(c, parts):
    first, = [len(t) for t in parts if c in t]
    return (first, *sorted(len(t) for t in parts if c not in t))


@dataclass
class Block:
    c: int
    parts: tuple
    kind: tuple
    required: set
    forbidden: set
    members: list


def enumerate_blocks():
    groups = defaultdict(list)
    fixed_free = set()
    sole_marked = set()
    total = possible = 0
    for p in permutations(C):
        parts = cycles(p)
        for c in C:
            total += 1
            r, f = conditions(c, p)
            if r & f:
                continue
            possible += 1
            kind = marked_type(c, parts)
            if 1 not in kind:
                fixed_free.add(kind)
            if kind.count(1) == 1 and p[c] == c:
                sole_marked.add(kind)
            groups[c, parts].append(p)
    assert fixed_free == set(TYPES[:3]) and sole_marked == {TYPES[3]}
    blocks = []
    for (c, parts), members in groups.items():
        r, f = conditions(c, members[0])
        kind = marked_type(c, parts)
        # Every choice of orientation gives a member. An even cycle of
        # length >= 4 can reverse as a whole, not half at a time here.
        assert len(members) == 2 ** sum(len(t) >= 3 for t in parts)
        for p in members:
            assert conditions(c, p) == (r, f) and (p[c] == c) == (kind[0] == 1)
        blocks.append(Block(c, parts, kind, r, f, members))
    print(f"Marked permutations {total}, compatible {possible}, blocks {len(blocks)}")
    return blocks


def rename(triple, sigma):
    return frozenset(sigma[i] for i in triple)


def check_extra_coverage():
    """Check all ordered witness pairs for the (2,5) case, including ties."""
    r, f = conditions(0, REP[1])
    q = (1, 5, 3, 2, 4)
    edges = {frozenset((u, v)) for u, v in zip(q, q[1:] + q[:1])}
    assert r == {e | {0} for e in edges}
    diagonals = set(map(frozenset, combinations(q, 2))) - edges
    second = r | {e | {6} for e in diagonals}
    assert all(len(t & {0, 6}) == 1 for t in second)
    symmetries = []
    for perm in permutations(range(1, 6)):
        sigma = (0, *perm, 6)
        if {rename(t, sigma) for t in r} == r and {rename(t, sigma) for t in f} == f:
            symmetries.append(sigma)
    allowed = set(TRIPLES) - f
    witnesses = 0
    for a, b in product((t for t in allowed if 6 in t), allowed - second):
        witnesses += 1
        assert any(extra <= r | {rename(a, s), rename(b, s)}
                   for s in symmetries for extra in EXTRAS), (a, b)
    print(f"(2,5) witness pairs {witnesses}, symmetries {len(symmetries)}")


def roots(blocks):
    for j, p in enumerate(REP):
        assert marked_type(0, cycles(p)) == TYPES[j]
        r, f = conditions(0, p)
        for extra in EXTRAS if j == 1 else [set()]:
            yes = r | extra
            assert yes.isdisjoint(f)
            keep = [b for b in blocks if b.kind not in TYPES[:j]
                    and (j != 3 or b.kind.count(1) == 1)
                    and b.required.isdisjoint(f) and b.forbidden.isdisjoint(yes)]
            yield keep, yes | f


@dataclass
class Totals:
    leaves: int = 0
    blocks: int = 0
    pairs: int = 0
    largest: int = 0


def leaves(tree, blocks, decided):
    """Follow both answers and keep every block consistent with each path."""
    assert type(tree) is list
    if len(tree) == 3:
        idx, yes, no = tree
        assert type(idx) is int and 0 <= idx < len(TRIPLES)
        t = TRIPLES[idx]
        assert t not in decided
        yield from leaves(yes, [b for b in blocks if t not in b.forbidden], decided | {t})
        yield from leaves(no, [b for b in blocks if t not in b.required], decided | {t})
        return
    assert len(tree) == len(PAIRS) * 7
    assert all(type(v) is int for v in tree)
    yield tree, blocks


def check_scores(tree, blocks, stats, minimum=None):
    """Compare the orientation minimum to every score. Return the score array."""
    stats.leaves += 1
    stats.largest = max(stats.largest, *map(abs, tree))
    b = [[[0] * 7 for g in C] for c in C]
    for k, (c, g) in enumerate(PAIRS):
        b[c][g] = tree[7*k:7*k+7]
        b[g][c] = [-v for v in b[c][g]]
    for block in blocks:
        stats.blocks += 1
        c = block.c
        row = b[c]
        best = 0
        for t in block.parts:
            forward = backward = 0
            for i, v in enumerate(t):
                u = t[i-1]
                forward += row[u][v]
                backward += row[v][u]
            best += min(forward, backward)
        bound = int(block.kind[0] == 1) if minimum is None else minimum
        assert best >= bound, (stats.leaves, c, block.parts)
        # Independently expand every orientation and check its score.
        actual = None
        for p in block.members:
            score = sum(row[g][p[g]] for g in C)
            required = int(p[c] == c) if minimum is None else minimum
            assert score >= required, (stats.leaves, c, p)
            if actual is None or score < actual:
                actual = score
            stats.pairs += 1
        assert best == actual
    return b


def verify(trees):
    if not __debug__:
        raise RuntimeError("Assertions must be enabled")
    blocks = enumerate_blocks()
    check_extra_coverage()
    stats = Totals()
    assert type(trees) is list and len(trees) == 8
    for i, (tree, (keep, decided)) in enumerate(zip(trees, roots(blocks), strict=True)):
        before = stats.leaves
        for values, blocks_here in leaves(tree, keep, decided):
            assert all(abs(v) <= 100_000 for v in values)
            check_scores(values, blocks_here, stats)
        print(f"Tree {i+1} checked, {stats.leaves-before} leaves")
    print(f"Leaves {stats.leaves}, block checks {stats.blocks}, direct checks {stats.pairs}")
    print(f"Maximum absolute coefficient {stats.largest}")


if __name__ == "__main__":
    if len(sys.argv) > 2:
        raise SystemExit("Usage: verify_811_c3_c4.py [certificate.json]")
    path = (Path(sys.argv[1]) if len(sys.argv) == 2 else
            Path(__file__).with_name("cert_811_c3_c4.json"))
    verify(json.loads(path.read_text(encoding="utf-8")))
