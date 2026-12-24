"""Fixed binary menus and the minimum-change bound use different inputs."""

from collections import Counter
from collections.abc import Hashable, Iterable, Iterator
from dataclasses import dataclass
from fractions import Fraction
from itertools import compress, product
from math import prod


@dataclass(frozen=True)
class SwitchBlocks:
    """Zero-based row indices. Fixed rows must keep their reference bundle."""

    blocks: tuple[frozenset[int], ...]
    fixed: frozenset[int]

    @property
    def count(self) -> int:
        return 1 << len(self.blocks)

    @property
    def minimum_change(self) -> int | None:
        return min(map(len, self.blocks), default=None)

    def changes(self) -> Iterator[frozenset[int]]:
        """Yield successful sets of changed rows, including the empty set."""
        for take in product((False, True), repeat=len(self.blocks)):
            yield frozenset().union(*compress(self.blocks, take))

    def probability(self, reference_probs: Iterable[Fraction | int]) -> Fraction:
        """Exact success probability for independent binary draws in row order."""
        p = tuple(map(Fraction, reference_probs))
        n = len(self.fixed) + sum(map(len, self.blocks))
        if len(p) != n or any(x < 0 or x > 1 for x in p):
            raise ValueError("Supply one reference probability in [0, 1] per row")
        score = prod((p[i] for i in self.fixed), start=Fraction(1))
        for block in self.blocks:
            score *= prod(p[i] for i in block) + prod(1 - p[i] for i in block)
        return score


def _bundle(items):
    items = tuple(items)
    bundle = set(items)
    if len(bundle) != len(items):
        raise ValueError("A bundle cannot repeat a resource")
    return bundle


def decompose(
    menus: Iterable[tuple[Iterable[Hashable], Iterable[Hashable]]],
    *,
    resources: Iterable[Hashable] | None = None,
) -> SwitchBlocks:
    """Find the unique minimal switches from a known reference partition.

    Each row supplies (reference, alternative). By default the disjoint
    reference bundles define the universe. Pass resources to check it explicitly.
    Expected time and space are linear in the number of input incidences.
    """
    covered = set()
    owner = {}  # Only resources that would be released on a change.
    gains = []
    for i, (reference, alternative) in enumerate(menus):
        a, b = _bundle(reference), _bundle(alternative)
        if not a or len(a) != len(b) or a == b:
            raise ValueError(f"Row {i} needs two distinct bundles of equal positive size")
        if covered & a:
            raise ValueError(f"Row {i} overlaps an earlier reference bundle")
        covered.update(a)
        for x in a - b:
            owner[x] = i
        gains.append(b - a)
    if resources is not None and covered != set(resources):
        raise ValueError("The reference bundles must partition the declared resources")
    if any(not added <= covered for added in gains):
        raise ValueError("An alternative uses a resource outside the reference partition")

    # A row cannot leave a resource that no remaining alternative can take.
    # Removing a fixed row's proposed gains may force further rows.
    demand = Counter(x for added in gains for x in added)
    fixed = {i for x, i in owner.items() if not demand[x]}
    pending = list(fixed)
    while pending:
        i = pending.pop()
        for x in gains[i]:
            demand[x] -= 1
            if not demand[x] and x in owner and owner[x] not in fixed:
                fixed.add(owner[x])
                pending.append(owner[x])

    # Remaining gains and losses have equal totals. Every loss has a taker,
    # so each has exactly one, and no gain points outside those losses.
    # Direct each gain to its old owner. The resulting balanced graph has
    # strongly connected components with no edges between them.
    blocks = []
    seen = set()
    for i in range(len(gains)):
        if i in fixed or i in seen:
            continue
        block = {i}
        pending = [i]
        while pending:
            for x in gains[pending.pop()]:
                j = owner[x]
                if j not in block:
                    block.add(j)
                    pending.append(j)
        seen.update(block)
        blocks.append(frozenset(block))
    return SwitchBlocks(tuple(blocks), frozenset(fixed))


def _max_blocks(n, g, b0):
    if not isinstance(n, int) or n < 0 or not isinstance(g, int) or g < 2:
        raise ValueError("Use integer n >= 0 and g >= 2")
    if b0 is None:
        return n // g
    if not isinstance(b0, int) or b0 < 0:
        raise ValueError("The block limit b0 must be a nonnegative integer")
    return min(b0, n // g)


def count_bound(n: int, g: int = 2, b0: int | None = None) -> int:
    """Count bound given a proved minimum change g and optional block limit b0."""
    return 1 << _max_blocks(n, g, b0)


def probability_bound(
    caps: Iterable[Fraction | int], g: int = 2, b0: int | None = None
) -> Fraction:
    """Corollary 3.3 of the notes. Bounds must hold after menu reduction."""
    m = sorted(map(Fraction, caps))
    a = _max_blocks(len(m), g, b0)
    if any(x < Fraction(1, 2) or x > 1 for x in m):
        raise ValueError("Each probability cap must be in [1/2, 1]")
    ratios = [(1 - x) / x for x in m]
    bound = prod(m, start=Fraction(1))
    for start in range(0, a * g, g):
        bound *= 1 + prod(ratios[start:start + g])
    return bound
