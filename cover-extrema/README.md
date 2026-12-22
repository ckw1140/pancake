# Weighted exact covers and Latin transversals

[Research index](../README.md) · [Read the 10-page note](cover-extrema.pdf) · [TeX source](note.tex) · [Reproduced output](checked.txt) · [4-page addendum](addendum/cover-update.pdf)

**Research draft · 23 December 2026 · Extremal combinatorics**

How many transversals can survive if only two cells per row of a Latin square remain available? A transversal uses every row, column and symbol once. Allow both the square and the lists to vary. Theorem 3.1 gives a maximum of $2^{\lfloor n/3\rfloor}$ for $n\ge 3$ except at $n=6$, where it gives **two**. Order two gives zero. A particular square can have fewer.

## Addendum to Sections 4 and 7

The [literature update](addendum/README.md) separates prior results from two refinements. The original manuscript and its Section 3 result above are unchanged.

| Original problem | Refinement in the addendum |
| --- | --- |
| §4 · Addition tables with the diagonal retained | Page 2 applies Nedev’s bound for balanced sets. Modulo 109, the earlier upper bound of 8,192 transversals becomes an exact maximum of 4,096. |
| §7 · Independent edge colors with a probability cap | Page 3 bounds switches by counting the colors they affect. It gives exact probabilities for all four admissible degrees on six vertices. |

Page 3 also compares the one-spare formula in §6 with a bound based on row norms for a $6\times 7$ matrix.

## From exact covers to transversals

Sections 3–4 of [From local obstructions to exact structure](../transferable-lemmas/README.md) give a probability bound for exact covers. Here each cell covers a column and a symbol. Lemma 2.1 identifies the disjoint groups of rows that can switch independently from a reference cover. Corollary 2.2 keeps track of how many rows each switch must change. Neither argument assumes the [pancake sorting conjecture](../pancake-sorting/README.md).

Consider the order-three example from [the Latin square test](check_latin.py). The **bold** entries are the two allowed cells in each row.

| Row | Column 0 | Column 1 | Column 2 |
| --- | --- | --- | --- |
| 0 | **0** | **2** | 1 |
| 1 | 2 | **1** | **0** |
| 2 | **1** | 0 | **2** |

Choosing columns $(0,1,2)$ gives symbols $(0,1,2)$. Choosing $(1,2,0)$ gives $(2,0,1)$. Every mixed choice repeats a column. All three rows therefore switch together, giving two transversals among eight choices.

At order six, two disjoint three-row switches cannot coexist. The proof in Section 3 counts the cells available to a second switch. The weighted version also allows independent draws with different per-row probability caps $m_i\in[1/2,1]$ and arbitrary initial support.

## What to read

| Sections | Results |
| --- | --- |
| 1–2 | Prior matrix bounds, the switching proof, minimum change and sorted groups |
| 3 | Sharp Latin transversal probability for all orders, with explicit small examples |
| 4 | Prescribed diagonal retention on addition tables of vector spaces |
| 5–6 | Exact optima with spare resources, rectangular tensors, one-spare fast formula and variable-surplus complexity |
| 7 | Sharp weighted proper edge colorings at every order divisible by four and every admissible cubic order |
| 8 | Finite comparison for the question of Dai, Divoux and Kelly, plus the cubic count from the Bessy–Havet bound |
| 9 | Relation to 2-SAT, distinct permanent conventions and scope of checks |

## Literature and limits

The note makes no claim of priority. The original draft reports searches of the public web and arXiv on 23 December 2026 covering bounded-entry permanents, prescribed row and hyperplane sums, fully indecomposable blocks, weighted systems of distinct representatives, isolated 2-CNF solutions, Latin transversals, orthogonal trades and regular graph edge colorings. The bibliography records the sources used. Equivalent results with different terminology may exist.

The ordinary square matrix bound is a short consequence of earlier results after row extremization. Pitman's criterion for binary formulas already supplies a route to the count bound and the weighted estimate. The Latin construction uses earlier results on disjoint subsquares. The proof for addition tables includes its own determinant argument and credits the prior prime-order distance bound.

The graph question in [Dai, Divoux and Kelly, p. 4](https://doi.org/10.37236/14339) allows all simple regular graphs. The comparison uses three copies of the complete graph on four vertices versus two copies of the complete bipartite graph with three vertices on each side. This finite comparison at degree three is consistent with their asymptotic theorem. The ordinary three-color count and the weighted problem with caps of at least one half have different hypotheses.

## Reproduce

From the repository root, `make check-cover` runs the five original scripts and compares their combined output with [checked.txt](checked.txt). Run `make cover` to rebuild the original PDF. The scripts use standard Python 3.8 or later with assertions enabled.

For the [addendum](addendum/README.md#reproduce), use `make check-cover-update` and `make cover-update`. Its [expected output](addendum/results.txt) is archived separately.

| Script | Cases checked |
| --- | --- |
| [Latin squares](check_latin.py) | All 9,470 reduced squares of orders 2–6 and explicit constructions for orders 3–8 |
| [Addition tables](check_diagonal.py) | All 15 transversals of cyclic order 5 and 37,851 of order 11, plus selected finite-field constructions |
| [Rectangular covers](check_rectangular.py) | 1,291 systems of distinct representatives, 1,260 bundle instances and five one-row checks |
| [Tensors](check_tensor.py) | 130 ratio cases across six shapes, testing whether selected coordinates are distinct on each axis |
| [Edge colorings](check_coloring.py) | Three small cubic graphs and 22 weighted constructions |

To run individual checks from this directory, use the following commands.

```sh
python3 -B check_latin.py
python3 -B check_diagonal.py
python3 -B check_rectangular.py
python3 -B check_tensor.py
python3 -B check_coloring.py
```

Each script checks finite cases with exact arithmetic. The tensor tests import the formula from the rectangular script. The proofs in the note do not require the scripts. The tests cover only the families listed above.

Build the PDF with XeLaTeX and a standard TeX Live installation including fontspec, amsthm, booktabs, titlesec, fancyhdr and hyperref.

```sh
xelatex -halt-on-error -interaction=nonstopmode -jobname=cover-extrema note.tex
xelatex -halt-on-error -interaction=nonstopmode -jobname=cover-extrema note.tex
```
