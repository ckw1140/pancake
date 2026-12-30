"""Integer verification of Lemma 1 (exceptional vertices) in Rainbow Cycles."""

from itertools import permutations
import json
from pathlib import Path
import sys

from verify_811_c3_c4 import (C, TRIPLES, Totals, check_scores,
                              enumerate_blocks, leaves, rename)

S = 9997
U = {frozenset((0, i, i+1)) for i in (1, 3, 5)}


def roots(blocks):
    """Derive the roots from all eligible witnesses, without a supplied list."""
    sym = [(0, *p) for p in permutations(range(1, 7))
           if {rename(t, (0, *p)) for t in U} == U]
    assert len(sym) == 48  # 0 is the unique colour in all three triples.
    pool = [b for b in blocks if not U & (b.required | b.forbidden)]
    indices = {t: i for i, t in enumerate(TRIPLES)}

    def relabel(family, sigma):
        return tuple(sorted(indices[rename(t, sigma)] for t in family))

    signatures = set()
    witnesses = 0
    for b in pool:
        f = b.kind.count(1)
        if f == 0 or (f == 1 and b.c == 0):
            witnesses += len(b.members)
            signatures.add(min((f, relabel(b.required, s), relabel(b.forbidden, s))
                               for s in sym))
    assert witnesses == 720 and len(signatures) == 11
    for f, r, forbidden in sorted(signatures):
        yes = U | {TRIPLES[i] for i in r}
        no = {TRIPLES[i] for i in forbidden}
        assert not yes & no
        # For the second case keep *all* pairs with at least one fixed point.
        keep = [b for b in pool if b.kind.count(1) >= f
                and not (b.required & no or b.forbidden & yes)]
        yield keep, yes | no


def assignment_minimum(cost):
    """Match the first |mask| rows to exactly the columns in mask."""
    dp = [0]
    for mask in range(1, 1 << len(C)):
        row = cost[mask.bit_count() - 1]
        dp.append(min(dp[mask ^ (1 << h)] + row[h] for h in C if mask & (1 << h)))
    return dp[-1]


def verify(trees):
    if not __debug__:
        raise RuntimeError("Assertions must be enabled")
    assert type(trees) is list and len(trees) == 11
    stats = Totals()
    worst = 0
    blocks = enumerate_blocks()
    for i, (tree, (keep, decided)) in enumerate(zip(trees, roots(blocks), strict=True), 1):
        before = stats.leaves
        for values, blocks_here in leaves(tree, keep, decided):
            b = check_scores(values, blocks_here, stats, minimum=S)
            # Include every mark, even if absent from the surviving blocks.
            low = min(assignment_minimum(cost) for cost in b)
            assert low >= -13*S, (i, stats.leaves, low)
            worst = min(worst, low)
        print(f"Fan tree {i} checked, {stats.leaves-before} leaves")
    print("Witnesses 720, symmetries 48, signatures 11")
    print(f"Leaves {stats.leaves}, block checks {stats.blocks}, direct checks {stats.pairs}")
    print(f"Unrestricted minimum {worst} >= {-13*S}, survivor bound {S}")


if __name__ == "__main__":
    if len(sys.argv) > 2:
        raise SystemExit("Usage: verify_811_fan_59.py [certificate.json]")
    path = (Path(sys.argv[1]) if len(sys.argv) == 2 else
            Path(__file__).with_name("cert_811_fan_59.json"))
    verify(json.loads(path.read_text(encoding="utf-8")))
