# A proposed strict improvement on the four-thirds bound for pancake sorting

[Research index](../README.md) · [Read the manuscript (PDF)](paper/pancake-bound.pdf) · [LaTeX source](paper/main.tex) · [Verification guide](VERIFICATION.md) · [Failed families](verification/exceptions.tsv)

**Status — Research draft, 23 December 2026.** The proposed proof is unrefereed. Three implementations agree on the finite classification. Nine SMT-LIB checks and a separate [Lean development](formal/lean/) cover selected implications. The central theorem has no end-to-end machine-checked proof here.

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

## Changes in this revision

- Section 2 fixes the signs of contracted blocks and counts conflicts at the end of each operation. The preparatory rows are part of that operation.
- Section 3 gives two B3 examples in which the order of the quantifiers changes the answer. The longest row has five visits before quartet expansion and seven after it.
- Section 4 fixes the protected radius before the interval length and separates the gain from the losses at interval ends and during cleanup.
- Sections 5–6 use the center recording the B3 endpoint and derive the final contradiction on the line directly after saturation.
- Sections 7–8 use a shortest internal edge, give explicit spacing conditions for both detours and track the two extremes in overlapping triples.

## How this led to the next two studies

In Section 7, three proposed changes can each rule out one of three phases. For these exclusions to block every assignment, they must concern the same line and rule out three different phases. The [companion notes](../transferable-lemmas/README.md) start with this observation and ask what survives when the number of choices and the constraints change.

Sections 3–4 of those notes develop an exact-cover bound. The [study of Latin transversals](../cover-extrema/README.md) takes that bound as its starting point. Both studies state their own hypotheses and can be read independently of the proposed diameter bound.

Lemma 7.2 now uses the minimum-length argument from the [companion proof fragment](../transferable-lemmas/replace-7-2.tex). Its insertion instructions refer to the earlier draft.

## Reproduce the checks

Run these commands from the repository root after [installing the dependencies](../README.md#reproduce-the-computations).

```sh
make check-pancake
make paper
```

Use `make formal` for the [nine SMT files](formal/) or `make finite` for the [three C++ implementations](verification/) and their Python cross-checks. With Lean 4.19.0 available, run the optional kernel checks separately.

```sh
python3 pancake-sorting/formal/lean/check.py
```

The [verification guide](VERIFICATION.md) explains which hypotheses each check needs.

| Check | Expected result |
|---|---:|
| Local templates | 17 |
| Local coordinate assignments compared to the templates | 18,302 |
| Candidate plans across the templates | 5,046 |
| Families of ordered lists | 415,201 |
| Maximal right-end matching states | 1,019,451 |
| All right-end matching states, including maximal | 1,950,056 |
| Signed replays in passing families | 1,949,804 |
| Of these, replays with an expanded quartet | 1,923,466 |
| Identical failed families in all three implementations | 134 |
| Four-center order and phase choices | 2,592 |
| Choices satisfying both blocking conditions | 36 |
| SMT-LIB files returning `sat` followed by `unsat` | 9 |

The 134 failed families are inputs to further mathematical reasoning. The programs enumerate local templates. The full claim about permutations of arbitrary size still requires independent mathematical review.

## Review priorities

1. Check the signed-path and operation hypotheses of Lemma 3 in the cited preprint after the spacing changes, especially the quartet expansion.
2. Check that the catalog in Sections 5–6 covers every permitted family. The B3 argument must exclude `rw` before drawing a conclusion about the successor of `a`.
3. Check that the protected data in Proposition 4.1 suffice for every possible partner and preliminary operation, and that discarding a damaged test cannot trigger further losses in another protected set.
4. Check the stationary transport in Section 5, recurrence of compatible tests and the exchange of colors in Sections 7–8.

The [verification guide](VERIFICATION.md) distinguishes the encoded statements from the mathematical assumptions they use. Independent attempts to find counterexamples to these steps are welcome.

## Provenance

The paper and code were prepared with AI assistance. The author field has been left blank. This distribution asserts no institutional affiliation, peer review or priority. The background results are attributed in the paper. No license has been selected.
