R11-REINTAKE-dhw-seeds (D0-s1-01, verified medium, class P4). Stopped under the orchestrator ruling on mandate 6893738184, item (A): no five-start DHW seed set that replaces the guess anchors with the thermostat's both closes the finding and passes `tests/features.py`'s flat-fee null control on Nehalem. The question and every per-kernel figure are in BLOCKED.md on refs/heads/handoff-wip/r11-reintake-dhw-seeds-r2.

- `optimizer._space_starts` serves both space paths. The DHW path passes `headroom`. Its set is main's five starts, re-anchored on the reference thermostat's demand (E, cut to the headroom): two zones [guess, PR(E), PR(0.35 E), PR(0.20 E), all-off], one zone [guess, PR(E), PR(0.35 E), headroom/2, all-off]. Nothing is added to main's count.
- `tests/stress.py` and `tests/stress_budgets.json` are byte-identical to the merge base. No allowance row, no `COST_BUDGETS` raise, no CPU re-record, no `SOLVE_BUDGET_RATIO` change (ruling items B to D).

## Head

`5fbc6138c2d9df42fadf14cbfd94a5ae0a94e9c2`, merge base `578ebe43c3`. It is not a handoff head: the seat stopped by the stop channel.

## Mutation proof

n/a: stopped before the proof. The ruled seed set fails the null control, and the orchestrator's answer decides which set gets proved.

## Null control

Merge base `578ebe43c3`, same box, `OPENBLAS_CORETYPE=Nehalem`: the flat-fee null control's arithmetic reads `FEE_NULL PASS day 42.97 -> 41.99 night 18.78 -> 18.72`. At this tip: `FEE_NULL FAIL day 42.97 -> 41.97 night 18.78 -> 19.35`. SkylakeX, Haswell and Sandybridge pass at both ends.

## Figures

All figures are in BLOCKED.md on refs/heads/handoff-wip/r11-reintake-dhw-seeds-r2, with their commands: the first call's objective per variant and cell, the fee null per kernel, the DHW sweep and the SkylakeX work rows.

## Red checks

none: no CI run at this tip.

## Forward-carry

- The flat-fee null control blocks the ruled replace-not-add seed set on Nehalem. The stop file asks for a ruling between three options. Carry: R11-REINTAKE-dhw-seeds (pending orchestrator ruling)

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
