# Divisibility of transversal counts in elementary abelian 2-groups

[Research index](../README.md) · [Eight-page paper](transversal-divisibility.pdf) · [Standalone TeX](main.tex) · [Literature comparison](literature.md) · [Checks](check.py) · [Expected output](checked.txt)

**Revised research draft · 28 December 2026 · The strengthened bound awaits independent review**

## The problem

In a binary addition table, the cell in row $x$ and column $y$ has symbol $x+y$, with addition coordinatewise modulo two. A transversal selects one cell in each row and uses every column and every symbol once. What divisor can we guarantee for the number of transversals?

Davis, Jedwab, Wanless and Wiebe (DJWW) ask in [§9, Question 2](https://arxiv.org/pdf/2610.35611v2#page=17) whether their Corollary 8.3 can be strengthened. Write $q=2^d$ and let $T_{d+1}$ count transversals at order $2q$. Their divisor is $2^{q+d}(q-1)$. **Corollary 3.2 on [page 3](transversal-divisibility.pdf#page=3) gives at least one additional factor of two for every $d\ge2$.**

## The stronger result

Theorem 1.1 gives $2^{E_d}O_d\mid T_{d+1}$ for every $d\ge1$, with

$$
\begin{aligned}
\Delta_d &= \max\left(\left\lbrace 0\right\rbrace \cup
\left\lbrace p(d-p)-4^p-1:1\le p\le\lfloor(d-2)/2\rfloor\right\rbrace\right),\\
E_d &= 2^d+\binom{d+1}{2}-\Delta_d,\qquad
O_d = \mathrm{lcm}_{e\mid d}(2^e-1)^{d/e}.
\end{aligned}
$$

Here $p$ is integral and $e$ runs over the positive divisors of $d$. The connected case gives the exponent $2^d+\binom{d+1}{2}$. The loss $\Delta_d$ for a bound covering **every cycle type** vanishes through $d=6$. The proof requires no enumeration.

| Order | DJWW, Corollary 8.3 | Theorem 1.1 | Ratio of divisors |
| ---: | ---: | ---: | ---: |
| 4 | $2^3$ | $2^3$ | 1 |
| 8 | $2^6\cdot3$ | $2^7\cdot3$ | 2 |
| 16 | $2^{11}\cdot7$ | $2^{14}\cdot7$ | 8 |
| 32 | $2^{20}\cdot15$ | $2^{26}\cdot45$ | 192 |
| 64 | $2^{37}\cdot31$ | $2^{47}\cdot31$ | 1,024 |
| 128 | $2^{70}\cdot63$ | $2^{85}\cdot1323$ | 688,128 |
| 256 | $2^{135}\cdot127$ | $2^{155}\cdot127$ | 1,048,576 |
| 512 | $2^{264}\cdot255$ | $2^{290}\cdot34425$ | 9,059,696,640 |

### What changed after the first draft?

The [first draft](https://github.com/ckw1140/pancake/tree/7ead2a8d04a712dbd7aaed89b1131a9bf4c4ea97/transversal-divisibility) used only the span of a marked component. Feedback suggested tracking a Sylow 2-subgroup on the remaining labels. At orders 64, 128, 256 and 512 the guaranteed exponents rise from 45, 81, 150 and 283 to **47, 85, 155 and 290**. The odd divisor is unchanged.

The gain is at least two powers of two for every $d\ge5$. To compare the minima, write the new exponent as the minimum of the connected exponent and the candidates obtained by subtracting $p(d-p)-4^p-1$ from it. Each candidate exceeds the old $j=2p$ candidate by $p(d-p-1)\ge2$. The connected exponent exceeds the old $j=2$ candidate by $2d-8\ge2$. The new growth estimate is

$$
E_d=2^d+\frac{1}{2}d^2-\frac{1}{2}d\log_2 d+O(d).
$$

### What remains at order 32?

The 21 nonzero contributions in [DJWW, Table 1](https://arxiv.org/pdf/2610.35611v2#page=19) have gcd $2^{31}\cdot45$. Only the type with eight four-cell components has exponent exactly 31. [Page 8](transversal-divisibility.pdf#page=8) recounts this type as an exact cover by eight disjoint $2\times2$ subsquares. The 120 first blocks through row zero each give 2,928 completions, yielding $351360\cdot2^{24}=2^{31}\cdot45\cdot61$ after lifting.

The general theorem still leaves a factor of $2^5$ unexplained at this order. The [broader question for all 2-groups](https://doi.org/10.1007/s10623-006-0012-8) remains outside the result.

## How the proof works

- **Page 2.** Project away one bit from each label. Join cells sharing a row, column or symbol in the resulting 2-plex. Once row bits are fixed, the alternating column-symbol cycles are the [switch blocks](../transferable-lemmas/switch_blocks/README.md). Restoring row edges gives $k$ components and either zero or $2^{q+k}$ lifts by [DJWW, Corollary 5.7](https://arxiv.org/pdf/2610.35611v2#page=11).
- **Page 3.** A symmetry preserving a marked cell fixes its unique neighbour of each colour. This fixes the entire component and the space spanned by its label differences.
- **Pages 4–5.** The four equal quadrant counts in [DJWW, Proposition 7.1](https://arxiv.org/pdf/2610.35611v2#page=16) imply that a component with more than $q/2$ cells spans the entire space. For smaller spans, a 2-subgroup fixing $X$ pointwise fixes a nonzero coset in $V/X$ when $X$ is proper. Marking another cell extends $X$ by one or two dimensions. Bounding the two possible orbit sizes gives Lemma 4.2 and the uniform estimate in Proposition 4.4.
- **Pages 6–8.** An odd-order symmetry fixing a label fixes both cells that carry it. Separation into label sets allows independent counts. Splitting $d$ coordinates into $d/e$ groups of $e$ coordinates gives the factor $(2^e-1)^{d/e}$.

## Reproduce

Run these commands at the repository root with Python 3.10 or later, assertions enabled, and XeLaTeX for the paper.

```sh
make check-divisibility
make divisibility
```

The first target runs [check.py](check.py) against the archived [checked.txt](checked.txt). The second typesets [main.tex](main.tex) twice. The source is self-contained and can also be compiled from this directory with `xelatex -jobname=transversal-divisibility main.tex`.

| Check | Scope |
| --- | --- |
| Direct permutation enumeration | Every transversal of orders 4 and 8, grouped by projection |
| Direct counts by used labels | Track occupied columns and symbols at orders 4, 8 and 16, independently of the lift formula |
| Quotient enumeration | All 2-plexes at $q=2,4,8$, giving the counts at orders 4, 8 and 16 |
| Switch engine | Every row-bit assignment for every 2-plex at $q=2,4$ and one representative per observed type at $q=8$ |
| Rotation at $q=16$ | All 49,248 objects fixed by one specified order-three rotation, of which 36,864 lift |
| Exact covers by intercalates | Count the type with every component of size four at $q=2,4,8,16$, checking every possible first block |
| Marked stabilizers | Translate the marked cell to zero, generate the linear orbits and test Lemma 4.2 against their sizes. This covers all types for $q=2,4,8$ and the all-intercalate type for $q=16$ |
| Published comparison | Check the total, gcd, termwise divisibility and unique minimum exponent among the 21 nonzero terms in [order32.tsv](order32.tsv) |
| Bound arithmetic | Test every component count through $d=18$, then each case at its minimum through $d=512$. Verify the subgroup index recurrence and compare the draft exponents through $d=512$ |

For the marked stabilizer check, each binary elementary row addition acts on both the row and the column labels. These maps generate $\mathrm{GL}(d,2)$. The 116,494 objects containing the origin at $q=8$ form 702 orbits. At $q=16$ the 43,920 such objects of the all-intercalate type form 11 orbits. For each orbit, the script computes the span of the component containing zero and divides the group order by the orbit size to obtain the stabilizer order.

The TSV converts the quotient counts in [DJWW, Table 1](https://arxiv.org/pdf/2610.35611v2#page=19) to decimal integers. Its first column gives the component sizes divided by four, so `2+6` denotes type $\lbrace 8,24\rbrace$. The script multiplies each quotient count by $2^{16+k}$. The full order-32 enumeration belongs to DJWW.

This draft was prepared with AI assistance. The [source comparison](literature.md) records the limits of the search.
