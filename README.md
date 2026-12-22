# Mathematical research notes

[한국어 안내](README.ko.md) · [Computational checks](#reproduce-the-computations) · [GitHub Actions](https://github.com/ckw1140/pancake/actions/workflows/check.yml)

This collection began with a question about sorting pancakes. It now brings together research drafts, reusable lemmas and the computations behind them. Each study has its own reading guide, manuscript and source files.

## Research index

| Study | Central question | Manuscript |
| --- | --- | --- |
| [Weighted exact covers and Latin transversals](cover-extrema/README.md) | How many transversals can survive if each row of a Latin square keeps only two cells? | [PDF](cover-extrema/cover-extrema.pdf) · [TeX](cover-extrema/note.tex) |
| [Addendum to the cover study](cover-extrema/addendum/README.md) | How do balanced sets sharpen the diagonal bound, and how many independent color switches fit on six vertices? | [PDF](cover-extrema/addendum/cover-update.pdf) · [TeX](cover-extrema/addendum/addendum.tex) |
| [From local obstructions to exact structure](transferable-lemmas/README.md) | When does blocking every local change force a global pattern? | [PDF](transferable-lemmas/transferable-lemmas.pdf) · [TeX](transferable-lemmas/lemmas.tex) |
| [Pancake sorting](pancake-sorting/README.md) | Can a constant improvement over the asymptotic coefficient $4/3$ be proved for unsigned prefix reversals? | [PDF](pancake-sorting/paper/pancake-bound.pdf) · [TeX](pancake-sorting/paper/main.tex) |

These manuscripts are research drafts. The proposed pancake bound remains open to independent review. The companion notes, cover study and addendum give their own hypotheses and arguments, independently of that bound.

## How the ideas connect

1. **Pancake sorting, §7.** Three local changes each exclude at most one of three phases. To rule out every choice, the exclusions must concern one line and cover three distinct phases.
2. **Transferable lemmas, §§1–4.** The notes ask how often independent choices can meet a constraint when fixing all but one choice leaves at most one completion. For exact covers, a stronger description emerges. With two options per agent, some groups of agents can switch together, independently of the other groups.
3. **Cover extrema, §§2–3.** A cell in a Latin square supplies two resources, its column and its symbol. A switch between transversals must change at least three rows. Section 3 uses that restriction to count the transversals that survive.

For example, the cover study gives a maximum of **two** surviving transversals at order six and **four** at order seven, allowing both the square and the two cells in each row to vary. The [worked example and finite checks](cover-extrema/README.md) explain why the size of a switch matters.

The [addendum](cover-extrema/addendum/README.md) fixes the square to be an addition table and requires one retained cell per row to lie on the diagonal. For addition modulo 109, it sharpens the earlier upper bound of **8,192** to an exact maximum of **4,096**. It also refines the count of independent switches for edge colorings.

## Reproduce the computations

Run these commands from the repository root. The Python scripts use the standard library. Use Python 3.10 or later and keep assertions enabled.

| Study | Run checks | Inspect the evidence | Rebuild PDF |
| --- | --- | --- | --- |
| Pancake sorting | `make check-pancake` | [Verification guide](pancake-sorting/VERIFICATION.md) · [134 exceptional families](pancake-sorting/verification/exceptions.tsv) | `make paper` |
| Transferable lemmas | `make check-notes` | [Tests](transferable-lemmas/check.py) · [Expected output](transferable-lemmas/sample-output.txt) | `make notes` |
| Cover extrema | `make check-cover` | [Five tests](cover-extrema/README.md#reproduce) · [Expected output](cover-extrema/checked.txt) | `make cover` |
| Cover addendum | `make check-cover-update` | [Construction checks](cover-extrema/addendum/check.py) · [Expected output](cover-extrema/addendum/results.txt) | `make cover-update` |
| **All studies** | **`make check`** | [Workflow](.github/workflows/check.yml) | **`make docs`** |

The lemma and cover checks need only Python and GNU Make. Each run compares the results with the archived output.

The pancake study also needs a C++17 compiler for `make finite` and Z3 for `make formal`. Set `CXX` to choose a compiler. The solver runner accepts `z3` on `PATH` or a system `libz3` discoverable through `ctypes`. On macOS with Homebrew, run `brew install z3` and check `z3 -version`.

The tests check finite instances and selected implications. Each manuscript explains the reasoning needed beyond those checks.

### Build the manuscripts

The PDFs are included. To rebuild them with XeLaTeX and run all checks on Debian or Ubuntu, install the dependencies and run the following commands.

```sh
sudo apt-get update
sudo apt-get install make python3 g++ z3 \
  texlive-xetex texlive-latex-extra texlive-pictures texlive-fonts-recommended lmodern
make check
make docs
```

The build replaces the PDFs alongside their sources. `make clean` removes the temporary `build/` directory. CI also checks the final TeX logs for unresolved references, missing characters and overfull boxes.

## Adding a study

Give the study a directory named for its topic. In its README, state the question, the hypotheses, the result and its review status. Link to the original idea, the manuscript, the source and any reproducible evidence. For a computational study, keep expected results separate from generated output. Add the study to both indexes and connect its checks and build to the [Makefile](Makefile) and [workflow](.github/workflows/check.yml).

The original pancake manuscript and the companion notes were prepared with AI assistance. The manuscripts cite prior work and make no claim of priority. No repository license has been selected.
