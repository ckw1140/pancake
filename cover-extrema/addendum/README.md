# Literature update on weighted exact covers

[Research index](../../README.md) · [Original note](../README.md) · [Addendum PDF](cover-update.pdf) · [TeX source](addendum.tex) · [Checks](check.py) · [Expected output](results.txt)

**Addendum · 23 December 2026 · Extremal combinatorics**

This companion to [Weighted exact covers and Latin transversals](../cover-extrema.pdf) separates earlier results from deductions made during the literature review. The original note is unchanged. The refinements are research drafts with no claim of priority or independent peer review.

## What changes

**Diagonal retention, original §4.** Keep the diagonal and one other cell per row of an addition table. Nedev’s lower bound for balanced sets increases the minimum number of changed rows in some orders. For addition modulo 109, the lower bound rises from 8 to 9. This leaves room for at most 12 independent switches. The construction attains all $2^{12}=4{,}096$ combinations, improving the previous upper bound of $2^{13}=8{,}192$. The addendum gives exact formulas in every positive dimension for the seven primes 13, 29, 109, 127, 397, 1613 and 2003.

**Edge coloring, original §7.** Counting how often a color can participate in a switch gives a second upper bound. On six vertices the addendum gives exact probabilities for simple regular graphs of degrees 2 through 5. With two equally likely colors per edge, the respective maximum counts are 2, 2, 4 and 4. For degree 4 the previous upper bound was 8.

## Reading guide

- Page 1 compares the assumptions and objectives of the relevant papers.
- Page 2 strengthens the diagonal switch bound via balanced sets and gives seven example primes with exact formulas in every positive dimension.
- Page 3 compares the rectangular permanent bounds and gives a sharper graph bound with exact values at six vertices.
- Page 4 links to the sources and explains the scope of the computation.

## Reproduce

From the repository root, run `make check-cover-update` to compare the output with [results.txt](results.txt) and `make cover-update` to rebuild the PDF. From this directory, run `python3 check.py` with Python 3.9+ and assertions enabled. Only the standard library is needed.

The [script](check.py) checks the seven prime examples in dimension one. It enumerates every row subset for the specified order-13 menu and every block subset for orders 29, 109 and 127, including the variants that change row zero. It also exhausts the binary choices for four six-vertex graph constructions and evaluates the four candidates for the rectangular example. The general upper bounds rely on the proofs in the addendum.

To rebuild the PDF, run the following command twice in a TeX Live installation with XeLaTeX and the standard font, math and layout packages.

```sh
xelatex -interaction=nonstopmode -halt-on-error -jobname=cover-update addendum.tex
```
