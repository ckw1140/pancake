"""Maximize over all two-element lists on fixed squares and six-vertex graphs.

Generate the unrestricted solutions before choosing any lists. The search
uses neither the switching lemma nor the claimed optimum for pruning.
"""
from itertools import combinations, product

from check_coloring import proper_colorings
from check_latin import latin_square


def max_retained(solutions, alphabet):
    """Largest number of tuples retained by choosing two values per position."""
    best = 0

    def visit(i, remaining):
        nonlocal best
        if len(remaining) <= best:
            return
        if i == len(remaining[0]):
            best = len(remaining)
            return

        # At this position each possible list keeps the union of two groups.
        # Later choices can only remove tuples. If one or two groups remain,
        # keeping all of them dominates every other choice.
        groups = [[] for _ in range(alphabet)]
        for row in remaining:
            groups[row[i]].append(row)
        groups.sort(key=len, reverse=True)
        if len(groups[0]) + len(groups[1]) <= best:
            return
        if alphabet == 2 or not groups[2]:
            visit(i + 1, remaining)
            return
        for j, left in enumerate(groups):
            for right in groups[j + 1:]:
                if not right or len(left) + len(right) <= best:
                    break
                visit(i + 1, left + right)

    visit(0, solutions)
    return best


def transversals(square):
    """Choose columns row by row, rejecting reused columns and symbols."""
    n = len(square)
    selected = [None] * n

    def visit(i, columns, symbols):
        if i == n:
            yield tuple(selected)
            return
        for j, symbol in enumerate(square[i]):
            if columns & (1 << j) or symbols & (1 << symbol):
                continue
            selected[i] = j
            yield from visit(i + 1, columns | (1 << j), symbols | (1 << symbol))

    yield from visit(0, 0, 0)


def check_squares():
    for n in (3, 4, 9, 10, 11, 12):
        solutions = list(transversals(latin_square(n)))
        best = max_retained(solutions, n)
        if n <= 4:
            # Direct comparison with the full Cartesian product of row lists.
            lists = combinations(range(n), 2)
            direct = max(sum(all(t[i] in menu[i] for i in range(n)) for t in solutions)
                         for menu in product(lists, repeat=n))
            assert best == direct
        assert best == 2**(n // 3), (n, best)
        print(f"n={n}  transversals={len(solutions)}  best two-cell lists={best}")


def check_graphs():
    # At degree 4 the complement is a perfect matching. At degree 5 it is
    # empty. Hence these two representatives cover all graphs up to labeling.
    for degree in (4, 5):
        edges = [(u, v, range(degree)) for u, v in combinations(range(6), 2)
                 if degree == 5 or u // 2 != v // 2]
        solutions = list(proper_colorings(6, degree, edges))
        best = max_retained(solutions, degree)
        assert best == 4, (degree, best)
        print(f"v=6  D={degree}  colorings={len(solutions)}  best two-color lists={best}")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O so assertions are enabled.")
    check_squares()
    check_graphs()
