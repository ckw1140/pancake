# Conditional proofs for pancake sorting

[Study](../../README.md) · [Manuscript](../../paper/pancake-bound.pdf) · [Verification guide](../../VERIFICATION.md)

Run both commands from the repository root. The first verifies the enumeration and SMT files. The second requires Lean 4.19.0 with its bundled standard library. If using elan, the [toolchain file](lean-toolchain) selects the version.

```sh
make check-pancake
python3 pancake-sorting/formal/lean/check.py
```

[check.py](check.py) copies the sources into a fresh temporary directory and generates `Archive.lean` from [exceptions.tsv](../../verification/exceptions.tsv). It compiles 15 source modules plus the generated module. It rejects warnings and checks the `#print axioms` reports for selected declarations. The allowed dependencies are `propext`, `Classical.choice` and `Quot.sound`. The generated lists describe data. Their correspondence with the outcome of a plan search is checked separately by the three enumerations.

## Reading the proofs

| Section | What Lean derives | What the application still needs |
|---|---|---|
| 2 | [Prefix](Prefix.lean) lifts a signed reversal sequence to the concatenated letters and proves cost inequalities. | Compatible signed blocks and the two-plan estimate. |
| 4 | [Packing](Packing.lean) chooses phases and a separated subfamily. [Transfer](Transfer.lean) shows that a linear saving survives the stated losses. | Enough candidate roots, the neighborhood bounds and actual plans satisfying `Realized`. |
| 5 | [Records](Records.lean) proves that the two records per center do not collide. [Stationary](Stationary.lean) proves saturation by summing over bounded displacements. | A measurable, shift-equivariant record map and the fields of `Stationary.Law`, including stationarity, bounded convergence and countable intersection of almost-sure events. |
| 5–6 | [Facing](Facing.lean) excludes a normalized facing configuration. [Residual](Residual.lean) filters B3 and proves `no_SS`. [AfterSaturation](AfterSaturation.lean) derives the contradiction using both endpoints of each center. | The assigned coordinates, incidence and successor properties of each failed test. |
| 5–6 | [ArchiveBridge](ArchiveBridge.lean) derives `impossibleF` and `noRecordedFailures` from the named edges, recorded positions and paths for consecutive letters of an archived word. A list separator requires no path. | The reduction of real tests to those words and paths, saturation and acyclicity of the successor order. |
| 7–8 | [PancakeAudit](PancakeAudit.lean), [Internal](Internal.lean) and [Endgame](Endgame.lean) derive fixed phase exclusions, exclude internal edges and connect the inverse maps to an incidence contradiction. | Success and incompatibility hypotheses, the elementary test rules in both orientations and actual line coordinates. |
| 8 | [Placement](Placement.lean) and [Detours](Detours.lean) construct separated triples with detours. `Placement.contradiction` takes `Facts` for both orders on the same vertex set. | Recurrence of bounded-radius tests and `NoEscape`, which says that compatible detours with the required clearance would give a forbidden gain. |

## How the finite estimate matches Section 4

Choose $a$ with $1/a\le \rho$, set $V=V(R)$ and $D=V(2R)$, and put $B=4a\,3^m D$. The selection proof produces at least $n/B$ arrangements. For $s$ selected arrangements and $\lambda$ intervals, `Transfer.Realized` asks for a retained edge count $e$ satisfying

$$
  2n+s \le 3e+3L\lambda,\qquad d+e\le 2n+C\lambda+q.
$$

Here $L$ bounds the cleanup loss per interval, $C$ bounds the interval cost of the two plans and $q$ bounds the remaining sublinear error. Choose $K\ge \max(32aV,24B(L+C))$ first. For $K\lambda\le 2n$ and $12Bq\le n$, `finite_transfer` proves $6Bd+n\le 8Bn$. This conditional calculation depends on the protected data from the putative limit. No universal numerical saving follows from this check alone.

[InterfaceModels](InterfaceModels.lean) gives two counterexamples to weakened hypotheses. One illustrates the need to exclude a completely occupied line. The other illustrates why the overlapping triples matter. Both concern intermediate implications.

The formalization leaves the local-limit construction, the geometric coverage of the templates and the application of the external plan estimates to mathematical review.
