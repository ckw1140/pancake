#!/usr/bin/env python3
"""Enumerate full two-option layouts for small rectangular tensors.

No projection onto the bundle model is used to generate the layouts. The
score of every layout is determined directly by checking coordinatewise
injectivity. We optimize only after forming the complete set of bit patterns.
"""
from itertools import combinations_with_replacement, product
from math import prod
from check_rectangular import Q, predicted


def patterns(n, shape):
    options = list(product(*(range(size) for size in shape)))
    # Each axis may be relabeled so row zero's first option is the origin.
    # The other rows are ordered. Their first option has the larger weight.
    pairs = [(a, b) for a in options for b in options if a != b]
    patterns_so_far = set()
    masks = range(1 << n)
    for head in options[1:]:
        for rest in product(pairs, repeat=n-1):
            layout = ((options[0], head),) + rest
            wins = []
            for mask in masks:
                selected = [row[(mask >> i) & 1] for i, row in enumerate(layout)]
                if all(len(set(axis)) == n for axis in zip(*selected)):
                    wins.append(mask)
            patterns_so_far.add(tuple(wins))
    return patterns_so_far


def main():
    for n, shape in [(2, (2, 2)), (2, (2, 4)), (2, (3, 3)),
                     (2, (2, 2, 3)), (3, (3, 3)), (3, (3, 4))]:
        support_sets = patterns(n, shape)
        t = sum(size-n for size in shape)
        cases = 0
        for ratios in combinations_with_replacement(range(Q+1), n):
            score = [prod(r if (mask >> i) & 1 else Q for i, r in enumerate(ratios))
                     for mask in range(1 << n)]
            best = max(sum(score[mask] for mask in pattern) for pattern in support_sets)
            if best != predicted(ratios, t):
                raise AssertionError((n, shape, ratios, best))
            cases += 1
        print(f"PASS  tensor={(n,)+shape}  total surplus={t}  ratios tested={cases}")


if __name__ == "__main__":
    main()
