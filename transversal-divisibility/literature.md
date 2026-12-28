# Literature comparison for the divisibility problem

[Paper](transversal-divisibility.pdf) · [Reading guide](README.md) · Checked 28 December 2026

## What was checked

The question asks whether one can strengthen Corollary 8.3 or its underlying Theorem 8.1. Its motivation is the common divisor of the cycle-type contributions at order 32. The paper here strengthens Corollary 8.3 for $C_2^{d+1}$ and proves the result separately for each cycle type.

**Finding.** The latest version listed by [arXiv](https://arxiv.org/abs/2610.35611) was v2, 11 December 2026. [Jedwab's publication list, J66](https://www.sfu.ca/~jed/publications.html) links to an [author version](https://www.sfu.ca/~jed/Papers/Davis%20Jedwab%20Wanless%20Wiebe.%20Transversals.%20Preprint.pdf#page=17) with the same question. The sources located did not contain a follow-up strengthening Corollary 8.3 or a result implying the termwise bounds of Theorem 1.1. This is a bounded literature search. Priority and correctness still need independent review.

## Which results belong to the earlier papers?

| Source | Relevant statement | Relation to this draft |
| --- | --- | --- |
| [McKay, McLeod and Wanless (2006), §3](https://doi.org/10.1007/s10623-006-0012-8) · [author copy](https://users.monash.edu.au/~iwanless/papers/numtransvDCC.pdf) | Theorem 13 gives a factor of three for group orders outside $1\bmod3$. The end of §3 asks about a factor $2^{n-1}$ for 2-groups of order $n$. | The question about all 2-groups predates the survey. Our claim concerns elementary abelian 2-groups. |
| [Wanless, *Transversals in Latin Squares*, §4, p. 13](https://arxiv.org/pdf/0903.5142#page=13) | Reports the small-order divisibility pattern and asks whether it continues. | The exponent proved here is asymptotically $n/2+O((\log n)^2)$, still below the proposed $n-1$. |
| [Davis, Jedwab, Wanless and Wiebe (DJWW), §§2–5](https://arxiv.org/pdf/2610.35611v2#page=11) | Projection to a 2-plex, the graph on its cells, and the lift count for $C_2\times H$. In the split case an admissible type with $k$ components gives $2^{q+k}$ lifts per object, where $q=\lvert H\rvert$. | Section 2 of the draft rederives their count by independent binary switches. |
| [DJWW, Proposition 7.1](https://arxiv.org/pdf/2610.35611v2#page=16) | Each quadrant cut out by a hyperplane in the two roles contains exactly $q/2$ cells of the 2-plex. | Lemma 4.1 deduces that every component with more than $q/2$ cells spans the full space. A proper span would confine it to one quadrant. |
| [DJWW, §§8–9](https://arxiv.org/pdf/2610.35611v2#page=17) | Theorem 8.1 uses a fixed-point-free automorphism subgroup. Corollary 8.3 gives $2^{q+d}(q-1)$ for $q=2^d$. Question 2 asks for a strengthening. | The marked-cell argument already gives a strict gain for $d\ge2$. Lemma 4.2 bounds a Sylow 2-subgroup by extending a pointwise fixed subspace. Proposition 5.2 treats odd factors separately. |
| [DJWW, Tables 1–3](https://arxiv.org/pdf/2610.35611v2#page=19) | Gives exact numerical data, including the order-32 count and the gcd $2^{31}\cdot45$ in Table 1. | The uniform theorem gives $2^{26}\cdot45$ at order 32, a factor of 192 over Corollary 8.3. An independent exact-cover count verifies the sole type with valuation 31. The other 20 nonzero terms use DJWW's data. |

The comparison is with DJWW's **uniform theoretical guarantee**. For small known orders one can read off stronger numerical divisors directly. The proof does not need the table as an input. The [comparison with our first draft](README.md#what-changed-after-the-first-draft) records the separate gain from the Sylow argument proposed in feedback on that draft.

## Other nearby results

- [Best and Wanless, *Parity of transversals of Latin squares*](https://arxiv.org/abs/1912.11230) establish congruences including divisibility by four for orders $2\bmod4$. The orders here are multiples of four.
- [Eberhard, Manners and Mrazović, *An asymptotic for the Hall–Paige conjecture*](https://arxiv.org/abs/2003.01798) estimate the number of complete mappings. A relative asymptotic for the total does not supply these exact divisibility statements.

## Search scope and limitations

The review checked the arXiv version history, the paper and its author copy, author publication listings, arXiv full-text results and web-indexed papers and preprints with web search and Exa. It included unrestricted searches for earlier equivalent results, searches after the first posting on 26 October 2026 and after the revision on 11 December, and domain-restricted searches covering Hexagon, Palomar and MathOverflow.

Searches used the paper title, arXiv identifier `2610.35611`, the author names, Corollary 8.3, 2-plex cycle types, transversal counts in Cayley tables, powers of two, divisibility, 2-adic valuation, complete mappings and orthomorphisms of elementary abelian groups. Complete mappings of these groups are orthomorphisms because subtraction equals addition.

An unindexed manuscript, a recent submission or a theorem in other terminology could change this assessment. The absence of a later arXiv version alone cannot settle it.
