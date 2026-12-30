# Rainbow triangles and four-cycles in balanced edge-colourings

[12-page paper](rainbow-cycles.pdf) · [TeX](rainbow-cycles.tex) · [Korean original](Erdos811-RainbowCycles.ko.pdf) · [한국어 검증 기록](rainbow-cycles.ko.md) · [Research index](../README.md) · [Reproduce](#reproduce)

**Two families in Erdős problem #811 · Research draft of 30 December 2026 · Awaiting independent review**

Colour the edges of $K_{mt+1}$ so that every vertex sees each of the $m$ colours exactly $t$ times. The triangle and four-cycle must use seven distinct colours between them. The note gives the following sufficient conditions.

| Intersection of the cycles | Seven colours | Eight or more colours |
| --- | --- | --- |
| One common vertex, $H$ | For $t\ge59$, at least $\lceil 11t/3\rceil$ vertices can each serve as the centre. | For every $t\ge1$, every vertex can serve as the centre. |
| No common vertex, $J$ | A copy exists for $t\ge10^{16}$. | A copy exists for $t>12(m+1)\binom{m}{3}/m$. |

At order **414**, a balanced seven-colouring has at least **217 possible centres**. Each centre may use a different copy. The [earlier note](README.md) gives a lower bound on the number of copies under a weaker degree condition at much larger orders.

The [cited census](https://github.com/6l5uar/erdos-811/blob/5db4b4afd3ff44381bc9bcc787006103b23d3dde/research/v1_5/README.md) listed $H$ as open under `Core6_222224` at that revision. For $J$ with seven colours, [6l5uar's census](https://github.com/6l5uar/erdos-811) reports a smaller sufficient threshold of $t\ge1{,}285{,}577{,}868$. The note treats both configurations with the same permutation method. It makes no claim of optimality, priority or a full classification for [problem #811](https://www.erdosproblems.com/811).

## Proof checks

- **[Pages 2–4](rainbow-cycles.pdf#page=2)**. The virtual diagonal unit restores the two margins to $t$. Swapping $z$ and $y$ in the real entries gives the symmetry that makes the total score zero. A triangle and a four-cycle through $x$ with disjoint colours can meet again only opposite $x$. Each exceptional vertex forces three triples through it. A triple forces at most two such vertices, giving at most 23 exceptional vertices. Deleting their copies and at most $6t$ more leaves $D\le29t$ deletions. For $t\ge59$ we have $t^2>2D$, and either case of Lemma 1 gives a total score of at least $7\cdot9997t(t-58)>0$.
- **[Pages 5–7](rainbow-cycles.pdf#page=5)**. Without exceptional vertices, Lemma 2 forces a missing colour or a pair meeting every rainbow triangle through $x$. The latter exceeds the edge capacity across the other five neighbourhoods. Given a missing colour $k$ at $x$, fewer than $t/3$ vertices in the six other neighbourhoods miss $k$, and at most $2t$ miss some other colour. Every remaining vertex can be a centre.
- **[Pages 8–9](rainbow-cycles.pdf#page=8)**. On a cycle of $k$ forbidden pairs, removing $r$ vertices in the relevant classes leaves a demand exceeding capacity by at least $(k-r)t-r$. At $m=8$, parity gives $t\ge2$ even for the two-vertex deletion on a four-cycle. The four-transposition case can occur at most at one vertex. Then the virtual copies at all other vertices would force the mean fixed-point count above one. With a single fixed point per copy, at least 12 colour pairs demand more repeated edges than the eight classes can supply.
- **[Pages 10–11](rainbow-cycles.pdf#page=10)**. For $J$, removing copies touching the selected triangles costs at most $3(m+1)\binom{m}{3}t$. At $m\ge8$, the surviving one-fixed-point copies have disjoint sets of marked and fixed colours, forcing $mt^2\le4D$. At $m=7$, the Ramsey recurrence and double count give a lower bound $1.6\cdot10^{-7}t^2$ exceeding the upper bound $1{,}008{,}001{,}680t$ in (4). For a graph $G$ with 2-core $H$ or $J$, take $m=e(G)$ throughout and also require $t\ge\lvert V(G)\rvert-1$ to restore isolated vertices and leaves.

## Certificate provenance

**The English paper uses the checked data below.** The [Korean original](Erdos811-RainbowCycles.ko.pdf#page=6) is archived unchanged. The ZIP and both JSON files mentioned on its page 6 did not accompany it. We reconstructed [Lemma 1](cert_811_fan_59.json) and reused the [reconstructed certificate for Lemma 2](cert_811_c3_c4.json) from the earlier study. Different branch orders and coefficients give different tree sizes. The Korean columns are transcribed run statistics, which we could not reproduce from the original files.

| Check | Lemma 1, Korean | Lemma 1, here | Lemma 2, Korean | Lemma 2, here |
| --- | ---: | ---: | ---: | ---: |
| Trees | 11 | 11 | 8 | 8 |
| Leaves | 704 | 667 | 1,102 | 1,194 |
| Block inequalities | 796,718 | 752,731 | 1,151,688 | 1,250,077 |
| Individual inequalities | 1,241,232 | 1,172,503 | 1,793,075 | 1,944,244 |

The [Lemma 1 checker](verify_811_fan_59.py) derives the 11 cases from 720 eligible witnesses under the 48 relabellings preserving the three triples. The trees are sorted by the lexicographically least triple of fixed-point count, required indices and forbidden indices in each orbit. Each index list is sorted. Every leaf checks a score of at least 9,997 on survivors and uses the subset recurrence to bound the score for each unrestricted mark. The [Lemma 2 checker](verify_811_c3_c4.py) verifies the five extra branches against all 150 ordered pairs of witnesses and caps every coefficient in absolute value at 100,000.

The two checkers share a tree traversal and compare [switch block](../transferable-lemmas/switch_blocks/README.md) minima with individual scores. The [standalone replay](replay.py) imports neither checker. It uses bit masks and checks each full path against individual permutations. It also exhausts all 35,280 marked permutations at every Lemma 1 leaf. The minimum over **23,531,760** scores is $-129{,}881$, above the required $-129{,}961$. The [additional checks](check_cycles.py) enumerate all 40,320 permutations on eight colours to test the two cases in §8 and check numerical margins using exact arithmetic. The general graph arguments still rely on the mathematical proof in the note.

## Reproduce

Run `make rainbow-cycles` from the repository root to build the English paper with pdfLaTeX. Run `make check-811` to compare both studies with the [earlier output](checked.txt) and [additional output](cycles-checked.txt). To check this note alone with Python 3.10 or later and the standard library, run

```sh
cd erdos-811
python3 -I -B verify_811_c3_c4.py
python3 -B verify_811_fan_59.py
python3 -I -B replay.py
python3 -I -B check_cycles.py
```

## Optional search

The [Lemma 1 generator](generate_fan.py) uses one scaled doubly stochastic matrix per mark for unrestricted permutations. Subject to symmetry and a unit mass budget, it maximizes the mass on surviving pairs. When the dual gives enough separation, scaling by 10,000 and rounding costs at most three units in six summands. Otherwise it splits on a triple required by some pairs and forbidden by others. The integer checks are independent of the solver.

The archived search used NumPy 1.26.4 and SciPy 1.14.0. Run from the repository root. Other solver versions can yield different trees. See also the [Lemma 2 search](README.md#optional-certificate-search).

```sh
mkdir -p build
python3 -B erdos-811/generate_fan.py > build/811-fan-trial.json
python3 -B erdos-811/verify_811_fan_59.py build/811-fan-trial.json
```
