"""Apply the shared engine to the cover study's independently checked witnesses."""

from addendum.check import MULTIPLIERS, balanced_bound, six_vertex_edges
from check_coloring import CAPS, paired_graph
from check_latin import heterogeneous_caps, witness
from switch_blocks import count_bound, decompose, probability_bound


def diagonal_menu(symbol, alternatives):
    """Tag columns and symbols separately, even when their labels coincide."""
    def cell(i, j):
        return {("column", j), ("symbol", symbol(i, j))}

    return decompose((cell(i, i), cell(i, j)) for i, j in enumerate(alternatives))


def check_latin():
    for n in range(3, 16):
        square, order, blocks, alt = witness(n)
        result = diagonal_menu(lambda i, j: square[i][j], alt)
        assert result.blocks == tuple(map(frozenset, blocks))
        g = 4 if n == 5 else 3
        b0 = 1 if n == 6 else None
        assert result.count == count_bound(n, g, b0)
        caps = dict(zip(order, heterogeneous_caps(n)))
        p = [caps[i] for i in range(n)]
        assert result.probability(p) == probability_bound(p, g, b0)
    print("Latin orders 3-15 agree on blocks, counts and unequal caps")


def check_addition():
    for p, a in MULTIPLIERS:
        alt = [a * x % p if x else 1 for x in range(p)]
        result = diagonal_menu(lambda x, y: (x + y) % p, alt)
        k, g = 1 + (p - 1).bit_length(), balanced_bound(p)
        assert result.fixed == {0} and all(len(c) == g for c in result.blocks)
        assert result.count == count_bound(p, g)
        if p == 109:
            assert (count_bound(p, k), result.count) == (8192, 4096)
            print(f"p={p}  g={k} bound={count_bound(p, k)}  g={g} bound={count_bound(p, g)}"
                  f"  blocks={len(result.blocks)}  attained={result.count}")
    print("All seven multiplier menus attain the balanced-set bound")


def check_edges():
    def verify(edges, g, b0):
        result = decompose(({(u, a), (v, a)}, {(u, b), (v, b)}) for u, v, a, b in edges)
        assert result.minimum_change == g and result.count == count_bound(len(edges), g, b0)
        for m in CAPS:
            p = [m] * len(edges)
            assert result.probability(p) == probability_bound(p, g, b0)
        return result.count

    # At eight vertices, cubic graphs have room for only two independent
    # cycles, even though twelve edges could hold three groups of four.
    edges = [(u, v, a, b) for u, v, (a, b) in paired_graph(8, 3)]
    assert verify(edges, g=4, b0=2) == 4
    counts = [verify(six_vertex_edges(d), g=6, b0=d // 2) for d in range(2, 6)]
    assert counts == [2, 2, 4, 4]
    print(f"Edge colorings at v=8, D=3 and v=6, D=2-5 verified  six-vertex counts={counts}")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O so assertions are enabled.")
    check_latin()
    check_addition()
    check_edges()
