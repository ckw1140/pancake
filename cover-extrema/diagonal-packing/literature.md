# Prior work on packing diagonal switches

[Research note](diagonal-packing.pdf) · [Proof checks](check.py) · [Results](checked.txt) · Literature checked 25 December 2026

The question is how many transversals can coexist **in one menu** of the addition table of an odd prime field. Each row retains its diagonal cell and one other cell. The weighted question prescribes the same diagonal probability $m\in[1/2,1]$ in each independent row.

**The main results to compare are the packing obstructions at 73 and 37.** The sources below give bounds on a single change, computations of minimum balanced sets, or constructions in related models. The search found no equivalent result for the two obstructions or the resulting weighted optima. This search cannot establish priority.

## Which ingredients were already known?

| Ingredient | Source and scope |
| --- | --- |
| Minimum size $g=\alpha(p)$ of a nonempty set in which each point is a midpoint of two distinct members | [Nedev and Quas, *Balanced sets and the vector game*, §6 (2008)](https://web.uvic.ca/~aquas/papers/paper31.pdf#page=7) report exhaustive computations through 650. All 30 values used here are covered. Their §7, Problem 2 asks about uniqueness up to affine equivalence. The orbit checks here concern only 37 and 73. |
| Finding a minimum set | [Cuong, Nedev, Tin and Tu, §3.2, Algorithm 1 (2013 manuscript)](https://www.academia.edu/122413700/Analyzing_Visualizing_and_Searching_for_small_size_Balanced_sets) normalize a triple and supply missing endpoints recursively. The [implementation](../addendum/check.py) also lets us retain all ties at the minimum for the packing search. |
| General lower bound $g_0=\lceil\log_2(8p/3)\rceil$ | [Nedev, Corollary 9 (2012)](https://doi.org/10.1016/j.tcs.2012.06.016) proves $g\ge g_0$. [Cuong, Nedev and Zungeru (2024)](https://doi.org/10.1016/j.sciaf.2024.e02252) give constructions of small balanced sets, including minimum sets for a family containing 5, 11 and 43. |
| Distance of a transversal from the diagonal | [Cavenagh, Donovan and Demirkale (2017), Corollary 23](https://www.combinatorics.org/ojs/index.php/eljc/article/download/v24i3p15/pdf/#page=11) give a lower bound on the number of changed rows. The [preprint](https://arxiv.org/pdf/1607.04429#page=14) numbers this Corollary 6.2. |

The [checker](check.py) first computes each minimum without a table of lower bounds. It then compares the result with the first primes attaining sizes 3 through 9 in Nedev and Quas, namely 3, 5, 7, 13, 23, 41 and 79. The next threshold is 157. The only decrease in our range is $g(43)=7$.

## What the packing test adds

For a block $C$, both $x\mapsto f(x)$ and $x\mapsto(x+f(x))/2$ must permute $C$. Balance is a necessary condition. An upper bound can therefore allow all balanced sets. For the lower bound, the [cycles](cycles.txt) certify both permutation conditions on **disjoint** sets.

The benchmark for the five count reductions is the general formula $2^{\lfloor p/g_0\rfloor}$ in the [repository addendum, Proposition 2.1](../addendum/cover-update.pdf#page=2). It is an internal comparison. At 47, 79, 83 and 89, substituting the published minimum sizes already gives the improved upper bounds. The certificates show that they are attained.

| Order | What the known sizes permit | What the exhaustive test rules out | Consequence |
| --- | --- | --- | --- |
| 73 | Nine blocks of size at least eight | Fix the first minimum set by affine symmetry. None of the 24,430 packings of eight minimum sets through it leaves a balanced set of size eight or nine. | Eight switches attain **256** transversals. The size bound alone gives 512. |
| 37 | Five blocks of size seven | None of the 1,584 packings of four minimum sets through a fixed first set leaves a balanced seven-set. | The count stays at **32**. Sizes $7,7,7,7,8$ maximize success and strictly lower the size-based probability bound for $1/2<m<1$. |

For the other 28 primes, the certificates attain $\lfloor p/g\rfloor$ blocks of size $g$. The [switch lemma](../../transferable-lemmas/switch_blocks/README.md) then gives both extrema. Some of these cases were already explicit in this repository.

## What carries over to vector spaces?

[Theorem 2](diagonal-packing.pdf#page=4) concerns coordinatewise addition in $\mathbb F_p^d$. It permits any prescribed set of $p^d\bmod g$ uncovered points. For $d>1$, addition modulo $p^d$ defines a different group.

| Line packing | Primes | Relation to earlier work in the repository |
| --- | --- | --- |
| One point unused | 5, 11, 43 | The [original note, §4](../cover-extrema.pdf#page=4) gives the all-dimension extrema. |
| One point unused | 13, 29, 109, 127 | The [addendum, Proposition 2.1](../addendum/cover-update.pdf#page=2) gives the all-dimension extrema. |
| One point unused | 19, 41 | Use all lines through the unused point. At 41 the earlier subgroup argument also works with the known $g=8$, since $27$ and $(1+27)/2=14$ both belong to the subgroup of order eight. The comparison $2^{240}$ versus $2^{210}$ in dimension two uses the addendum's general bound. |
| Two points unused | 7, 23, 83, 101 | The [construction](lift.py) pairs omitted heights and fills horizontal layers by induction under the numerical hypotheses in Theorem 2. |

## Nearby problems and search limits

- [Davis, Jedwab, Wanless and Wiebe, §§4–5](https://arxiv.org/pdf/2610.35611#page=5) use components of a 2-plex in a transversal construction over groups of even order. The menu here need not use each column or symbol twice.
- [Cavenagh and Wanless, Theorem 5](https://users.monash.edu.au/~iwanless/papers/bntransDAM.pdf#page=7) classify intersection sizes for two freely chosen transversals. [Marbach](https://arxiv.org/abs/1407.5174) studies stable intersections of several transversals in back circulant squares. A common intersection size does not specify which changes can be made independently from the fixed diagonal.
- [Bedert, §4, Definition 6 and Corollaries 3–4](https://arxiv.org/pdf/2303.15134#page=8) uses the existence of two disjoint balanced subsets to distinguish reducible sets and derive size bounds in abelian groups. The present test asks for the maximum number of disjoint subsets of specified sizes in the whole field.
- [Fear and Wanless, Lemma 1](https://arxiv.org/pdf/2101.00859#page=3) give a coset criterion for cyclotomic orthomorphisms. [Bors and Wang](https://arxiv.org/abs/2105.00140) consider prescribed cycle types. The block condition above requires the normalized symbol map to preserve each individual block as well.

The search covered web-indexed journal articles and author manuscripts, arXiv titles, abstracts and full text, and web searches restricted to Hexagon and Palomar. Terms included balanced sets modulo a prime, disjoint affine images, orthogonal trades, distance from the main diagonal, 2-plexes, back circulant transversals, complete mappings, orthomorphism cycle types, and finite vector space packings with prescribed holes. Searches also used the exceptional orders 37 and 73. Different terminology, unindexed work or a more general theorem could change the assessment.
