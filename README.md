# A proposed strict improvement on the four-thirds bound for pancake sorting

[Read the manuscript (PDF)](paper/pancake-bound.pdf) · [LaTeX source](paper/main.tex) · [Verification guide](VERIFICATION.md) · [Failed families](verification/exceptions.tsv)

**Status — Research draft, 22 December 2026.** The proposed proof is unrefereed. The finite computations and eight SMT-LIB implications are reproducible. The central theorem has no end-to-end machine-checked proof in this repository.

## Companion notes

[From local obstructions to exact structure (PDF)](transferable-lemmas/transferable-lemmas.pdf) · [Notes and tests](transferable-lemmas/README.md) · [Optional shorter proof of Lemma 7.2](transferable-lemmas/replace-7-2.tex)

The notes extract reusable arguments for exact covers, multidimensional permanents, periodic orders and local improvements. They state their own hypotheses and do not rely on the proposed pancake diameter bound. The shorter proof is included separately so the original paper and its references remain intact.

## The question

Let $f(n)$ be the maximum, over all permutations of $n$ distinct letters, of the minimum number of prefix reversals needed to sort them. This is the unsigned pancake problem. The manuscript investigates the claim

$$
\exists\,\delta>0\quad\exists\,n_0\quad\forall n\ge n_0,\qquad
f(n)\leq (4/3-\delta)n.
$$

The estimate is asymptotic. The proof gives no value of $\delta$ or $n_0$ and does not provide a practical sorting routine.

## Main idea

The two-plan method of [Qin, Sun and Wang, version 1](https://arxiv.org/abs/2612.29200v1) retains two edges per three letters on average. A gap of length four between marks adds one third of an edge relative to that baseline. Three well-placed longer gaps restore the starting phase and gain one edge.

The proposed argument passes to a stationary limit of a hypothetical sequence of near-extremal permutations. It first addresses the local compatibility of the modified plans. It then argues that blocking all positive-density improvements would force each line of one order to intersect at least three lines of the opposite order. Exchanging the two orders would bound the same number by two.

## Reproduce the checks

Use Python 3.10 or later, a C++17 compiler, GNU Make and Z3. The Python scripts use only the standard library. The SMT runner accepts either the `z3` executable on `PATH` or a system `libz3` discoverable through `ctypes`.

On macOS with Homebrew, run `brew install z3` to install the solver. Run `z3 -version` to confirm that the executable is on `PATH`.

```sh
make check
```

For individual checks run `make finite`, `make formal` or `make check-notes`. The last target compares the companion results with the [archived output](transferable-lemmas/sample-output.txt). Set `CXX` to choose a different C++17 compiler. Keep Python assertions enabled. The C++ executables are built in a temporary directory.

| Check | Expected result |
|---|---:|
| Local templates | 17 |
| Families of ordered lists | 415,201 |
| Maximal right-end matching states | 1,019,451 |
| All right-end matching states, including maximal | 1,950,056 |
| Identical failed families in both implementations | 134 |
| Four-center order and phase choices | 2,592 |
| Choices satisfying both blocking conditions | 36 |
| SMT-LIB files returning `sat` followed by `unsat` | 8 |

The 134 failed families are inputs to further mathematical reasoning. The programs enumerate local templates. The full claim about permutations of arbitrary size still requires independent mathematical review.

## Build the manuscript and companion notes

Both PDFs are included. To rebuild them, use XeLaTeX with the standard Latin Modern fonts, AMS packages, TikZ, fontspec, titlesec, fancyhdr, booktabs and hyperref. A typical Debian or Ubuntu installation uses the following packages.

```sh
sudo apt-get install make python3 g++ z3 \
  texlive-xetex texlive-latex-extra texlive-pictures texlive-fonts-recommended lmodern
make docs
```

Run `make paper` to rebuild the main manuscript or `make notes` to rebuild the companion. The output files are `paper/pancake-bound.pdf` and `transferable-lemmas/transferable-lemmas.pdf`. Run `make clean` to remove the intermediate `build/` directory. The workflow in [check.yml](.github/workflows/check.yml) runs verification and typesetting as separate jobs.

## Review priorities

1. Check the signed-path and operation hypotheses of Lemma 3 in the cited preprint after the spacing changes, especially the quartet expansion.
2. Check that the catalog in Sections 5–6 covers every permitted family. The B3 argument must exclude `rw` before drawing a conclusion about the successor of `a`.
3. Check the scale ordering and cleanup in Proposition 4.1. The protected radius must be fixed independently of the interval size.
4. Check the stationary choices of external phases, the transport argument and the exchange of colors in Sections 7–8.

The [verification guide](VERIFICATION.md) distinguishes the encoded statements from the mathematical assumptions they use. Independent attempts to find counterexamples to these steps are welcome.

## Provenance

The paper and code were prepared with AI assistance. The author field has been left blank. This distribution asserts no institutional affiliation, peer review or priority. The background results are attributed in the paper. No license has been selected.
