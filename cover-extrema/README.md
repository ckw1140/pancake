# Weighted exact covers and Latin transversals

[Research index](../README.md) · [Read the 10-page note](cover-extrema.pdf) · [TeX source](note.tex) · [Reproduced output](checked.txt) · [4-page addendum](addendum/cover-update.pdf)

**Research draft · 23 December 2026 · Extremal combinatorics**

How many transversals can survive if only two cells per row of a Latin square remain available? A transversal uses every row, column and symbol once. Allow both the square and the lists to vary. Theorem 3.1 gives a maximum of $2^{\lfloor n/3\rfloor}$ for $n\ge 3$ except at $n=6$, where it gives **two**. Order two gives zero. A particular square can have fewer.

The [six-page preprint on rectangular permanents](../rectangular-permanents/rectangular-permanents.pdf) expands [§§5–6](../rectangular-permanents/sections.tex) and proves strong NP-completeness at the fixed threshold 2. With all six row sums equal to two and entries in $[0,1]$, one extra column raises the maximum from **8** to **12**. See the [optimizer and tests](../rectangular-permanents/README.md#reproduce).

## Addendum to Sections 4 and 7

The [literature update](addendum/README.md) separates prior results from two refinements. The Section 3 result above is unchanged.

| Original problem | Refinement in the addendum |
| --- | --- |
| §4 · Addition tables with the diagonal retained | Page 2 applies Nedev’s bound for balanced sets. Modulo 109, the earlier upper bound of 8,192 transversals becomes an exact maximum of 4,096. |
| §7 · Independent edge colors with a probability cap | Page 3 gives exact probabilities on six vertices. At degrees 4 and 5, the maximum number of proper colorings with two allowed colors per edge is four. The previous upper bound was eight for each degree. |

Page 3 also compares the one-spare formula in §6 with a bound based on row norms for a $6\times 7$ matrix.

## Packing diagonal switches

The [follow-up to §4](diagonal-packing/README.md) gives exact counts and probabilities for all 30 odd primes through 127. At 73 every switch needs eight or more rows, yet nine switches cannot coexist. The maximum is **256** compared with the size bound of **512**. At 37 the best count stays at 32 and the weighted maximum requires sizes 7, 7, 7, 7, 8 for diagonal probabilities strictly between one half and one. [Theorem 2](diagonal-packing/diagonal-packing.pdf#page=4) covers thirteen cases in all positive dimensions. The [literature comparison](diagonal-packing/literature.md) identifies the seven already treated here and in the addendum.

## From exact covers to transversals

Section 2 shares its proofs with [Section 3 of the companion notes](../transferable-lemmas/README.md#switch-blocks-in-section-3). [Lemma 2.1](../transferable-lemmas/switch_blocks/lemma.tex) identifies the disjoint groups of rows that can switch independently from a reference cover. [Corollary 2.2](../transferable-lemmas/switch_blocks/bound.tex) uses a lower bound on how many rows each switch must change. These are Lemma 3.2 and Corollary 3.3 in the notes. Neither argument assumes the [pancake sorting conjecture](../pancake-sorting/README.md).

The [two-page extract](../transferable-lemmas/switch_blocks/switch-blocks.pdf) uses the same proofs. The [Python module](../transferable-lemmas/switch_blocks/README.md) computes the exact blocks and probability for one menu and evaluates the count and probability bounds for a family of menus.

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
| [5–6](../rectangular-permanents/README.md) | Exact maxima for rectangular permanents and tensors, the one-spare algorithm and the complexity of varying the number of spares |
| 7 | Sharp weighted proper edge colorings at every order divisible by four and every admissible cubic order |
| 8 | Finite comparison for the question of Dai, Divoux and Kelly, plus the cubic count from the Bessy–Havet bound |
| 9 | Relation to 2-SAT, distinct permanent conventions and scope of checks |

## Literature and limits

The note makes no claim of priority. The original draft reports searches of the public web and arXiv on 23 December 2026 covering bounded-entry permanents, prescribed row and hyperplane sums, fully indecomposable blocks, weighted systems of distinct representatives, isolated 2-CNF solutions, Latin transversals, orthogonal trades and regular graph edge colorings. The bibliography records the sources used. Equivalent results with different terminology may exist.

The ordinary square matrix bound is a short consequence of earlier results after row extremization. Pitman's criterion for binary formulas already supplies a route to the count bound and the weighted estimate. The Latin construction uses earlier results on disjoint subsquares. The proof for addition tables includes its own determinant argument and credits the prior prime-order distance bound.

The graph question in [Dai, Divoux and Kelly, p. 4](https://doi.org/10.37236/14339) allows all simple regular graphs. The comparison uses three copies of the complete graph on four vertices versus two copies of the complete bipartite graph with three vertices on each side. This finite comparison at degree three is consistent with their asymptotic theorem. The ordinary three-color count and the weighted problem with caps of at least one half have different hypotheses.

## Reproduce

From the repository root, `make check-cover` runs the six scripts below, `make check-switches` and `make check-packing`. Four scripts use the [cover results](checked.txt). The matrix and tensor scripts run via `make check-rectangular`, which also runs the [three preprint scripts](../rectangular-permanents/anc/) and checks the [combined results](../rectangular-permanents/checked.txt). The [switch checks](../transferable-lemmas/switch_blocks/README.md#reproduce) compare the engine with direct enumeration and [apply it to the existing witnesses](check_switches.py). The [packing checks](diagonal-packing/README.md#reproduce) include the exhaustive placement tests at 37 and 73. Use Python 3.10 or later with assertions enabled.

Run `make cover` for the main PDF, `make switches` for the §2 extract, `make packing` for the §4 follow-up and `make rectangular` for the standalone preprint expanding §§5–6. Keep `cover-extrema/`, `transferable-lemmas/` and `rectangular-permanents/` side by side for the shared TeX sources.

For the [addendum](addendum/README.md#reproduce), use `make check-cover-update` and `make cover-update`. Its [expected output](addendum/results.txt) is archived separately.

| Script | Cases checked |
| --- | --- |
| [Latin squares](check_latin.py) | All 9,470 reduced squares of orders 2–6 and all binary choices for one construction per order 3–15, with uniform and unequal caps |
| [Two-element lists](check_lists.py) | Optimize the count over all lists on one square per order 9–12 and on six-vertex regular graphs of degrees 4 and 5 |
| [Addition tables](check_diagonal.py) | All 15 transversals of cyclic order 5 and 37,851 of order 11, plus selected finite-field constructions |
| [Rectangular covers](../rectangular-permanents/check_rectangular.py) | 1,291 systems of distinct representatives, 1,260 bundle instances and five one-row checks |
| [Tensors](../rectangular-permanents/check_tensor.py) | 130 ratio cases across six shapes, testing whether selected coordinates are distinct on each axis |
| [Edge colorings](check_coloring.py) | Three small cubic graphs and 22 weighted constructions |

### Independent optimization over lists

For each fixed square, the [list search](check_lists.py) first enumerates every transversal. In each row it groups surviving transversals by column. Keeping a pair of columns retains the union of the two groups. Subsequent rows can only reduce this count, so a branch can stop once it cannot beat the best completed choice. The search starts at zero and uses no predicted bound. At orders 3 and 4 it also checks the answer by directly trying every list system.

| Fixed square | All transversals | Best count with two cells per row |
| --- | ---: | ---: |
| Order 9 | 861 | 8 |
| Order 10 | 1,044 | 8 |
| Order 11 | 4,149 | 8 |
| Order 12 | 18,098 | 16 |

These maxima optimize the lists for the four specific squares in [check_latin.py](check_latin.py). The proof in Section 3 covers arbitrary squares. At orders 13–15 the code checks the specified lists and their weights only.

The same search groups proper edge colorings by color at each edge. The [addendum](addendum/README.md#reproduce) explains why two graphs suffice for the degree-4 and degree-5 cases.

### Individual commands

Run these commands from `cover-extrema/`.

```sh
python3 -B check_latin.py
python3 -B check_lists.py
python3 -B check_diagonal.py
python3 -B ../rectangular-permanents/check_rectangular.py
python3 -B ../rectangular-permanents/check_tensor.py
python3 -B check_coloring.py
```

Each script checks finite cases with exact arithmetic. The tensor tests import the formula from the rectangular script. The proofs in the note do not require the scripts. The tests cover only the families listed above.

Build the PDF with XeLaTeX and a standard TeX Live installation including fontspec, amsthm, booktabs, titlesec, fancyhdr and hyperref.

```sh
xelatex -halt-on-error -interaction=nonstopmode -jobname=cover-extrema note.tex
xelatex -halt-on-error -interaction=nonstopmode -jobname=cover-extrema note.tex
```
