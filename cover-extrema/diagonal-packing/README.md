# Packing diagonal switches in addition tables

[Cover study, §4](../README.md) · [Earlier addendum](../addendum/README.md) · [Four-page note](diagonal-packing.pdf) · [Literature comparison](literature.md) · [TeX](packing.tex) · [Certificates](cycles.txt) · [Checks](check.py) · [Expected output](checked.txt)

**Research draft · 24 December 2026 · Computer-assisted proof**

In the addition table modulo an odd prime $p$, keep the diagonal and one other cell in every row. A transversal uses every column and every symbol once. How many transversals can the best choice of these cells retain?

**Theorem 1 gives exact answers for all 30 odd primes through 127.** At order 73 each switch needs at least eight rows. The size bound permits nine switches. Exhausting the disjoint placements shows that only **eight** fit, and an explicit menu realizes all **256** combinations.

| Order | Addendum's general bound | Bound using the computed minimum size | Exact maximum |
| ---: | ---: | ---: | ---: |
| 47 | 64 | 32 | **32** |
| 73 | 512 | 512 | **256** |
| 79 | 512 | 256 | **256** |
| 83 | 1,024 | 512 | **512** |
| 89 | 2,048 | 512 | **512** |

These are the five strict count reductions relative to [Proposition 2.1 of the addendum](../addendum/cover-update.pdf#page=2). [Nedev and Quas (2008), §6](https://web.uvic.ca/~aquas/papers/paper31.pdf#page=7) already reported the minimum balanced sizes. Our [checks](checked.txt) reproduce all 30. At four orders, substituting those sizes improves the upper bound. The certificates prove attainment. At 73 the extra restriction comes from disjointness.

## Probability and the exception at 37

Let rows draw independently, with probability $m$ on the diagonal, $1/2\le m\le1$. Each row may freely distribute the remaining mass among other columns. Write $r=(1-m)/m$. The best law can concentrate that mass on one fallback per row by linearity. For block sizes $s_1,\ldots,s_k$, the [switch lemma](../../transferable-lemmas/switch_blocks/README.md) gives the exact success probability

$$
m^p\prod_{j=1}^{k}(1+r^{s_j}).
$$

A nonempty set is **balanced** if each of its elements is the midpoint of two distinct elements of the set. A switch must be balanced because both the new columns and the new symbols divided by two permute its rows. Write $g$ for the minimum balanced size. The [table](checked.txt) lists $g$ and a maximizing choice of sizes at each prime.

- At 28 primes, $\lfloor p/g\rfloor$ blocks of size $g$ attain the bound.
- At **37**, the maximum count remains 32. Five blocks of size seven cannot coexist. The sizes $7,7,7,7,8$ give the exact maximum $m^{37}(1+r^7)^4(1+r^8)$, strictly improving the previous probability bound whenever $1/2<m<1$.
- At **73**, the optimum is $m^{73}(1+r^8)^8$. A ninth switch would force eight blocks of size eight plus another block of size eight or nine.

## How to audit the finite proof

1. The [balanced-set search](../addendum/check.py) follows [Cuong, Nedev, Tin and Tu (2013), §3.2](https://www.academia.edu/122413700/Analyzing_Visualizing_and_Searching_for_small_size_Balanced_sets). It fixes a midpoint triple at $-1,0,1$ by translation and scaling and tries every way to supply endpoints for a point lacking them. Searching in increasing size gives the lower bounds independently of the certificates.
2. At 37 and 73 all minimum balanced sets are affine images of one set per prime. The checker retains every normalized minimum set and verifies this claim. Fix that set as the first block and enumerate disjoint images in increasing order. The remaining nine rows contain no balanced subset of the required size in any case.

   | $p$ | Minimum size | Blocks placed | Packings containing the fixed set | Sizes ruled out in the remainder |
   | ---: | ---: | ---: | ---: | ---: |
   | 37 | 7 | 4 | 1,584 | 7 |
   | 73 | 8 | 8 | 24,430 | 8, 9 |

3. Each line of [cycles.txt](cycles.txt) begins with the prime. Each subsequent space-separated field is a cycle of row labels. Map each row to the next column around its cycle. Unlisted rows use the first listed column as fallback. The checker verifies the columns and symbols directly, then asks the engine to recover the blocks without giving it the grouping. It compares probabilities at $m=1/2,2/3,9/10,1$ using rational arithmetic.
4. To find certificates, assign one endpoint pair to each midpoint so every point is used twice as an endpoint. A single cycle of those pairs supplies a fallback permutation in either orientation. Take affine images and search for disjoint copies. The upper bound allows every balanced set, including ones for which this construction fails.

## Higher dimensions

Theorem 2 covers coordinatewise addition on $V=\mathbb F_p^d$ for every $d\ge1$. With $q=p^d$, the maximum count is $2^{\lfloor q/g\rfloor}$ and the maximum probability is $m^q(1+r^g)^{\lfloor q/g\rfloor}$ for the following cases.

| Unused points on the original line | Primes covered |
| --- | --- |
| One | 5, 11, 13, 19, 29, 41, 43, 109, 127 |
| Two | 7, 23, 83, 101 |

The construction allows **any prescribed set of $q\bmod g$ unused points**. With one omission, use all lines through that point. The cover study and its addendum already give the extrema for seven of these nine primes. The two additional cases are 19 and 41. With two omissions on a line, place them at arbitrary heights and combine vertical switches with packings in the horizontal layers. The proof is on page 4. For instance at $p=41,d=2$ the addendum's general bound $2^{240}$ becomes an exact $2^{210}$. The [comparison](literature.md) explains how the earlier subgroup argument also gives this value at 41.

The [constructor](lift.py) implements the induction. The checker tests the two-dimensional cases, dimensions three and four at 7, and dimension three at 23. These results concern vector addition. For $d>1$, addition modulo $p^d$ is a different problem.

## Reproduce

From the repository root, with Python 3.10+ and assertions enabled, run

```sh
make check-packing
make packing
```

The first command repeats both exhaustive searches and compares the complete output with [checked.txt](checked.txt). The order-73 search accounts for most of the running time. The second rebuilds the note with XeLaTeX. Both steps are included in the repository-wide targets.

The [prime-order diagonal distance bound](https://doi.org/10.37236/6338) and [Nedev's bound for balanced sets](https://doi.org/10.1016/j.tcs.2012.06.016) provide the historical comparison. See also [Cuong, Nedev and Zungeru](https://doi.org/10.1016/j.sciaf.2024.e02252) on constructing minimum balanced sets. The comparisons here use the repository's previous formulas. The results await independent review and make no claim of priority.
