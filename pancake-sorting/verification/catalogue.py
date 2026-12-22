"""Independent check of the local coordinate-to-template reduction in §§5–6.

Uses only cases.tsv. See VERIFICATION.md for the coordinate bound.
The input rules assume the two saturation consequences stated there.
Row execution and stationarity are separate obligations.
"""
import csv
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import permutations, product
from pathlib import Path

if not __debug__:
    raise SystemExit("Assertions must be enabled.")

SOURCE = Path(__file__).resolve().parent
MAX_BLOCK = 12  # Three free anchors with block gaps capped at four.
R = 3 * MAX_BLOCK + 2
B = (0, 0)
X, Y, A, C = ((0, i) for i in (-2, 2, -1, 1))
PREDECESSORS = [(0, i) for i in range(-R, R+1) if i != 0]
CENTERS = [(0, i) for i in range(-R, R+1) if i % 3 == 0]
CENTERS += [(1, 0), (-1, 0)]  # partner at +1 / -1 with both external phases
PREDECESSORS += [(1, 0), (-1, 0)]


def signed(x):
    return (x > 0) - (x < 0)


def marked(p):
    line, x = p
    if line == 0:
        return abs(x) % 3 == 2
    # If partner at +1, then flanks -1,+2 are marked. Reflect for -1.
    return x % 3 == (-line) % 3


def adjacent(p, q):
    return p[0] == q[0] and abs(p[1] - q[1]) == 1


def inward(mark):
    assert mark[0] == 0 and marked(mark)
    return 0, mark[1] - signed(mark[1])


def partner(point):
    assert not marked(point)
    line, i = point
    if line == 0:
        assert abs(i) >= 3
    candidates = [q for q in [(line, i-1), (line, i+1)] if not marked(q)]
    assert len(candidates) == 1
    return candidates[0]


def decompose(vertices, arrows):
    # Reject loops, repeated sources, repeated targets and cycles.
    nxt = dict(arrows)
    incoming = {b for _, b in arrows}
    assert len(nxt) == len(incoming) == len(arrows)
    paths = []
    for v in sorted(vertices - incoming):
        word = [v]
        while v in nxt:
            v = nxt[v]
            word.append(v)
        paths.append(tuple(word))
    assert sum(map(len, paths)) == len(vertices)
    return tuple(paths)


def canon(arrows, paths):
    # Canonical label of directed P edges plus undirected disjoint Q paths.
    flat = [v for path in paths for v in path]
    idx = {v: i for i, v in enumerate(flat)}
    assert len(flat) == len(idx)
    edges = tuple(sorted((idx[a], idx[b]) for a, b in arrows))
    return canonical(tuple(map(len, paths)), edges)


@lru_cache(None)
def canonical(lengths, edges):
    words = []
    i = 0
    for length in lengths:
        words.append(tuple(range(i, i+length)))
        i += length
    shape = tuple(sorted(lengths))
    options = []
    for order in permutations(words):
        if tuple(map(len, order)) != shape:
            continue
        for reoriented in product(*[(w, tuple(reversed(w))) for w in order]):
            idx = {v: k for k, v in enumerate(sum(reoriented, ()))}
            options.append(tuple(sorted((idx[a], idx[b]) for a, b in edges)))
    return shape, min(options)


def main():
    catalogue = defaultdict(set)
    records = {}
    with (SOURCE / "cases.tsv").open(encoding="utf-8", newline="") as f:
        for record in csv.DictReader(f, delimiter="\t"):
            units = record["units"].split()
            paths = record["paths"].split()
            letters = "".join(paths)
            assert len(letters) == len(set(letters)) and sorted(letters) == sorted("".join(units))
            arcs = [(a, b) for u in units for a, b in zip(u, u[1:])]
            assert sorted(b for a, b in arcs) == sorted(x for path in paths for x in path[1:-1])
            catalogue[canon(arcs, paths)].add(record["case"])
            records[record["case"]] = record
    assert len(records) == 17

    good = Counter()
    common = Counter()
    excluded = Counter()
    extension = Counter()
    blocked_extension = Counter()

    def check(name, arcs, absorb, ordinary=None):
        # Directly form the Q paths using the one long gap, all absorbed marks,
        # then each ordinary pair met by a named unmarked point. All Q edges are
        # directed left to right only to recover their path components.
        vertices = {v for pair in arcs for v in pair} | {A, B, C}
        assert {v for v in vertices if marked(v)} == set(absorb)
        edges = {(A, B), (B, C)}
        for m in absorb:
            q = inward(m)
            edges.add(tuple(sorted((m, q))))
            vertices.add(q)
        for p in tuple(vertices - {A, B, C} - set(absorb)):
            q = partner(p)
            edges.add(tuple(sorted((p, q))))
            vertices.add(q)
        paths = decompose(vertices, edges)
        assert all(len(path) >= 2 for path in paths)
        assert {p for path in paths for p in path[1:-1]} == {b for a, b in arcs}
        units = decompose(vertices, arcs)
        code = canon(arcs, paths)
        # Ensure the expected table name is recovered from the actual unlabeled graph.
        assert catalogue[code] == {name}, (name, catalogue[code], units, paths)
        # The four exceptional cases need the actual semantic letter names
        # used in §§5–6 as well as an abstract graph isomorphism.
        if name in ("F", "A", "B12", "B3"):
            mapping = {"a": A, "b": B, "c": C}
            if name == "F":
                mapping.update(x=X, y=Y, d=ordinary, e=partner(ordinary))
            else:
                w, (v, r) = arcs[0][0], arcs[1]
                u = (0, 2*r[1]-w[1])
                mapping.update(w=w, r=r, u=u)
                if name == "A":
                    mapping.update(a=v, c=(0, -v[1]))
                else:
                    assert arcs[2][0] == u
                    t = arcs[2][1]
                    mapping.update(v=v)
                    if name == "B3":
                        mapping.update(a=t, c=(0, -t[1]))
                    else:
                        mapping.update(t=t, f=(0, 2*t[1]-v[1]))
            assert len(mapping) == len(vertices) and set(mapping.values()) == vertices
            data = records[name]
            wanted_p = {(mapping[x], mapping[y]) for word in data["units"].split()
                        for x, y in zip(word, word[1:])}
            wanted_q = {tuple(sorted((mapping[x], mapping[y]))) for word in data["paths"].split()
                        for x, y in zip(word, word[1:])}
            assert wanted_p == set(arcs) and wanted_q == edges
        has_common = any(adjacent(a, b) for a, b in arcs)
        if has_common:
            assert name in ("1c", "2f")
            common[name] += 1
        else:
            good[name] += 1
        if ordinary is None:
            return
        left, right = sorted((ordinary, partner(ordinary)))
        assert (left, right) in paths
        line = left[0]
        z = (line, left[1]-1)
        h = (line, right[1]+1)
        assert marked(z) and marked(h)
        if z in vertices or h in vertices:
            assert z in absorb or h in absorb
            blocked_extension[name] += 1
            return
        ext_arcs = arcs + [(z, right), (h, left)]
        ext_vertices = vertices | {z, h}
        ext_edges = edges | {(z, left), (right, h)}
        ext_paths = decompose(ext_vertices, ext_edges)
        ext_units = decompose(ext_vertices, ext_arcs)
        assert (z, left, right, h) in ext_paths
        assert {p for path in ext_paths for p in path[1:-1]} == {b for a, b in ext_arcs}
        reduced_units = sorted(tuple(v for v in path if v not in {z, h}) for path in ext_units)
        assert reduced_units == sorted(units)
        assert not any(adjacent(a, b) for a, b in ext_arcs[-2:])
        extension[name] += 1

    # F after saturation. d is external or a center other than b.
    for d in CENTERS:
        if d != B:
            check("F", [(X, C), (Y, A), (d, B)], [X, Y], d)

    # Nonfacing. w runs over the principal coordinates or an external
    # unmarked point. At the second stage v is subject only to the P-line and
    # no-common-adjacency requirements. Stage three uses saturation.
    for w in PREDECESSORS:
        if w in (A, C):
            excluded["w=central neighbor"] += 1
            continue
        arcs1 = [(w, B)]
        if not marked(w):
            check("0", arcs1, [], w)
            continue
        r = inward(w)
        near_w = r in (A, C)
        u = (0, 2*r[1]-w[1])
        for v in PREDECESSORS + [B]:
            if v in (w, r):
                excluded["v=w or v=r"] += 1
                continue
            arcs2 = arcs1 + [(v, r)]
            if not marked(v):
                if v == B:
                    check("1c" if near_w else "1e", arcs2, [w])
                elif v == u:
                    assert adjacent(v, r)
                    excluded["v=u (common)"] += 1
                elif v in (A, C):
                    check("1b" if near_w else "A", arcs2, [w])
                else:
                    check("1a" if near_w else "1d", arcs2, [w], v)
                continue
            t = inward(v)
            near_v = t in (A, C)
            f = (0, 2*t[1]-v[1])
            assert len({w, r, v, t}) == 4 and (u == f) == (near_w and near_v)
            for d in CENTERS:
                arcs3 = arcs2 + [(d, t)]
                if near_w and near_v:
                    code = "2f" if d == B else "2e"
                elif d == f:
                    assert adjacent(d, t)
                    excluded["d=f (common)"] += 1
                    continue
                elif near_w:
                    code = "2d" if d == B else "2c"
                elif near_v:
                    code = "B3" if d == u else "2g"
                else:
                    code = "2b" if d == B else "B12" if d == u else "2a"
                check(code, arcs3, [w, v], d if d not in (B, u, f) else None)

    assert set(good) == set(records) - {"1c", "2f"}
    assert set(common) == {"1c", "2f"}
    assert (sum(good.values()), sum(common.values())) == (18302, 4)
    assert (sum(extension.values()), sum(blocked_extension.values())) == (15826, 1202)
    assert excluded == {"w=central neighbor": 2, "v=w or v=r": 52,
                        "v=u (common)": 24, "d=f (common)": 648}
    print("Local coordinates: 18,302 assignments agree with the table.")
    print("Only 1c and 2f require a common adjacency. Quartet expansions checked: 15,826.")


if __name__ == "__main__":
    main()
