# From local obstructions to exact structure

[Research index](../README.md) · [Read the notes](transferable-lemmas.pdf) · [LaTeX](lemmas.tex) · [Finite tests](check.py) · [Expected output](sample-output.txt)

**Companion notes · 22 December 2026 · Combinatorics and probability**

These notes extract arguments from the [unsigned pancake sorting draft](../pancake-sorting/README.md). Each result has its own hypotheses and is independent of the proposed pancake diameter bound. The notes have not been peer reviewed and make no claim of priority.

For the path to [Weighted exact covers and Latin transversals](../cover-extrema/README.md), read Sections 1–2 on unique completion, then Sections 3–4 on exact covers and permanents. The later study uses the switching argument from Section 3 to account for the minimum number of rows that must change.

## What to reuse

| Original idea | General statement | Principal limitation |
|---|---|---|
| One forbidden external phase per test | Sections 1–2. Exact exhaustion and a quantitative unique-completion bound | The probability statement requires independent coordinates |
| Coverage by one selection per slot | Sections 3–4. A sharp exact-cover bound and its multidimensional permanent specialization | Each agent needs a fixed number of resources and the per-bundle caps are at least one half |
| Two detours on overlapping windows | Sections 5–6. Affine residue maps and a two-order congruence | The two endpoint equations and overlapping windows must be justified in the new model |
| Tight counting of slots and lengths | Section 7. Threshold counting with explicit defects | Approximate rank conservation needs tail control |
| An internal edge forces shorter companions | Section 8. Deterministic shortest-edge propagation | Both directions must hold on the same line |
| A bounded local edit in a large interval | Sections 9–10. Conflict packing and an illustrative Max-Cut calculation | Recognition may be long-range, but conflicts need a uniform bound |

## Optional replacement for the earlier manuscript

[replace-7-2.tex](replace-7-2.tex) is an optional fragment for Lemma 7.2 of the earlier draft. It uses the original cross-reference labels. Keep the proof through the displayed companion inequality. Replace the text starting with “Send each internal edge” up to, but excluding, the final proof-environment terminator. The fragment uses minimality on one fixed line in place of an expected-length comparison. The earlier probability and transport arguments still supply other hypotheses. The original manuscript is unchanged.

## Reproduce

From the repository root, run `make check-notes` to compare the results with [sample-output.txt](sample-output.txt) and `make notes` to rebuild the PDF. To run the script directly from this directory, use Python 3.10+ with assertions enabled. No third-party Python package is needed.

```sh
python3 check.py
```

The program enumerates small supports with unique completion, two-point extremal choices of capped probability laws, endpoint configurations of windows for periods 3 through 6, rank maps on four slots and periodic edge patterns of periods at most 6 with jumps of absolute length at most 4. It recomputes the Max-Cut constants exactly. The allocation checks maximize over all ordered pairs of distinct alternatives for the listed sizes. For five agents with one resource type, the first pair is fixed by relabeling. The reduction to two alternatives is justified analytically in Section 3.

The code checks the displayed conclusions on these finite families. It is not a machine-checked proof of the general lemmas.

Rebuild the notes from this directory with a standard XeLaTeX installation including AMS packages, TikZ, Latin Modern, fontspec, titlesec, fancyhdr, array, booktabs and hyperref.

```sh
xelatex -halt-on-error -jobname=transferable-lemmas lemmas.tex
xelatex -halt-on-error -jobname=transferable-lemmas lemmas.tex
```

The PDF includes references and a guide to the assumptions. These notes and scripts were prepared with AI assistance.
