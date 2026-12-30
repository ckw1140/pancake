# Mathematical research notes

[한국어 안내](README.ko.md) · [Computational checks](#reproduce-the-computations) · [GitHub Actions](https://github.com/ckw1140/pancake/actions/workflows/check.yml)

This collection follows a question about pancake sorting into extremal combinatorics. Each study includes a reading guide, proofs and reproducible computations.

## Main problem · Divisibility of transversal counts

**What always divides the number of transversals in a binary addition table?** A transversal selects one cell in every row and uses each column and each symbol once. The labels here are binary vectors, added bit by bit modulo two.

In [§9, Question 2](https://arxiv.org/pdf/2610.35611v2#page=17), Davis, Jedwab, Wanless and Wiebe ask whether their divisibility theorem can be strengthened. Our [standalone paper](transversal-divisibility/README.md) gives a strictly larger divisor at every order $2^{d+1}$ with $d\ge2$. It works separately for every cycle type in their counting formula.

| Order | DJWW | [Version 1](https://hexagonmath.org/2612.10133v1) | Version 2 |
| ---: | ---: | ---: | ---: |
| 32 | $2^{20}\cdot15$ | $2^{26}\cdot45$ | $2^{26}\cdot45$ |
| 64 | $2^{37}\cdot31$ | $2^{47}\cdot31$ | $2^{47}\cdot31$ |
| 128 | $2^{70}\cdot63$ | $2^{85}\cdot1323$ | $2^{85}\cdot1323$ |
| 256 | $2^{135}\cdot127$ | $2^{155}\cdot127$ | **$2^{156}\cdot127$** |
| 512 | $2^{264}\cdot255$ | $2^{290}\cdot34425$ | **$2^{292}\cdot34425$** |

[Page 3](transversal-divisibility/transversal-divisibility.pdf#page=3) gives the short answer to DJWW. In version 2, [pages 4–8](transversal-divisibility/transversal-divisibility.pdf#page=4) decompose a 2-plex along closed blocks. This gives the exponent $2^d+\binom{d+1}{2}$ for every cycle-type contribution, including disconnected types. The guarantee improves on v1 at all orders from 256 onwards. The proof awaits human review.

At order 32 the guaranteed divisor is **192 times** the DJWW bound. The observed gcd contains another factor of $2^5$. [Page 11](transversal-divisibility/transversal-divisibility.pdf#page=11) independently counts the only type attaining the minimum exponent 31.

[12-page paper](transversal-divisibility/transversal-divisibility.pdf) · [TeX](transversal-divisibility/main.tex) · [Prior work](transversal-divisibility/literature.md) · [Reproduce the checks](transversal-divisibility/README.md#reproduce)

## Featured result · Rectangular permanents

**What is one extra column worth?** With six rows, entries in $[0,1]$ and every row sum equal to two, the largest permanent rises from **8** for a $6\times 6$ matrix to **12** for a $6\times 7$ matrix. Two pairs of rows and two rows sharing the spare column give $2\cdot 2\cdot 3=12$.

For prescribed row sums in $[1,2]$, the [pairs and stars theorem](rectangular-permanents/README.md) gives the exact maximum over all such matrices. Each term of the permanent assigns distinct columns to the rows.

- **One extra column.** Sorting the row sums and scanning the possible pair counts takes $O(n\log n)$ comparisons and arithmetic operations.
- **Several tensor axes.** With only the first-index slice sums prescribed, the maximum depends on the total number of spare labels across the axes.
- **Fixed number of extra columns.** For each fixed $t\ge 2$, computing the maximum is NP-hard. A pseudo-polynomial algorithm applies when the input gives the row sums with a common denominator.
- **Variable number of extra columns.** Deciding whether the maximum is at least **2** is strongly NP-complete, even for matrices with $n=3t$ rows and $t$ extra columns.

The [six-page preprint](rectangular-permanents/rectangular-permanents.pdf) expands [the cover study, §§5–6](cover-extrema/cover-extrema.pdf). [Hexagon v1](https://hexagonmath.org/2612.07058v1) · [Run the optimizer and checks](rectangular-permanents/README.md#reproduce)

## Research index

| Study | Central question | Manuscript |
| --- | --- | --- |
| [Erdős #811 · Rainbow triangles and four-cycles](erdos-811/rainbow-cycles.md) | How many vertices can be the common centre of a rainbow triangle and four-cycle? When can the cycles be disjoint? | [12-page paper](erdos-811/rainbow-cycles.pdf) · [TeX](erdos-811/rainbow-cycles.tex) · [Verification](erdos-811/rainbow-cycles.md#reproduce) |
| [Erdős #811 · Nearly balanced seven-colourings](erdos-811/README.md) | How many copies sharing one vertex survive a small relaxation of the degree condition? | [Korean PDF](erdos-811/Erdos811-Core6_222224.ko.pdf) · [Certificate and checks](erdos-811/README.md#reproduce) |
| [Divisibility of transversal counts in elementary abelian 2-groups](transversal-divisibility/README.md) | Which powers of two and odd factors divide the contribution from each cycle type? | [PDF](transversal-divisibility/transversal-divisibility.pdf) · [TeX](transversal-divisibility/main.tex) |
| [Sharp bounds for rectangular permanents with prescribed slice sums](rectangular-permanents/README.md) | How does the maximum change as we add columns or distribute spare labels among tensor axes? | [PDF](rectangular-permanents/rectangular-permanents.pdf) · [TeX](rectangular-permanents/main.tex) |
| [Weighted exact covers and Latin transversals](cover-extrema/README.md) | How many transversals can survive if each row of a Latin square keeps only two cells? | [PDF](cover-extrema/cover-extrema.pdf) · [TeX](cover-extrema/note.tex) |
| [Addendum to the cover study](cover-extrema/addendum/README.md) | How do balanced sets sharpen the diagonal bound, and how many independent color switches fit on six vertices? | [PDF](cover-extrema/addendum/cover-update.pdf) · [TeX](cover-extrema/addendum/addendum.tex) |
| [Packing diagonal switches in addition tables](cover-extrema/diagonal-packing/README.md) | How many minimum switches can coexist? Exact results at all 30 odd primes through 127. | [PDF](cover-extrema/diagonal-packing/diagonal-packing.pdf) · [TeX](cover-extrema/diagonal-packing/packing.tex) |
| [From local obstructions to exact structure](transferable-lemmas/README.md) | When does blocking every local change force a global pattern? | [PDF](transferable-lemmas/transferable-lemmas.pdf) · [TeX](transferable-lemmas/lemmas.tex) |
| ↳ [§3 · Switch blocks in binary exact covers](transferable-lemmas/switch_blocks/README.md) | Which rows must change together, and how many assignments survive? | [Extract](transferable-lemmas/switch_blocks/switch-blocks.pdf) · [Python](transferable-lemmas/switch_blocks/engine.py) · [TeX](transferable-lemmas/switch_blocks/main.tex) |
| [Pancake sorting](pancake-sorting/README.md) | Can a constant improvement over the asymptotic coefficient $4/3$ be proved for unsigned prefix reversals? | [PDF](pancake-sorting/paper/pancake-bound.pdf) · [TeX](pancake-sorting/paper/main.tex) |

These manuscripts are research drafts. The proposed pancake bound remains open to independent review. The companion notes, cover study, extract and addendum give their own hypotheses and arguments, independently of that bound.

## How the ideas connect

1. **Pancake sorting, §7.** Three local changes each exclude at most one of three phases. To rule out every choice, the exclusions must concern one line and cover three distinct phases.
2. **[Transferable lemmas, §§1–4](transferable-lemmas/README.md#switch-blocks-in-section-3).** With two options per row in an exact cover, Lemma 3.2 identifies the groups that must switch together. Corollary 3.3 turns a minimum change size into count and probability bounds. Section 4 applies the result to multidimensional permanents.
3. **[Cover extrema, §§2–3](cover-extrema/README.md#from-exact-covers-to-transversals).** The same proofs appear as Lemma 2.1 and Corollary 2.2. A cell in a Latin square supplies its column and its symbol. A switch between transversals must change at least three rows, giving an upper bound across menus.
4. **[Rectangular permanents, §§5–6 of the cover study](rectangular-permanents/README.md).** If resources may go unused, switches can also follow paths ending at spare resources. Each spare allows a group of rows to share a new option.
5. **[Transversal divisibility, §§2–3](transversal-divisibility/README.md).** With the row bits fixed, each cycle of column and symbol constraints is a switch block. Restoring the row constraints joins cycles into components. Marking one cell fixes its whole component under any symmetry that preserves the mark and the three roles.
6. **[Erdős #811, Rainbow Cycles §6](erdos-811/rainbow-cycles.md).** Reversing permutation cycles preserves the colour triples used by both proofs. Switch blocks let the checker minimize an integer sum one cycle at a time. A separate program tests every orientation directly.

For example, the cover study gives a maximum of **two** surviving transversals at order six and **four** at order seven, allowing both the square and the two cells in each row to vary. The [worked example and finite checks](cover-extrema/README.md) explain why the size of a switch matters.

The [addendum](cover-extrema/addendum/README.md) fixes the square to be an addition table and requires one retained cell per row to lie on the diagonal. For addition modulo 109, it sharpens the earlier upper bound of **8,192** to an exact maximum of **4,096**. For six-vertex regular graphs of degrees **4 and 5**, the earlier upper bound of eight proper colorings with two allowed colors per edge drops to an exact maximum of **four**.

The [packing study](cover-extrema/diagonal-packing/README.md) settles the diagonal count and weighted probability at every odd prime through 127. At order 73 the exact minimum switch size still permits nine blocks by size alone. The placement check rules out a ninth, lowering **512** to an attained **256**. At 37 a mixed set of block sizes improves the weighted bound. The [literature comparison](cover-extrema/diagonal-packing/literature.md) distinguishes the published minimum sizes from the packing results and identifies the seven earlier cases among the 13 all-dimension constructions.

## Reproduce the computations

Run these commands from the repository root. The Python checks use the standard library. Use Python 3.10 or later and keep assertions enabled.

| Study | Run checks | Inspect the evidence | Rebuild PDF |
| --- | --- | --- | --- |
| Erdős #811 · Rainbow cycles | `make check-811` | [Exceptional vertices](erdos-811/verify_811_fan_59.py) · [Replay](erdos-811/replay.py) · [Expected output](erdos-811/cycles-checked.txt) | `make rainbow-cycles` |
| Erdős #811 · Core6_222224 | `make check-811` | [Integer verifier](erdos-811/verify_811_c3_c4.py) · [Numerical bounds](erdos-811/check_bounds.py) · [Expected output](erdos-811/checked.txt) | [Archived PDF](erdos-811/Erdos811-Core6_222224.ko.pdf) |
| Transversal divisibility | `make check-divisibility` | [Enumeration](transversal-divisibility/check.py) · [Order-32 data](transversal-divisibility/order32.tsv) · [Expected output](transversal-divisibility/checked.txt) | `make divisibility` |
| Rectangular permanents | `make check-rectangular` | [Optimizer](rectangular-permanents/one_spare.py) · [Expected output](rectangular-permanents/checked.txt) | `make rectangular` |
| Pancake sorting | `make check-pancake` | [Verification guide](pancake-sorting/VERIFICATION.md) · [134 exceptional families](pancake-sorting/verification/exceptions.tsv) | `make paper` |
| Transferable lemmas | `make check-notes` | [Tests](transferable-lemmas/check.py) · [Expected output](transferable-lemmas/sample-output.txt) | `make notes` |
| ↳ §3 · Switch blocks | `make check-switches` | [Enumeration](transferable-lemmas/switch_blocks/check.py) · [Applications](cover-extrema/check_switches.py) · [Expected outputs](transferable-lemmas/switch_blocks/README.md#reproduce) | `make switches` |
| Cover extrema | `make check-cover` | [All tests](cover-extrema/README.md#reproduce), including switch blocks and rectangular permanents | `make cover` |
| Cover addendum | `make check-cover-update` | [Balanced sets and constructions](cover-extrema/addendum/README.md#reproduce) · [Expected output](cover-extrema/addendum/results.txt) | `make cover-update` |
| Diagonal switch packings | `make check-packing` | [Cycles](cover-extrema/diagonal-packing/cycles.txt) · [Proof checks](cover-extrema/diagonal-packing/check.py) · [Expected output](cover-extrema/diagonal-packing/checked.txt) | `make packing` |
| **All studies** | **`make check`** | [Workflow](.github/workflows/check.yml) | **`make docs`** |

Only the pancake checks require tools beyond Python and GNU Make. Each run compares the results with the archived output.

The pancake study also needs a C++17 compiler for `make finite` and Z3 for `make formal`. Set `CXX` to choose a compiler. The solver runner accepts `z3` on `PATH` or a system `libz3` discoverable through `ctypes`. On macOS with Homebrew, run `brew install z3` and check `z3 -version`.

The tests check finite instances and selected implications. Each manuscript explains the reasoning needed beyond those checks.

### Build the manuscripts

The PDFs are included. Both Korean Erdős #811 notes are archived as supplied. The English rainbow cycles paper and the rectangular permanent preprint use pdfLaTeX. The other sources use XeLaTeX. To rebuild the available sources and run all checks on Debian or Ubuntu, install the dependencies and run the following commands.

```sh
sudo apt-get update
sudo apt-get install make python3 g++ z3 \
  texlive-xetex texlive-latex-extra texlive-pictures texlive-fonts-recommended lmodern
make check
make docs
```

The build keeps the Hexagon PDF intact and writes its local rebuild to `build/rectangular-permanents.pdf`. It replaces the other PDFs alongside their sources. `make clean` removes the temporary `build/` directory. CI also checks the final TeX logs for unresolved references, missing characters and overfull boxes.

## Adding a study

Give the study a directory named for its topic. In its README, state the question, the hypotheses, the result and its review status. Link to the original idea, the manuscript, the source and any reproducible evidence. For a computational study, keep expected results separate from generated output. Add the study to both indexes and connect its checks and build to the [Makefile](Makefile) and [workflow](.github/workflows/check.yml).

The original pancake manuscript and the companion notes were prepared with AI assistance. The manuscripts cite prior work and make no claim of priority. No repository license has been selected.
