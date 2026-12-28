# Switch blocks in binary exact covers

[Companion notes, §3](../README.md#switch-blocks-in-section-3) · [한국어 예제](../../README.ko.md#전환-블록-엔진) · [Two-page extract](switch-blocks.pdf) · [Python module](engine.py) · [Expected output](checked.txt)

**Which rows must change together?** Start with an assignment that uses every resource exactly once. Give each row one different alternative of the same size as its reference bundle. The minimal nonempty changes that still use every resource exactly once are unique, disjoint blocks. Each block can switch independently. Rows outside the blocks must stay.

The [companion notes](../lemmas.tex) give the general results in Section 3. The cover study and the two-page extract use the same TeX sources under their own numbering.

| Shared proof | Companion notes | [Cover study](../../cover-extrema/note.tex) and [extract](main.tex) |
| --- | --- | --- |
| [Independent switches](lemma.tex) | Lemma 3.2 | Lemma 2.1 |
| [Minimum change bound](bound.tex) | Corollary 3.3 | Corollary 2.2 |

The [rectangular permanent preprint](../../rectangular-permanents/main.tex) treats unused resources separately in §2. Its Lemma 2.1 bounds the total weight of paths ending at one unused resource.

The [transversal divisibility paper](../../transversal-divisibility/README.md) uses this module to check binary lifts of 2-plexes. With row bits fixed, each alternating column-symbol cycle is one switch block. Restoring the row edges gives the components used in the marked-cell argument.

## Decompose a fixed menu

Run the examples from `transferable-lemmas/` with Python 3.10 or later.

Six workers each cover one shift. The entries in each pair are the reference shift and the alternative.

```python
from fractions import Fraction
from switch_blocks import decompose

menus = [
    ({"A"}, {"B"}), ({"B"}, {"A"}),
    ({"C"}, {"D"}), ({"D"}, {"E"}), ({"E"}, {"C"}),
    ({"F"}, {"E"}),
]
plan = decompose(menus, resources="ABCDEF")
assert plan.blocks == ({0, 1}, {2, 3, 4})
assert plan.fixed == {5}
assert plan.minimum_change == 2
assert plan.count == 4
assert plan.probability([Fraction(1, 2)] * 6) == Fraction(1, 16)
```

Nobody else can cover F, so worker 5 must stay. Workers 0 and 1 can trade, workers 2–4 can rotate, or both groups can change. Keeping the original schedule gives the fourth solution.

- Supply one pair of bundles per row, in order. A bundle contains distinct hashable resource IDs. Bundle sizes may differ **between** rows. Use labels such as `("room", 3)` and `("proctor", 3)` for different resource types.
- The reference must already be a partition. By default its union defines the universe. Pass `resources=` to detect omitted resources too. Overlaps, outside resources, identical options and unequal sizes raise `ValueError`.
- Blocks contain zero-based row indices and are ordered by their first row. If every row is fixed, `minimum_change` is `None` and `count` is one.
- `plan.changes()` lazily yields the $2^b$ successful sets of changed rows, including the empty set. Counting and computing the probability require no enumeration.
- `plan.probability(p)` uses independent probabilities of the **reference** choices in input order. Each fixed row contributes $p_i$. A block contributes the probability that all stay plus the probability that all switch. Use `Fraction` for rational input.

### How the algorithm finds the blocks

Ignore resources retained by the same row in both options. If a row would release a resource that no remaining alternative gains, fix that row and remove its proposed gains. Repeat until no further row is forced.

Every remaining loss has a taker. Equal bundle sizes give equal totals of losses and gains, so each loss has exactly one taker. Both rows must make the same decision. The connected components of these links give the blocks. This takes expected linear time and space in the input size with hash tables. The proof in Lemma 3.2 uses marked cycles to obtain the same minimal changes.

## Bound a family of menus

Prove a lower bound $g\ge 2$ on the size of every nonempty successful change. If the application separately limits the number of blocks, pass that limit as `b0`. The count bound is $2^a$ with $a=\min(b_0,\lfloor n/g\rfloor)$. Omitting `b0` uses $a=\lfloor n/g\rfloor$.

```python
from fractions import Fraction
from switch_blocks import count_bound, probability_bound

assert count_bound(109, g=8) == 8192
assert count_bound(109, g=9) == 4096
assert count_bound(6, g=3, b0=1) == 2
assert probability_bound([Fraction(1, 2)] * 6, g=3, b0=1) == Fraction(1, 32)
```

`probability_bound(caps, g, b0)` accepts per-bundle caps in $[1/2,1]$ and sorts them internally. For larger menus with at least two distinct options per row, the probability bound applies when the hypotheses hold after reduction to the two best options per row. The counting statement is for binary menus.

| Application | Row and resources | Information supplied by the application |
| --- | --- | --- |
| [Latin square, §3](../../cover-extrema/README.md#from-exact-covers-to-transversals) | A row chooses one column and one symbol | $g=3$ in general. Order five needs four changes. Order six allows at most one block. |
| [Addition modulo 109](../../cover-extrema/addendum/README.md#what-changes) | Row $x$ chooses column $y$ and symbol $x+y$ | With the diagonal retained, the balanced-set bound gives $g=9$. |
| [Addition modulo 73](../../cover-extrema/diagonal-packing/README.md) | Same resources with the diagonal retained | $g=8$ permits nine blocks by size. Packing gives $b_0=8$, so `count_bound(73, 8, 8)` is 256. |
| [Regular edge coloring, §7](../../cover-extrema/README.md#what-to-read) | Edge $uv$ in color $c$ uses $(u,c)$ and $(v,c)$ | Alternating cycles give $g=4$. The six-vertex cases have $g=6$. |

**Attainment needs a construction.** For addition modulo 109, take column $x$ as the reference and $16x$ as the alternative, using column 1 instead at zero. The [application checks](../../cover-extrema/check_switches.py) find twelve nine-row blocks and fixed row zero. This realizes all $2^{12}=4{,}096$ choices. The [addendum](../../cover-extrema/addendum/cover-update.pdf) supplies the lower bound on switch size for every permitted menu.

## Limits in scheduling and deployment

Shifts, failover slots, exam room and time pairs, or deployment targets can serve as resources when each must be used once. A block then identifies the rows that must move or roll back together. Extra constraints such as precedence or downtime require their own checks.

Even one spare can break independence. Give two workers their own shifts A and B and the same fallback C. If a shift may remain unused, either worker can move alone but they cannot both move. There are three schedules. See [rectangular permanents](../../rectangular-permanents/README.md) for the model with spares.

## Reproduce

From the repository root, `make check-switch-core` tests the module against [checked.txt](checked.txt). The target `make check-switches` also checks the applications against [switches.txt](../../cover-extrema/switches.txt). Run `make switches` to rebuild the extract alone or `make notes` to build both PDFs. The individual commands for the checks are

```sh
PYTHONPATH=transferable-lemmas python3 -B -m switch_blocks.check
PYTHONPATH=transferable-lemmas python3 -B cover-extrema/check_switches.py
```

- [Direct enumeration](check.py) tests all 5,233 menus across seven reference size profiles. It compares minimal changes, fixed rows, every successful set and exact probabilities. It also tests invalid inputs and three 4,096-row cases without enumerating their schedules.
- [Application checks](../../cover-extrema/check_switches.py) reuse the Latin witnesses of orders 3–15, all seven multipliers from the addendum and five edge-coloring constructions. Run `make check-cover` and `make check-cover-update` for the original independent computations.
