"""Construct disjoint switches with prescribed uncovered points in F_p^d."""

from itertools import islice, product


def line_cycles(p, cycles, holes):
    """Move the one or two unused labels of a certified line packing to holes."""
    unused = sorted(set(range(p)).difference(*cycles))
    assert len(unused) == len(holes) in (1, 2)
    a = 1
    if len(unused) == 2:
        a = (holes[1] - holes[0]) * pow(unused[1] - unused[0], -1, p) % p
    b = holes[0] - a * unused[0]
    for c in cycles:
        yield tuple((a*x + b) % p for x in c)


def coordinates(p, d, holes):
    """Split a point into (base, height) so the holes have distinct heights."""
    for v in product(range(p), repeat=d):
        if not any(v):
            continue
        heights = [sum(a*x for a, x in zip(v, point)) % p for point in holes]
        if len(set(heights)) == len(holes):
            break
    else:
        raise ValueError("No separating linear functional")
    i = next(j for j, a in enumerate(v) if a)
    inv = pow(v[i], -1, p)
    w = v[:i] + v[i+1:]
    missing = {z: point[:i] + point[i+1:] for point, z in zip(holes, heights)}

    def join(base, z):
        x = (z - sum(a*y for a, y in zip(w, base))) * inv % p
        return base[:i] + (x,) + base[i:]

    return missing, join


def lift(p, cycles, d, holes):
    """Use the note's line packing of g-cycles, with one or two labels unused.

    Under the hypotheses in Section 4, holes may be any p**d mod g distinct
    points (tuples of d residues). Yield cycles of points, not row masks.
    """
    g = len(cycles[0])
    assert len(set(holes)) == len(holes) == pow(p, d, g)
    if d == 1:
        for c in line_cycles(p, cycles, [x for x, in holes]):
            yield tuple((x,) for x in c)
        return

    missing, join = coordinates(p, d, holes)
    r = pow(p, d-1, g)
    extra = (p % g) * r >= g
    # Reserve r vertical lines and, in case of overflow, one more for a cycle.
    free = (y for y in product(range(p), repeat=d-1) if y not in missing.values())
    bases = list(islice(free, r + extra))
    assert len(bases) == r + extra
    unavailable = [[missing[z]] if z in missing else [] for z in range(p)]
    labels = sorted([*missing, *cycles[0]]) if extra else sorted(missing)
    for j, y in enumerate(bases):
        vertical = [cycles[0]] if j == r else line_cycles(p, cycles, labels[j::r])
        for c in vertical:
            for z in c:
                unavailable[z].append(y)
            yield tuple(join(y, z) for z in c)

    for z, excluded in enumerate(unavailable):
        for c in lift(p, cycles, d-1, excluded):
            yield tuple(join(y, z) for y in c)
