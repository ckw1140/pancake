"""A physical nine-letter example distinguishing operation and row boundaries."""
from itertools import chain, pairwise, permutations, product

if not __debug__:
    raise SystemExit("Enable assertions")

P = ((1, 6, 2, 4), (9, 7, 3, 8, 5))
Q = ((1, 2, 3, 4), (5, 6, 7, 8, 9))
# A signed letter distinguishes the two physical ends. A negative visit
# uses the cut from its reversed side. B and C start in different pieces.
marks = {1, 4, 6, 9}
cuts = {1: (1, 2), 2: (3, 4), 3: (5, 6), 4: (6, 7), 5: (8, 9)}
rows = {"A": ((-1, 3), (-4,)), "B": ((-2,),), "C": ((-5,),)}


def letters(blocks):
    return tuple(chain.from_iterable(blocks))


def edge(x, y):
    return tuple(sorted((abs(x), abs(y))))


def edges(stack):
    return {edge(x, y) for x, y in pairwise(stack)}


def reverse(stack):
    return tuple(-x for x in reversed(stack))


def pieces(stack, links):
    assert links <= edges(stack)
    result = []
    left = 0
    for j, (x, y) in enumerate(pairwise(stack), 1):
        if edge(x, y) not in links:
            result.append(stack[left:j])
            left = j
    return result + [stack[left:]]


def run(stack, row):
    for visit in row:
        a, b = cuts[abs(visit)]
        if visit < 0:
            a, b = -b, -a
        if a not in stack:
            return None
        index = stack.index(a) + 1
        if index >= len(stack) or stack[index] != b:
            return None
        stack = reverse(stack[:index]) + stack[index:]
    return stack


def links_after(links, row):
    assert all(cuts[abs(x)] in links for x in row)
    new = links - {cuts[abs(x)] for x in row}
    if len(row) > 1:
        assert row == (-1, 3)
        new.add((2, 6))
    return new


def display(stack, links, row):
    bands = pieces(stack, links)
    for order in permutations(bands):
        for signs in product((0, 1), repeat=len(order)):
            start = letters(reverse(b) if s else b for s, b in zip(signs, order))
            result = run(start, row)
            if result:
                return result
    raise AssertionError("fixed row no longer works")


def share_bc(stack, links):
    return any({3, 4, 8, 9} <= set(map(abs, band)) for band in pieces(stack, links))


def main():
    p, q = letters(P), letters(Q)
    assert sorted(p) == list(q) and not edges(p) & edges(q)
    at_ends = {v for line in (*P, *Q) for v in (line[0], line[-1])}
    E = {edge(x, y) for x, y in pairwise(q) if x not in marks and y not in marks}
    assert E == {(2, 3), (7, 8)}
    assert all(not set(e) & at_ends for e in E)
    F = {(x, y) for x, y in pairwise(p) if x in marks and not {x, y} & at_ends}
    assert F == {(6, 2)}
    initial = edges(Q[0]) | edges(Q[1])
    assert initial == E | set(cuts.values())
    assert not share_bc(q, initial)
    # A temporary shared piece after the first row of A disappears
    # before the next operation can be chosen.
    stack = reverse(Q[0]) + Q[1]
    links = initial
    for j, row in enumerate(rows["A"]):
        stack = run(stack if j == 0 else reverse(stack), row)
        links = links_after(links, row)
        assert share_bc(stack, links) == (j == 0)

    completed = 0
    for sequence in permutations(rows):
        stack, links = q, initial
        for name in sequence:
            for row in rows[name]:
                stack = display(stack, links, row)
                links = links_after(links, row)
                assert links <= edges(stack)
            if name == "A":
                assert not share_bc(stack, links)
        assert links == E | {(2, 6)}
        assert (-2, 6) in pairwise(stack) or (-6, 2) in pairwise(stack)
        completed += 1
    assert completed == 6
    print("Operation boundaries: temporary sharing within A, all six orders feasible.")


if __name__ == "__main__":
    main()
