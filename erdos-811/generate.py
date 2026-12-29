"""Optional search for a certificate. Verification never imports NumPy or SciPy.

Usage: python3 generate.py > /tmp/trial.json
The search order can vary by solver version. Always run the integer checker.
"""

from itertools import permutations
import json
import sys

import numpy as np
from scipy.optimize import linprog
from scipy.sparse import csr_matrix

from verify_811_c3_c4 import (C, PAIRS, TRIPLES, TYPES, REP, EXTRAS,
                              conditions, cycles, marked_type)

BIT = {t: 1 << i for i, t in enumerate(TRIPLES)}


def mask(triples):
    return sum(BIT[t] for t in triples)


def candidates():
    for p in permutations(C):
        parts = cycles(p)
        for c in C:
            r, f = conditions(c, p)
            if not r & f:
                yield c, p, marked_type(c, parts), mask(r), mask(f)


def lp_data(rows):
    # Each marked permutation gives six signed off-diagonal entries.
    offset = {pair: 7 * i for i, pair in enumerate(PAIRS)}
    indices = [[offset[min(c, g), max(c, g)] + p[g] for g in C if g != c]
               for c, p, *_ in rows]
    signs = [[1 if c < g else -1 for g in C if g != c] for c, *_ in rows]
    matrix = csr_matrix((np.ravel(signs), np.ravel(indices), np.arange(0, len(rows)*6+1, 6)),
                        shape=(len(rows), 147))
    rhs = np.array([int(p[c] == c) for c, p, *_ in rows])
    return matrix, rhs


def as_integers(b, matrix, rhs):
    """Try small multiples of a candidate dual vector. Test (1) exactly."""
    peak = max(1, max(abs(b)))
    for scale in range(1, int(100_000 / peak) + 1):
        v = b * scale
        rounded = np.rint(v)
        if max(abs(rounded - v)) > 1e-5:
            continue
        out = rounded.astype(np.int64)
        if np.all(matrix @ out >= rhs):
            return out.tolist()
    return None


def search(rows):
    required = np.array([r for *_, r, f in rows], dtype=np.int64)
    forbidden = np.array([f for *_, r, f in rows], dtype=np.int64)
    matrix, rhs = lp_data(rows)

    def split(ids):
        # Primal relaxation: maximize fixed mass with exact symmetry and
        # total mass at most one. Only the final integer vectors are trusted.
        a, m = matrix[ids], rhs[ids]
        res = linprog(-m, A_eq=a.T, b_eq=np.zeros(147),
                      A_ub=np.ones((1, len(ids))), b_ub=[1],
                      method="highs-ds", options={"presolve": False})
        if not res.success:
            raise RuntimeError(res.message)
        if -res.fun < 1e-8:
            leaf = as_integers(-res.eqlin.marginals, a, m)
            if leaf is not None:
                return leaf
            # Denominator too large. Split by conflicting row counts.
            weights = np.ones(len(ids))
            support = ids
        else:
            # Prefer conflicts with large mass on both sides.
            support = ids[res.x > 1e-9]
            weights = res.x[res.x > 1e-9]
        bits = np.arange(35)[None, :]
        left = weights @ ((required[support, None] >> bits) & 1)
        right = weights @ ((forbidden[support, None] >> bits) & 1)
        i = int(np.argmax(left * right))
        if left[i] * right[i] <= 0:
            raise RuntimeError("No separating vector or conflict found")
        return [i, split(ids[(forbidden[ids] & (1 << i)) == 0]),
                split(ids[(required[ids] & (1 << i)) == 0])]

    for j, rep in enumerate(REP):
        r, f = conditions(0, rep)
        for extra in EXTRAS if j == 1 else [set()]:
            indices = np.flatnonzero(((required & mask(f)) == 0)
                                     & ((forbidden & mask(r | extra)) == 0))
            keep = [i for i in indices if rows[i][2] not in TYPES[:j]
                    and (j != 3 or rows[i][2].count(1) == 1)]
            yield split(np.array(keep))


def write_tree(node, level=1):
    # One leaf per line keeps all 147 coefficients together in a diff.
    indent = "  " * level
    if len(node) == 147:
        return indent + json.dumps(node, separators=(",", ":"))
    k, yes, no = node
    return (f"{indent}[{k},\n{write_tree(yes, level+1)},\n"
            f"{write_tree(no, level+1)}\n{indent}]")


if __name__ == "__main__":
    trees = list(search(list(candidates())))
    sys.stdout.write("[\n" + ",\n".join(map(write_tree, trees)) + "\n]\n")
