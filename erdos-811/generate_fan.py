"""Optional SciPy search for the Lemma 1 trees. Verify the JSON separately."""

import contextlib
import sys

import numpy as np
from scipy.optimize import linprog
from scipy.sparse import bmat, csr_matrix

from generate import lp_data, mask, write_tree
from verify_811_c3_c4 import C, PAIRS, TRIPLES, enumerate_blocks
from verify_811_fan_59 import S, roots


def unrestricted():
    """Nonnegative matrices Z[c,g,h] with constant row and column sums per c.

    Each matrix is a scaled doubly stochastic matrix, hence a mixture of
    arbitrary permutations. Only row 0 is needed to measure its total mass.
    """
    index = np.arange(7**3).reshape(7, 7, 7)
    equations = []
    mass = np.zeros(7**3)
    for c, g in PAIRS:
        for h in C:
            row = np.zeros(7**3)
            row[index[c, g, h]] = 1
            row[index[g, c, h]] = -1
            equations.append(row)
    for grid in index:
        mass[grid[0]] = 1
        for line in [*grid[1:], *grid.T[1:]]:
            row = np.zeros(7**3)
            row[grid[0]] = -1
            row[line] += 1
            equations.append(row)
    return csr_matrix(equations), mass


def search(blocks, z, mass):
    rows = [(b.c, p, mask(b.required), mask(b.forbidden))
            for b in blocks for p in b.members]
    matrix, _ = lp_data(rows)
    bits = np.arange(len(TRIPLES))
    required = (np.array([r for _, _, r, _ in rows])[:, None] >> bits) & 1
    forbidden = (np.array([f for _, _, _, f in rows])[:, None] >> bits) & 1

    def split(ids):
        # Maximize the fraction alpha on the surviving pairs, allowing
        # arbitrary permutations for the rest, subject to exact symmetry.
        a = matrix[ids]
        eq = bmat([[a.T, z[:147]], [None, z[147:]]], format="csr")
        objective = np.r_[-np.ones(len(ids)), np.zeros(len(mass))]
        res = linprog(objective, A_eq=eq, b_eq=np.zeros(eq.shape[0]),
                      A_ub=np.r_[np.ones(len(ids)), mass][None, :], b_ub=[1],
                      method="highs-ds", options={"presolve": False})
        if not res.success:
            raise RuntimeError(res.message)
        alpha = -res.fun
        # The rescaled dual scores are >= 1 on survivors and >= -alpha/(1-alpha)
        # everywhere. Rounding six summands can cost at most three units.
        scale = S + 3
        if alpha < 1 and alpha / (1 - alpha) <= (13*S - 3) / scale:
            v = -res.eqlin.marginals[:147] / (1 - alpha)
            return np.rint(scale * v).astype(np.int64).tolist()

        weights = res.x[:len(ids)]
        joint = (weights @ required[ids]) * (weights @ forbidden[ids])
        i = int(joint.argmax())
        if joint[i] <= 1e-15:
            raise RuntimeError(f"No conflict at alpha={alpha}")
        return [i, split(ids[forbidden[ids, i] == 0]), split(ids[required[ids, i] == 0])]

    return split(np.arange(len(rows)))


if __name__ == "__main__":
    with contextlib.redirect_stdout(sys.stderr):
        blocks = enumerate_blocks()
    z, mass = unrestricted()
    trees = []
    for i, (keep, _) in enumerate(roots(blocks), 1):
        trees.append(write_tree(search(keep, z, mass)))
        print(f"Tree {i} generated", file=sys.stderr)
    print("[\n" + ",\n".join(trees) + "\n]")
