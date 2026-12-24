# Sharp bounds for rectangular permanents with prescribed slice sums

[Research index](../README.md) · [Six-page PDF](rectangular-permanents.pdf) · [TeX](main.tex) · [Supplementary code](anc/) · [Test results](checked.txt)

**Kiwon Choi · [Hexagon 2612.07058v1](https://hexagonmath.org/2612.07058v1) · 24 December 2026 · Preprint**

How much can one extra column change the largest permanent of a matrix? With six rows, every row sum equal to two and entries between zero and one, the maximum rises from **8** on a square matrix to **12** with seven columns.

The [deposited PDF](https://hexagonmath.org/pdf/2612.07058v1) and the [source archive](https://hexagonmath.org/src/2612.07058v1) are mirrored here as `rectangular-permanents.pdf`, `main.tex` and `anc/` under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Hexagon adds its identifier to the left margin of the first page when it publishes the PDF. The preprint develops [Weighted exact covers and Latin transversals, §§5–6](../cover-extrema/cover-extrema.pdf) into a self-contained proof. The cover study still uses its original [sections.tex](sections.tex).

## What is optimized?

Fix $n\ge 2$ row sums $1+r_i$ with $0\le r_i\le 1$. For an $n\times(n+t)$ matrix with entries in $[0,1]$, the rectangular permanent sums the products obtained by assigning **distinct columns** to the rows.

$$
\mathrm{per}_{\mathrm{inj}}(A)
=\sum_{\sigma:[n]\hookrightarrow[n+t]} \prod_{i=1}^n A_{i,\sigma(i)}.
$$

The question asks for the largest value **over all matrices with these row data**. In the tensor version, each additional axis has its own injection. Only the first-index slice sums are prescribed.

| Result | Preprint |
| --- | --- |
| Pairs and groups sharing spare labels attain the maximum. For shape $n\times(n+t_1)\times\cdots\times(n+t_d)$, the extra dimensions enter only through $t=\sum_j t_j$. | Theorem 1.1, §§2–3 |
| Cycles force linked changes. Paths ending at an unused resource contribute at most one star factor per resource. | Lemma 2.1, Proposition 2.2 |
| With one spare, sorting and scanning the possible pair counts costs $O(n\log n)$ comparisons and arithmetic operations. | Lemma 4.1, Corollary 4.2 |
| With variable $t$, deciding whether the maximum is at least **2** is strongly NP-complete even for matrices with $n=3t$. | Theorem 5.1 |
| For each fixed $t\ge 2$, the optimization is NP-hard. For ratios $r_i=b_i/D$ with a supplied common denominator, a pseudo-polynomial algorithm tracks the loads of $t-1$ stars. | §5 |

## Why the answer is twelve

Each row puts weight one on its own column. Two paired rows can both stay or exchange columns, contributing $1+r_i r_j$. A group $B$ sharing a spare column can send at most one row there, contributing $1+\sum_{i\in B}r_i$. Theorem 1.1 maximizes the product of these factors over partitions into pairs and $t$ such groups, allowing empty groups.

With one spare, sort $r_1\ge\cdots\ge r_n$. Pair adjacent rows in an even-length prefix and assign the rest to the spare. Try every prefix length. For six unit ratios the candidates are

| Pairs | Rows sharing the spare | Product | Value |
| ---: | ---: | --- | ---: |
| 0 | 6 | $1\times 7$ | 7 |
| 1 | 4 | $2\times 5$ | 10 |
| 2 | 2 | $4\times 3$ | **12** |
| 3 | 0 | $8\times 1$ | 8 |

Page 4 also gives the maximum **18** for both $6\times8$ and $6\times7\times7$ with all slice sums equal to two. The [literature addendum, §3.1](../cover-extrema/addendum/cover-update.pdf) compares the one-spare example with a row-norm bound.

## Reproduce

From the repository root, run the following with Python 3.10+ and assertions enabled. The scripts use only the standard library. The last command uses [pdfLaTeX](../README.md#build-the-manuscripts) and writes `build/rectangular-permanents.pdf`, preserving the deposited PDF.

```sh
python3 rectangular-permanents/one_spare.py 1 1 1 1 1 1
make check-rectangular
make rectangular
```

The [one-spare solver](one_spare.py) accepts the **ratios** $r_i$, equal to row sums minus one. Integers, decimals and fractions such as `2/3` are accepted. The result uses zero-based row indices.

```text
maximum=12  pairs=[(0, 1), (2, 3)]  star=[4, 5]
```

The three scripts from §6 of the preprint live in [anc/](anc/).

- [Matrix and bundle checks](anc/check_rectangular.py) enumerate 1,291 matrix cases, 1,260 bundle cases and five one-row checks.
- [Pairing and array checks](anc/rect_checks.py) compare 1,824 unrestricted and sorted-prefix optima, test 1,320 array cases by exhaustive enumeration and verify the construction attaining 12.
- [Threshold checks](anc/threshold_checks.py) compare the reduction with direct partition tests on all 323 admissible multisets for $t=2,3$ and $3\le B\le24$.

The repository also retains two local checks. The [solver tests](check_rectangular.py) extend the matrix and bundle cases by enumerating the injections in the solver's one-spare layout. The [tensor tests](check_tensor.py) check 130 ratio cases across six shapes by testing distinct coordinates on every axis.

The [archived output](checked.txt) is checked by both `make check-rectangular` and `make check-cover`. The finite tests support the examples. The general optimization and complexity arguments are in the text.
