#!/usr/bin/env python3
"""Check finite cases of the sharp bounds for independently sampled Latin transversals.

Run with Python 3.8+ and the standard library. Rows, columns and symbols start
at zero. Enumerate every binary choice on one witness per order 3 through 15.
Independently we generate all reduced Latin squares of orders 2 through 6 and
test all pairs of transversals for compatibility with a third on two-cell lists.
The latter test does not rely on the switching lemma.
"""

from fractions import Fraction
from itertools import combinations, permutations, product
from math import prod


WITNESSES = {
    3: "021 210 102",
    4: "0231 3102 1320 2013",
    5: "01234 12340 23401 34012 40123",
    6: "025134 410523 132450 504312 253041 341205",
    7: "0241365 5106243 1325604 4613520 2560431 6034152 3452016",
    8: "02713456 41052673 14267035 60135724 57624310 76341502 35470261 23506147",
    # Larger witnesses use hexadecimal symbols. Each diagonal triple
    # carries the order-three square, with up to two leftover singletons.
    9: (
        "021678345 210786453 102867534 678354012 "
        "786543120 867435201 345012687 453120876 "
        "534201768"
    ),
    10: (
        "0216784593 2107869354 1028673945 7893540126 "
        "9685431207 6974352018 3451296870 4539028761 "
        "5340917682 8762105439"
    ),
    11: (
        "02167859a34 210786a3549 1028674a953 98a35420176 "
        "869543012a7 a9743512068 34529a68701 4a392087615 "
        "534a1976820 6780a135492 7561029438a"
    ),
    12: (
        "0216789ab345 210786ab9453 10289b34a567 9ab354120678 "
        "ab9543201786 67a435b92801 453ba9687012 5349ba876120 "
        "b95a01768234 3860274159ba 748162053ba9 867210534a9b"
    ),
    13: (
        "021678abc3459 210786c9b453a 1028ab34957c6 9ab3542108c67 "
        "c9a543021768b b674359a2c801 4b3a9c6870125 549bca8762013 "
        "ac59b07681342 78c2615039ba4 3560271c4ba98 678c12435a9b0 "
        "834109b5a627c"
    ),
    14: (
        "021678bcd3459a 210786d9b453ac 1028ab3495cd76 9ab354120d7c68 "
        "c7a5432016d8b9 79d435ab2c6180 bc3ad968710425 35cb9a876210d4 "
        "a49dbc76803251 8d62c14539ba07 687c0d534ba912 d68027c15a9b43 "
        "4351609da827cb 5b49120ac7863d"
    ),
    15: (
        "021678cde3459ab 2107d6eab4c3589 10286dabc53e794 9ab354012edc867 "
        "abe543190c7d628 bcd4352098e617a 3d5e9c687204ab1 e3c9ba876d10452 "
        "de3ac9768152b40 c562874ed9ba013 784de05c1ba9236 678c1ed24a9b305 "
        "547b0293a681ced 4690a1b53728edc 89a12b345067dce"
    ),
}
REDUCED_COUNTS = {2: 1, 3: 1, 4: 4, 5: 56, 6: 9408}


def require(ok, message):
    if not ok:
        raise AssertionError(message)


def heterogeneous_caps(n):
    return tuple(Fraction(n + i + 1, 2 * n + 1) for i in range(n))


def is_transversal(square, columns):
    n = len(square)
    return (len(set(columns)) == n
            and len({square[i][j] for i, j in enumerate(columns)}) == n)


def latin_square(n):
    square = tuple(tuple(int(symbol, 16) for symbol in row) for row in WITNESSES[n].split())
    require(len(square) == n and all(len(row) == n for row in square), "shape")
    for line in square + tuple(zip(*square)):
        require(sorted(line) == list(range(n)), f"invalid Latin square of order {n}")
    return square


def witness(n):
    square = latin_square(n)
    # The base transversal is the diagonal. In the cyclic order-five square
    # column 2*i mod 5 gives a second transversal fixing row 0. Assign the
    # smallest caps to rows 1,2,3,4 in this case.
    order = (1, 2, 3, 4, 0) if n == 5 else tuple(range(n))
    if n == 5:
        blocks = ((1, 2, 3, 4),)
        alt = [(2 * i) % n for i in range(n)]
        alt[0] = 1  # A different choice here would leave column 0 empty.
    else:
        q = 1 if n == 6 else n // 3
        blocks = tuple((3 * j, 3 * j + 1, 3 * j + 2) for j in range(q))
        alt = [0] * n  # Unused rows would abandon their own column.
        for a, b, c in blocks:
            alt[a], alt[b], alt[c] = b, c, a
    if n >= 9:
        for block in blocks:
            require({square[i][j] for i in block for j in block} == set(block),
                    f"invalid diagonal subsquare at n={n}, rows={block}")
        require(all(square[i][i] == i for i in range(3*len(blocks), n)), "invalid singleton")
    require(all(i != j for i, j in enumerate(alt)), "repeated cell in a row")
    return square, order, blocks, alt


def check_witness(n):
    square, order, blocks, alt = witness(n)
    wins = set()
    for bits in product((0, 1), repeat=n):
        columns = tuple(alt[i] if b else i for i, b in enumerate(bits))
        if is_transversal(square, columns):
            wins.add(frozenset(i for i, b in enumerate(bits) if b))
    expected = {frozenset(i for block in chosen for i in block)
                for size in range(len(blocks) + 1) for chosen in combinations(blocks, size)}
    require(wins == expected, f"unexpected switch sets at n={n}")

    for caps in ((Fraction(1, 2),) * n, heterogeneous_caps(n)):
        m = dict(zip(order, caps))
        probability = sum(prod(1 - m[i] if i in switched else m[i] for i in range(n))
                          for switched in wins)
        odds = [(1 - p) / p for p in caps]
        width = 4 if n == 5 else 3
        count = 1 if n in (5, 6) else n // 3
        formula = prod(caps) * prod(1 + prod(odds[i:i + width])
                                    for i in range(0, count * width, width))
        require(probability == formula, f"weighted mismatch at n={n}, caps={caps}")
    print(f"n={n}  successful choices={len(wins)}/{2**n}  heterogeneous P={probability}")


def reduced_squares(n):
    """Generate each Latin square with identity first row and column once."""
    rows = [tuple(range(n))]
    occupied = [{j} for j in range(n)]
    options = [[] for _ in range(n)]
    for row in permutations(range(n)):
        options[row[0]].append(row)

    def fill():
        i = len(rows)
        if i == n:
            yield tuple(rows)
            return
        for row in options[i]:
            if any(x in occupied[j] for j, x in enumerate(row)):
                continue
            rows.append(row)
            for j, x in enumerate(row):
                occupied[j].add(x)
            yield from fill()
            for j, x in enumerate(row):
                occupied[j].remove(x)
            rows.pop()

    yield from fill()


def check_reduced(n):
    # Row, column and symbol permutations preserve two-list compatibility
    # and support sizes. Row relabeling also permutes the caps, so we allow
    # the best possible assignment of the caps to a switch of given size.
    column_orders = tuple(permutations(range(n)))
    total = nonempty = pairs = 0
    min_distance = n + 1
    for square in reduced_squares(n):
        total += 1
        ts = [t for t in column_orders if is_transversal(square, t)]
        nonempty += bool(ts)
        pairs += len(ts) * (len(ts) - 1) // 2
        for index, base in enumerate(ts):
            others = ts[index + 1:]
            supports = [frozenset(i for i in range(n) if t[i] != base[i]) for t in others]
            for support in supports:
                min_distance = min(min_distance, len(support))
            # A triple fits two-cell lists iff at every row where both
            # alternatives differ from the base, they choose the same cell.
            for j, k in combinations(range(len(others)), 2):
                common = supports[j] & supports[k]
                require(common, f"disjoint switches at n={n}")
                require(any(others[j][i] != others[k][i] for i in common),
                        f"three transversals fit two-cell lists at n={n}")
    require(total == REDUCED_COUNTS[n], f"incomplete enumeration at n={n}")
    if n == 2:
        require(nonempty == 0, "unexpected order-two transversal")
        print(f"n=2  reduced={total}  no transversal")
        return
    require(min_distance == (4 if n == 5 else 3), f"minimum distance at n={n}")
    # With just two successes differing on S, the larger normalized mass
    # plus the smaller is at most 1 + product(odds[i] for i in S).
    # The maximum uses the smallest possible S and the largest odds.
    print(f"n={n}  reduced={total}  with transversal={nonempty}  pairs={pairs}"
          f"  max on two-cell lists=2  min distance={min_distance}")


if __name__ == "__main__":
    print("Witnesses with uniform caps and m_i=(n+i+1)/(2n+1), 0 <= i < n")
    for size in range(3, 16):
        check_witness(size)
    print("Exhaustive reduced-square check")
    for size in range(2, 7):
        check_reduced(size)
    print("All checks passed.")
