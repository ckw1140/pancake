# Rectangular permanents with prescribed row sums

[Research index](../README.md) · [Four-page extract](rectangular-permanents.pdf) · [TeX](main.tex) · [Shared proofs](sections.tex) · [Test results](checked.txt)

**Research extract · 23 December 2026 · Extremal combinatorics**

How much can one extra column change the largest permanent of a matrix? With six rows, every row sum equal to two and entries between zero and one, the maximum rises from **8** on a square matrix to **12** with seven columns.

This directory develops [Weighted exact covers and Latin transversals, §§5–6](../cover-extrema/cover-extrema.pdf) as a separate research topic. The two sections share a single [TeX source](sections.tex) with the full note. Section 1 of the extract also uses the shared [independent switches lemma](../transferable-lemmas/switch_blocks/lemma.tex) for exact covers before allowing any spares. The results remain drafts, with no claim of priority or peer review.

## What is optimized?

Fix $n\ge 2$ row sums $1+r_i$ with $0\le r_i\le 1$. For an $n\times(n+t)$ matrix with entries in $[0,1]$, the rectangular permanent sums the products obtained by assigning **distinct columns** to the rows.

$$
\mathrm{per}_{\mathrm{inj}}(A)
=\sum_{\sigma:[n]\hookrightarrow[n+t]} \prod_{i=1}^n A_{i,\sigma(i)}.
$$

The question asks for the largest value **over all matrices with these row data**. In the tensor version, each additional axis has its own injection. Only the first-index slice sums are prescribed.

| Result | Full note | Extract |
| --- | --- | --- |
| A maximum can be attained by pairing rows and grouping the remaining rows around spare labels. | Theorem 5.1 | Theorem 2.1 |
| For tensors of shape $n\times(n+t_1)\times\cdots\times(n+t_d)$, only $t=\sum_j t_j$ matters for the maximum. | §6 | §3 |
| With one spare, sorting and scanning the possible pair counts costs $O(n\log n)$ comparisons and arithmetic operations. | Corollary 6.1 | Corollary 3.1 |
| With variable $t$, deciding whether the optimum reaches $2^t$ is strongly NP-complete for the stated 3-PARTITION family, already for matrices. | §6 | §3 |

## Why the answer is twelve

Each row puts weight one on its own column. Two paired rows can both stay or exchange columns, contributing $1+r_i r_j$. A group $B$ sharing a spare column can send at most one row there, contributing $1+\sum_{i\in B}r_i$. Theorem 5.1 maximizes the product of these factors over partitions into pairs and $t$ such groups, allowing empty groups.

With one spare, sort $r_1\ge\cdots\ge r_n$. Pair adjacent rows in an even-length prefix and assign the rest to the spare. Try every prefix length. For six unit ratios the candidates are

| Pairs | Rows sharing the spare | Product | Value |
| ---: | ---: | --- | ---: |
| 0 | 6 | $1\times 7$ | 7 |
| 1 | 4 | $2\times 5$ | 10 |
| 2 | 2 | $4\times 3$ | **12** |
| 3 | 0 | $8\times 1$ | 8 |

Page 4 of the extract displays an attaining matrix. The [literature addendum, §3.1](../cover-extrema/addendum/cover-update.pdf) compares this example with a row-norm bound.

## Reproduce

From the repository root, run the following with Python 3.10+ and assertions enabled. The scripts use only the standard library. Rebuilding the PDF also requires [XeLaTeX](../README.md#build-the-manuscripts).

```sh
python3 rectangular-permanents/one_spare.py 1 1 1 1 1 1
make check-rectangular
make rectangular
```

The [one-spare solver](one_spare.py) accepts the **ratios** $r_i$, equal to row sums minus one. Integers, decimals and fractions such as `2/3` are accepted. The result uses zero-based row indices.

```text
maximum=12  pairs=[(0, 1), (2, 3)]  star=[4, 5]
```

- [Matrix and bundle checks](check_rectangular.py) enumerate two-option layouts up to relabeling on a five-point ratio grid. They cover 1,291 matrix cases, 1,260 bundle cases and five one-row checks. For one spare, they also enumerate the injections in the solver's returned layout and compare its value with the exhaustive optimum.
- [Tensor checks](check_tensor.py) test 130 ratio cases across six shapes by directly checking distinct coordinates on every axis. They use the same predicted formula as the matrix tests.

The [archived output](checked.txt) is checked by both `make check-rectangular` and `make check-cover`. The finite tests support the examples. The general optimization and complexity arguments are in the text.
