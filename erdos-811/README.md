# A rainbow triangle and four-cycle sharing one vertex

[10-page paper](nearly-balanced.pdf) · [TeX](nearly-balanced.tex) · [Korean verification guide](README.ko.md) · [Research index](../README.md) · [Integer checker](verify_811_c3_c4.py) · [Certificate](cert_811_c3_c4.json) · [Expected output](checked.txt)

**Erdős problem #811, case `Core6_222224` · Research draft of 30 December 2026 · Awaiting independent peer review**

For exact balance see [Rainbow triangles and four-cycles](rainbow-cycles.md) · [12-page paper](rainbow-cycles.pdf) · [TeX](rainbow-cycles.tex). It gives at least 217 possible centres at order 414 and also treats vertex-disjoint cycles. This paper gives a copy count under a weaker degree condition.

The seven edges are those of $xuvx$ and $xyzwx$. All six vertices must be distinct, and all seven edge colours must differ. The other edges have no restrictions. Removing the unique vertex of degree four leaves a three-vertex path and a single edge. This distinguishes the graph from two vertex-disjoint cycles.

For $n\ge 10^{150}$ put $d=n/7$. The [theorem on page 1](nearly-balanced.pdf#page=1) gives at least $10^{-500}n^6$ ordered copies in every seven-colouring of $K_n$ in which each vertex has degree at least $(1-10^{-150})d$ in each colour. In a balanced colouring with $n=7t+1$ the degree is $t=(1-1/n)d$, so this gives an affirmative answer for this graph. The [general classification](https://www.erdosproblems.com/811) remains open. The [cited seven-edge census](https://github.com/6l5uar/erdos-811/blob/5db4b4afd3ff44381bc9bcc787006103b23d3dde/research/v1_5/README.md) lists this case as open at that revision. No priority claim is made.

## What was checked

[Page 10 of the paper](nearly-balanced.pdf#page=10) reports the results for the certificate in this repository. The earlier draft came without its program and certificate. We reconstructed both from the finite lemma. The table compares the reported counts from the earlier run with our verified counts. The branching choices in the original run are unknown.

| Quantity | Earlier draft | This certificate |
| --- | ---: | ---: |
| Marked permutations | 35,280 | 35,280 |
| Pairs with disjoint required and forbidden triples | 24,255 | 24,255 |
| Groups after forgetting cycle orientations | 11,977 | 11,977 |
| Root cases | 8 | 8 |
| Leaves | 1,102 | 1,194 |
| Block inequalities | 1,151,688 | 1,250,077 |
| Individual permutation inequalities | 1,793,075 | 1,944,244 |
| Largest absolute coefficient | 65,582 | 97,633 |

The [checker](verify_811_c3_c4.py) enumerates all marked permutations and derives the possible marked cycle types. It checks the five extra cases for type $(2,5)$ against all 150 ordered pairs of witnesses, including repetitions. At a branch, inclusion of a triple removes only permutations forbidding it. Exclusion removes only those requiring it. Hence the actual support survives on one path.

Each leaf supplies the 147 entries of an antisymmetric array indexed by $c<g$ and $h$. The checker tests inequality (1) on **every surviving permutation**. It also compares the minimum with the sum of the separate minima over cycle orientations. A [switch block](../transferable-lemmas/switch_blocks/README.md) on an odd cycle reverses it. On an even cycle of length at least four, both alternating blocks must switch together to preserve its undirected edges. The direct test covers both cases independently of this shortcut.

The proof needs a coefficient bound of $10^5$. Even at that limit the weighted sum is at most $147\cdot10^5\cdot10^{-76}<10^{-57}$, contradicting the remaining fixed-point mass. The [rational checks](check_bounds.py) test this margin and the estimates in §§5–9. The reduction from large colourings and the structural arguments are mathematical arguments in the note. The checks do not constitute a formal proof or peer review.

## Reproduce

From the repository root, run `make nearly-balanced` to build the paper with pdfLaTeX. Run `make check-811` to check both papers. To reproduce [the saved output](checked.txt) for this paper alone, use Python 3.10 or later with the standard library.

```sh
python3 -I -B erdos-811/verify_811_c3_c4.py
python3 -I -B erdos-811/check_bounds.py
```

The JSON is a list of eight trees in the order of the table on [page 3](nearly-balanced.pdf#page=3), expanding the second row in the order of the five subcases on that page. A branch is `[triple_index, present, absent]`. Triples and colour pairs use zero-based lexicographic order. At a leaf the last index $h$ varies fastest.

### Optional certificate search

[The generator](generate.py) was run with NumPy 1.26.4 and SciPy 1.14.0. It maximizes fixed-point mass subject to exact symmetry and total mass at most one. If the relaxation allows positive mass, the search splits on a triple with large conflicting weights. Otherwise it tries integer multiples of a dual vector and subdivides further if needed. Only the integer checker establishes validity. Different solver versions may produce different trees.

```sh
mkdir -p build
python3 -B erdos-811/generate.py > build/811-trial.json
python3 -I -B erdos-811/verify_811_c3_c4.py build/811-trial.json
```
