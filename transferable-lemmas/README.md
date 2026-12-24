# From local obstructions to exact structure

[Research index](../README.md) · [Read the notes](transferable-lemmas.pdf) · [LaTeX](lemmas.tex) · [Finite tests](check.py) · [Expected output](sample-output.txt)

**Companion notes · 22 December 2026 · Revised 24 December 2026 · Combinatorics and probability**

These notes extract arguments from the [unsigned pancake sorting draft](../pancake-sorting/README.md). Each result has its own hypotheses and is independent of the proposed pancake diameter bound. The notes have not been peer reviewed and make no claim of priority.

Sections 1–2 ask what happens when fixing all but one choice leaves at most one completion. Section 3 identifies the [switch blocks](#switch-blocks-in-section-3) of an exact cover. Section 4 applies the resulting probability bound to multidimensional permanents.

## What to reuse

| Original idea | General statement | Principal limitation |
|---|---|---|
| One forbidden external phase per test | Sections 1–2. Exact exhaustion and a quantitative unique-completion bound | The probability statement requires independent coordinates |
| Two choices per row | [Lemma 3.2](switch_blocks/lemma.tex). The minimal changes are disjoint blocks and every union succeeds | The reference covers every resource once. Each row has one distinct alternative of the same size |
| A lower bound on change size | [Corollary 3.3](switch_blocks/bound.tex). Bound the count and the success probability using $g$ and a block limit $b_0$ | For the probability bound, draws are independent, caps are at least one half and the restrictions survive binary reduction |
| Unrestricted allocations | Theorem 3.1 and Section 4. Pair adjacent caps to attain the optimum for exact covers and multidimensional permanents | Fix each bundle size and allow all bundles of that size |
| Two detours on overlapping windows | Sections 5–6. Affine residue maps and a two-order congruence | The two endpoint equations and overlapping windows must be justified in the new model |
| Tight counting of slots and lengths | Section 7. Threshold counting with explicit defects | Approximate rank conservation needs tail control |
| An internal edge forces shorter companions | Section 8. Deterministic shortest-edge propagation | Both directions must hold on the same line |
| A bounded local edit in a large interval | Sections 9–10. Conflict packing and an illustrative Max-Cut calculation | Recognition may be long-range, but conflicts need a uniform bound |

## Switch blocks in Section 3

[Module guide](switch_blocks/README.md) · [Two-page extract](switch_blocks/switch-blocks.pdf) · [Python](switch_blocks/engine.py) · [Enumeration](switch_blocks/check.py) · [한국어 예제](../README.ko.md#전환-블록-엔진)

**For a fixed menu**, start from a successful assignment. In the example on page 3, one row must exchange two resources together. Its decision links two trades into one block of three rows. The only successful assignments are to keep everything or switch all three rows. In general, $b$ blocks give exactly $2^b$ assignments. The function `decompose` also identifies rows that must stay.

**For a family of menus**, prove a minimum change size $g$ and, if available, an upper bound $b_0$ on the number of blocks. The count is at most $2^{\min(b_0,\lfloor n/g\rfloor)}$. With $g=2$ and no extra restriction, the weighted bound gives Theorem 3.1. In the [order-six Latin square example](../cover-extrema/README.md#from-exact-covers-to-transversals), $g=3$ allows four choices, but $b_0=1$ reduces the bound to two.

The [cover study](../cover-extrema/note.tex) and the switch-block extract use the shared proofs as Lemma 2.1 and Corollary 2.2. Section 2 of the [rectangular permanent preprint](../rectangular-permanents/main.tex) gives a self-contained argument for cycles and paths ending at unused resources.

## Optional replacement for the earlier manuscript

[replace-7-2.tex](replace-7-2.tex) is an optional fragment for Lemma 7.2 of the earlier draft. It uses the original cross-reference labels. Keep the proof through the displayed companion inequality. Replace the text starting with “Send each internal edge” up to, but excluding, the final proof-environment terminator. The fragment uses minimality on one fixed line in place of an expected-length comparison. The earlier probability and transport arguments still supply other hypotheses. The original manuscript is unchanged.

## Reproduce

From the repository root, `make check-notes` compares the [original checks](check.py) with [sample-output.txt](sample-output.txt) and the [switch checks](switch_blocks/check.py) with [their expected output](switch_blocks/checked.txt). The latter reproduce the examples on pages 3 and 5 and test all 5,233 menus in seven small families. Run `make notes` to rebuild the notes and extract. For the cover study's applications as well, run `make check-switches`.

To run both checks directly from this directory, use Python 3.10+ with assertions enabled. No third-party Python package is needed.

```sh
python3 check.py
python3 -B -m switch_blocks.check
```

The original program enumerates small supports with unique completion, two-point extremal choices of capped probability laws, endpoint configurations of windows for periods 3 through 6, rank maps on four slots and periodic edge patterns of periods at most 6 with jumps of absolute length at most 4. It recomputes the Max-Cut constants exactly. The allocation checks maximize over all ordered pairs of distinct alternatives for the listed sizes. For five agents with one resource type, the first pair is fixed by relabeling. The reduction to two alternatives is justified analytically in Section 3.

The code checks the displayed conclusions on these finite families. It is not a machine-checked proof of the general lemmas.

Rebuild the notes from this directory with a standard XeLaTeX installation including AMS packages, TikZ, Latin Modern, fontspec, titlesec, fancyhdr, array, booktabs and hyperref.

```sh
xelatex -halt-on-error -jobname=transferable-lemmas lemmas.tex
xelatex -halt-on-error -jobname=transferable-lemmas lemmas.tex
```

The PDF includes references and a guide to the assumptions. These notes and scripts were prepared with AI assistance.
