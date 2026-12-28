# Divisibility of transversal counts in elementary abelian 2-groups

[Research index](../README.md) · [Paper](transversal-divisibility.pdf) · [TeX](main.tex) · [Literature](literature.md) · [Enumeration](check.py) · [Closed blocks](closed_blocks.py) · [Expected output](checked.txt)

**Version 2 · 28 December 2026 · Research draft awaiting independent review**

## The question

In the addition table of a binary vector space the symbol in row $x$ and column $y$ is $x+y$. A transversal chooses one cell in every row and uses every column and every symbol once. Let $T_{d+1}$ be the number of transversals at order $2^{d+1}$.

Davis, Jedwab, Wanless and Wiebe (DJWW) ask in [§9, Question 2](https://arxiv.org/pdf/2610.35611v2#page=17) whether one can strengthen their Corollary 8.3. With $q=2^d$, their divisor is $2^{q+d}(q-1)$. [Corollary 3.2, page 3](transversal-divisibility.pdf#page=3) gives a short argument for at least one extra factor of two at every $d\ge2$.

## Theorem 1.1

For every $d\ge1$,

$$
  2^{E_d}O_d\mid T_{d+1},\qquad
  E_d=2^d+\binom{d+1}{2},\qquad
  O_d=\mathrm{lcm}_{e\mid d}\left\lbrace(2^e-1)^{d/e}\right\rbrace.
$$

The same divisor holds for each cycle-type contribution. A 2-plex uses each label twice in each role. Join its cells whenever they share a row, column or symbol. The multiset of component sizes is its cycle type. If $N_\lambda$ counts quotient 2-plexes with type $\lambda$ and $k$ components, [Proposition 4.1](transversal-divisibility.pdf#page=4) gives

$$
 k+\nu_2(N_\lambda)\ge \binom{d+1}{2}.
$$

This estimate includes types with no lifts. A type contributes $2^{q+k}N_\lambda$ when every component size is a multiple of four, and zero otherwise. The odd factor follows from [Proposition 9.2](transversal-divisibility.pdf#page=9) for the contributing types.

| Order | DJWW, Corollary 8.3 | [Version 1](https://hexagonmath.org/2612.10133v1) | Version 2 |
| ---: | ---: | ---: | ---: |
| 4 | $2^3$ | $2^3$ | $2^3$ |
| 8 | $2^6\cdot3$ | $2^7\cdot3$ | $2^7\cdot3$ |
| 16 | $2^{11}\cdot7$ | $2^{14}\cdot7$ | $2^{14}\cdot7$ |
| 32 | $2^{20}\cdot15$ | $2^{26}\cdot45$ | $2^{26}\cdot45$ |
| 64 | $2^{37}\cdot31$ | $2^{47}\cdot31$ | $2^{47}\cdot31$ |
| 128 | $2^{70}\cdot63$ | $2^{85}\cdot1323$ | $2^{85}\cdot1323$ |
| 256 | $2^{135}\cdot127$ | $2^{155}\cdot127$ | **$2^{156}\cdot127$** |
| 512 | $2^{264}\cdot255$ | $2^{290}\cdot34425$ | **$2^{292}\cdot34425$** |

## What changed in version 2?

[Version 1](https://github.com/ckw1140/pancake/tree/659e091bc51cc269646eb0141e1d3c5dd12be6ce/transversal-divisibility) subtracted a loss $\Delta_d$ to handle disconnected types. Version 2 removes that loss. Substituting $p=1$ in the [old formula](transversal-divisibility.pdf#page=12) shows a gain of at least $d-6$ powers of two for every $d\ge7$. The odd divisor is unchanged.

- **[Pages 2–3](transversal-divisibility.pdf#page=2).** Once the row bits are fixed, alternating column-symbol cycles are independent [switch blocks](../transferable-lemmas/switch_blocks/README.md). Restoring row edges recovers [DJWW's lift count](https://arxiv.org/pdf/2610.35611v2#page=11). A symmetry fixing one cell fixes the whole component by following neighbours of each colour.
- **[Pages 4–5](transversal-divisibility.pdf#page=4).** A closed block consists of three compatible affine cosets with a common direction. Every cell touching one of its label sets stays inside it. Until the fixed block is closed, each extra dimension requires a subgroup of index at most two.
- **[Page 6](transversal-divisibility.pdf#page=6).** Record the minimal closed extensions of successive cores, the component sizes in each region, and the cells outside the regions. A local filling must pass test (4) for every earlier core. This keeps all minimal extensions and their least closed upper bounds unchanged, so the filling counts multiply.
- **[Pages 7–8](transversal-divisibility.pdf#page=7).** Mark a cell in each local counting problem. For the global count, first pass to the kernel of the permutations of the blocks at all levels. The estimates for adjoining blocks cover the index of this kernel. The local and global estimates add to the required exponent.
- **[Pages 9–11](transversal-divisibility.pdf#page=9).** Odd-order symmetries separate labels according to their stabilizers. Splitting the coordinates into $d/e$ groups of size $e$ supplies the factor $(2^e-1)^{d/e}$.

## How far is this from the observed divisor?

The 21 nonzero contributions in [DJWW, Table 1](https://arxiv.org/pdf/2610.35611v2#page=19) have gcd $2^{31}\cdot45$. Theorem 1.1 gives $2^{26}\cdot45$ at order 32, 192 times the guarantee in Corollary 8.3. A factor of $2^5$ remains unexplained. [Page 11](transversal-divisibility.pdf#page=11) counts the only type of valuation 31 by exact cover. The [question for arbitrary 2-groups](https://doi.org/10.1007/s10623-006-0012-8) remains outside the result.

## Reproduce

Run from the repository root with Python 3.10 or later, assertions enabled, and XeLaTeX for the paper.

~~~sh
make check-divisibility
make divisibility
~~~

The first target compares [check.py](check.py) and [closed_blocks.py](closed_blocks.py) output with [checked.txt](checked.txt). The second typesets the paper twice. The same TeX source also compiles with pdfLaTeX. In the Hexagon source package run `python3 -B anc/check.py` and compare the output with [checked.txt](checked.txt), distributed there as `anc/checked.log`.

| Check | Scope |
| --- | --- |
| Direct counts | Permutations at orders 4 and 8, then used-label counts at orders 4, 8 and 16 |
| Lift counts | All quotient 2-plexes for $q=2,4,8$. Test individual switches on all objects for $q=2,4$ and one representative per type for $q=8$ |
| Marked orbits | At $q=8$, 116,494 objects through zero in 702 linear orbits. Check the full-closure bound on all 690 applicable orbits. At $q=16$, classify the 43,920 objects through zero of the all-four type |
| Skeletons | For $q\le8$, find closed blocks from unions of components. At $q=8$, group all 465,976 objects into four orbits of skeletons and check their multiplicities. Single-atom counts use the type totals |
| Independent fillings | Enumerate 82 fillings outside a line in dimension three. Test all 80 connected choices in each of five regions and in a nested example. Check failures at an earlier and at the current core, and a case with 24 free cells |
| Local stabilizers | Enumerate flag groups of orders 96 and 36,864 and check 960 and 48 marked fillings, respectively. Test index inequalities through dimension 64 and the factorial estimate through 512 |
| Rotation and exact covers | At $q=16$, count 49,248 objects fixed by a specified plane rotation and 351,360 objects made of intercalates. Check all first blocks for $q=2,4,8,16$ |
| Published data | Check $k+\nu_2(N_\lambda)$ on all 50 types, then the divisor, sum, gcd and unique minimum valuation on the 21 types that lift |

[order32.tsv](order32.tsv) records the quotient counts in DJWW's Table 1 as decimal integers. Version 2 uses **actual component sizes in cells** in the first column. The previous file divided sizes by four and included only the 21 types that lift. The full enumeration belongs to DJWW.

The closed-block argument originated in *A sharper uniform power of two* (28 December 2026), an AI-generated working note prompted by Kiwon Choi. The [literature comparison](literature.md) records the scope of the search. The computational checks are finite and the proof awaits human review.
