# Literature update on weighted exact covers

[Research index](../../README.md) · [Original note](../README.md) · [Addendum PDF](cover-update.pdf) · [TeX source](addendum.tex) · [Checks](check.py) · [Expected output](results.txt)

**Addendum · 23 December 2026 · Extremal combinatorics**

This companion to [Weighted exact covers and Latin transversals](../cover-extrema.pdf) separates earlier results from deductions made during the literature review. The refinements are research drafts with no claim of priority or independent peer review.

## What changes

**Diagonal retention, original §4.** Keep the diagonal and one other cell per row of an addition table. Nedev’s lower bound for balanced sets increases the minimum number of changed rows in some orders. For addition modulo 109, the lower bound rises from 8 to 9. This leaves room for at most 12 independent switches. The construction attains all $2^{12}=4{,}096$ combinations, improving the previous upper bound of $2^{13}=8{,}192$. The addendum gives exact formulas in every positive dimension for the seven primes 13, 29, 109, 127, 397, 1613 and 2003.

**Edge coloring, original §7.** Counting how often a color can participate in a switch gives a second upper bound. On six vertices the addendum gives exact probabilities for simple regular graphs of degrees 2 through 5. With two equally likely colors per edge, the respective maximum counts are 2, 2, 4 and 4. For **both degrees 4 and 5**, the previous count bound was 8 and the exact maximum is 4.

**Follow-up on diagonal retention.** The [packing study](../diagonal-packing/README.md) uses the minimum balanced sizes computed here and tests whether enough switches fit simultaneously. It gives exact results for every odd prime through 127. At 73, even the exact minimum size leaves a count bound of 512. Disjointness lowers the maximum to 256.

## Reading guide

- Page 1 compares the assumptions and objectives of the relevant papers.
- Page 2 strengthens the diagonal switch bound via balanced sets and gives seven example primes with exact formulas in every positive dimension.
- Page 3 compares the [rectangular permanent bounds](../../rectangular-permanents/README.md#why-the-answer-is-twelve) and gives a sharper graph bound with exact values at six vertices.
- Page 4 links to the sources and explains the scope of the computation.

## Reproduce

From the repository root, run `make check-cover-update` to compare the output with [results.txt](results.txt) and `make cover-update` to rebuild the PDF. From this directory, run `python3 check.py` with Python 3.9+ and assertions enabled. Only the standard library is needed.

**Minimum balanced sets.** [Nedev and Quas (2008), §6](https://web.uvic.ca/~aquas/papers/paper31.pdf#page=7) reported the values through 650. For each of the 30 odd primes through 127, [check.py](check.py) reproduces the minimum by searching in increasing size with the method of [Cuong, Nedev, Tin and Tu (2013), §3.2](https://www.academia.edu/122413700/Analyzing_Visualizing_and_Searching_for_small_size_Balanced_sets). A nonempty balanced set contains a midpoint and its two distinct endpoints. Translation and scaling send that triple to $-1,0,1$ and preserve every midpoint relation. For a point still lacking endpoints, the search tries every possible missing pair or single missing endpoint. It exhausts all smaller sizes before accepting a witness. Neither the theoretical bound nor the subgroup construction is used to prune the search.

For primes through 19 the script also tests every nonempty subset directly. At 109 and 127 the computed minimum is 9. At 23, 41, 47, 79, 83 and 89 it exceeds the quoted lower bound by one. The [results](results.txt) include a witness for each prime.

**Two-color lists.** Run `make check-cover` from the repository root for the independent [list search](../check_lists.py). The degree-4 graph is the complete graph on six vertices minus a perfect matching, and the degree-5 graph is complete. These exhaust the two cases up to relabeling. Starting from all 48 and 720 proper labeled colorings respectively, the search optimizes over all pairs of allowed colors on each edge and finds four in each case. See the [output](../checked.txt).

**Constructions.** The addendum script separately checks the seven subgroup examples in dimension one. It enumerates every row subset for the specified order-13 menu and every block subset for orders 29, 109 and 127, including variants that change row zero. It also exhausts the binary choices for four six-vertex graph constructions and evaluates the four candidates for the rectangular example. The general upper bounds rely on the proofs in the addendum.

Run `make check-switches` to [recover the blocks](../check_switches.py) directly from the binary menus of all seven multiplier examples and the four graphs. The [switch module](../../transferable-lemmas/switch_blocks/README.md) takes no proposed grouping as input.

To rebuild the PDF, run the following command twice in a TeX Live installation with XeLaTeX and the standard font, math and layout packages.

```sh
xelatex -interaction=nonstopmode -halt-on-error -jobname=cover-update addendum.tex
```
