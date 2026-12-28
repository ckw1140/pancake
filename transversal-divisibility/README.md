# Divisibility of transversal counts in elementary abelian 2-groups

[Research index](../README.md) · [Seven-page paper](transversal-divisibility.pdf) · [Standalone TeX](main.tex) · [Literature comparison](literature.md) · [Checks](check.py) · [Expected output](checked.txt)

**Research draft · 28 December 2026 · Independent review pending**

## The problem

In a binary addition table, the row $x$ and column $y$ have symbol $x+y$, where addition is coordinatewise modulo two. A transversal chooses one cell per row and uses each column and each symbol once. How large a divisor can we guarantee for the number of transversals?

Davis, Jedwab, Wanless and Wiebe (DJWW) ask whether their Corollary 8.3 can be strengthened in [§9, Question 2](https://arxiv.org/pdf/2610.35611v2#page=17). Write $q=2^d$ and let $T_{d+1}$ be the number of transversals at order $2q$. Their divisor is $2^{q+d}(q-1)$. **Corollary 3.2 on [page 3](transversal-divisibility.pdf#page=3) gives at least one additional factor of two for every $d\ge2$.**

## The stronger result

Theorem 1.1 gives $2^{E_d}O_d\mid T_{d+1}$, where

$$
\begin{aligned}
B_d &= \min\left(\left\lbrace 1+\binom{d}{2},2^{d-1}\right\rbrace\cup
\left\lbrace 2^j+2+\binom{d-j}{2}:2\le j\le d-2\right\rbrace\right),\\
E_d &= 2^d+d-1+B_d,\qquad
O_d = \mathrm{lcm}_{e\mid d}(2^e-1)^{d/e}.
\end{aligned}
$$

Here $j$ ranges over integers and $e$ over positive divisors. The formula holds separately for each cycle type in DJWW's decomposition. Its proof requires no enumeration.

| Order | DJWW, Corollary 8.3 | Theorem 1.1 | Ratio of divisors |
| ---: | ---: | ---: | ---: |
| 4 | $2^3$ | $2^3$ | 1 |
| 8 | $2^6\cdot3$ | $2^7\cdot3$ | 2 |
| 16 | $2^{11}\cdot7$ | $2^{14}\cdot7$ | 8 |
| 32 | $2^{20}\cdot15$ | $2^{26}\cdot45$ | 192 |
| 64 | $2^{37}\cdot31$ | $2^{45}\cdot31$ | 256 |
| 128 | $2^{70}\cdot63$ | $2^{81}\cdot1323$ | 43,008 |

**What remains at order 32?** The 21 nonzero contributions in [DJWW, Table 1](https://arxiv.org/pdf/2610.35611v2#page=19) have gcd $2^{31}\cdot45$. The general formula explains the full odd part and leaves a factor of $2^5$. The [broader question for all 2-groups](https://doi.org/10.1007/s10623-006-0012-8) also remains open in this draft.

## How the proof works

- **Page 2.** Project away one bit from each label. Join cells sharing a row, column or symbol in the resulting 2-plex. Once row bits are fixed, the alternating column-symbol cycles are exactly the [switch blocks](../transferable-lemmas/switch_blocks/README.md). Restoring row edges can join several blocks into one component. With $k$ components the number of lifts is either zero or $2^{q+k}$, as proved by [DJWW, Corollary 5.7](https://arxiv.org/pdf/2610.35611v2#page=12).
- **Pages 3–4.** Many components give many factors of two from the lifts. With few components, mark one cell in a large component. A symmetry preserving the mark must fix its unique neighbour of each colour and hence the whole component. Counting the orbit gives additional factors.
- **Pages 5–7.** An odd-order symmetry fixing a label fixes both cells that carry it. The resulting separation into label sets allows independent counts. Splitting $d$ coordinates into $d/e$ groups of $e$ coordinates gives the factor $(2^e-1)^{d/e}$.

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
| Quotient enumeration | All 2-plexes at $q=2,4,8$, giving the counts at orders 4, 8 and 16 |
| Switch engine | Every row-bit assignment for every 2-plex at $q=2,4$ and one representative per observed type at $q=8$ |
| Rotation at $q=16$ | All 49,248 objects fixed by one specified order-three rotation, with no separation assumption in the generator |
| Published comparison | All 21 nonzero terms at order 32 from [order32.tsv](order32.tsv), checking the total, gcd and termwise divisibility |
| Bound arithmetic | All possible component counts for $1\le d\le18$ |

The TSV converts the quotient counts in [DJWW, Table 1](https://arxiv.org/pdf/2610.35611v2#page=19) to decimal integers. Its first column gives the component sizes divided by four, so `2+6` denotes type $\{8,24\}$. The script multiplies each quotient count by $2^{16+k}$. The full order-32 enumeration belongs to DJWW.

This draft was prepared with AI assistance. The [source comparison](literature.md) records the limits of the search.
