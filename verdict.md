Fix review: merge e540d13d5d9fa5a1593565dce98add951037d180
pending-ci: gate

Fourth review round of #4859, a delta review of `0cfc99a3b7..e540d13d5d` (`handoff/r12-fix-4859-r3`). The one blocked item is resolved and its class is closed by command. The second defect the fixer reports, hot water with a derate shipping no space heat, is real at `0cfc99a3b7` and gone here. No new block. "Base" is main `f9d635d981`, the merge base.

## The blocked item: a fixed-speed pump with a derate

`partload_factor` returns an array of the draw's shape on an empty power band, and a float for a float. The previous review's setup, rebuilt (3 kW minimum and maximum, 24 h at 0 C, `winter_typical`, derate 0.2; its starting state was not stated, so absolute figures differ from its table):

| setup, one zone | base | 0cfc99a3b7 | here |
|---|---|---|---|
| unvalved | optimal, 26.395259 | failed, 6460.403695 | optimal, 26.395259 |
| unvalved, hot water | optimal, 33.980639 | failed, 67.477887 | optimal, 33.980639 |
| valved 300 L | optimal, 34.457277 | failed, 102.145806 | optimal, 34.457277 |
| combi 300 L | optimal, 57.916862 | failed, 77.721383 | optimal, 57.916862 |

Two zones read the same way: four failed there, four equal to the base here.

The class, by whole `optimize` solves on three trees: 96 cells over one and two zones, no valve or valve, no hot water, separate tank, combi and wood tank with coil, fixed speed (3 and 6 kW) and modulating (1 to 6, 2 to 3 kW), -8 to 24 C, with and without a start price.

| cells | count | result |
|---|---|---|
| fixed speed, derate 0.2 | 26 | failed at `0cfc99a3b7` in 26; plan and objective equal to the base's in 26 here |
| derate 0 (null control) | 22 | all three trees equal in plan and objective |
| modulating, derate 0.2, heated on the base | 46 | no space heat in 18 at `0cfc99a3b7`, in 0 here |
| modulating, derate 0.2, no heat wanted (summer) | 2 | none on any tree |

By reading: `grep -n "partload_factor("` over the package returns three calls, and only the batch indexes the result; `power_for_heat_per_cop_kw` returns its input on an empty band. No other site makes the assumption.
Carry: dismissed: resolved at this head

## The second repair: arms ranked at the hot water as planned

- A further 144 solves here, 1 to 2.5, 1.5 to 4 and 2 to 3 kW at derates 0.2 and 0.3, -6 and -12 C, two price curves: all `optimal`, least space heat 26.1 kWh.
- The published walk, its trajectories and the objective keep the level of both legs; only `dhw_breach_cost` reads the second walk, and only at a derate above 0.
- The dearest cell against the base, two zones unvalved, 2 to 3 kW, -8 C, 145.542 to 215.709, is the law's price and not a solver loss. Walked under this head's law, the base's own plan leaves the upper floor colder than this head's plan does: least 18.245 against 18.420 C, 2.713 against 2.303 degree hours under 19 C.
Carry: dismissed: resolved at this head

## Notes

- Note: ranking-sibling: `optimizer._hot_water_better`, which decides a re-planned hot-water schedule inside an arm (three calls), still prices the shortfall on the walk at both legs' level, while `_better_objective` now prices it as planned. Its docstring still says it ranks on `_better_objective`'s sum, which no longer holds at a derate, and the body does not name it. Measured: on the 144 solves it is reached in 100, and in 22 the planned reading would decide otherwise. Not a block, because neither reading wins and no house goes unheated: with the planned reading the coldest room moves by at most 0.02 K, the objective by 0.91x to 1.05x, and the published worst shortfall is lower in 10 of 22. Its reading is of the tank that is published. It goes away with the first forward carry, once the planner sizes a charge at both legs' level; that group should settle which reading this ranking keeps, and correct the docstring.
  Carry: R12-SEAM-solver-dhw-legs
- Note: published-shortfall: with a modulating pump and a derate the published tank now falls further under its requirement than the base's did, for example 3.4 against 0.8 K at 2 to 3 kW and -8 C. The base ignored the shared level, so its figure was too good. The body states the residue and carries it.
  Carry: R12-SEAM-solver-dhw-legs
- Note: carry-missing: the body's three forward carries name live, receivable groups of `handoff/audit-r12-roster`, but none of those briefs holds the carried text yet, and each line reads `Carry: dismissed: ... the orchestrator folds this one`. The fold is owed by the merge. This one is the planner's draw at both legs' level.
  Carry: R12-SEAM-solver-dhw-legs
- Note: carry-missing: likewise items dr3-5 and dr1-5.
  Carry: R12-SEAM-solver-objective
- Note: carry-missing: likewise `direct_excess_kw` per circuit.
  Carry: R12-NZONE-PHYSICS
- Note: stale-body: the pull request's body on GitHub is an earlier round's. The body for this head is `handoff-body/r12-fix-4859-r3`, which names this head; it has to be pushed with it.
  Carry: dismissed: settled when the orchestrator pushes the body
- Note: owner-cost: the summer cost of a two-zone unvalved house without hot water (up to 11.35x steps) is still put to the owner in the body, and no ruling was in this packet. Unchanged by this delta.
  Carry: dismissed: already put to the owner in the body

## The rest of the delta

- Main merges. `4fe487e1cb` has no hand resolution (`git show --remerge-diff` prints none). `803e307051` has one, in `tests/features_model.py`: both appended blocks are kept, main's first, one blank line added. The branch's own production and docs diff is line for line the same on both sides of that merge. Current main merges cleanly (`git merge-tree` exits 0).
- `e540d13d5d` changes comments and annotations only: the syntax tree of `tests/features_model.py` without annotations equals its parent's.
- Mutants on copies of this head, `tests/features_model.py`: the empty band back to a bare 1.0 (3 checks red); the rank read from the published walk; `dhw_alone` ignored; always on (3 red); not reaching the combi charge; not reaching the separate tank; reaching the space leg too. All 7 red. An inert comment: green.
- `VERSION`, the manifest, the release notes, `tests/golden` and every policy file are the base's. Every structure budget that moves goes down.
- At this head: `features_model.py` 419 ok, `structure.py` and `class_ratchet.py` pass. `env_drift.py --all` against main: 57 scenarios, no unclaimed drift and no stale fixture, rc 0.
- The instruments behind these figures are this reviewer's. The previous probe published no harness file, only its setup, which is rebuilt here.
- Not run here: the full gate, `entities.py`, `features.py`, `stress.py`, the mutation table, `arch_score.py` and the finders' harnesses. No check run exists for this head.

RESULT merge: 1 of 1 blocked item resolved, 26 of 26 fixed-speed cells equal to the base, 0 of 46 heated houses left without space heat
