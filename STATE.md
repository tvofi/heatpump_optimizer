# State, R13-COP-LEARNER

Branch: `handoff-wip/r13-cop-learner-wip` 12d788ac02de9a8ad5fbc83c53c1b62444087b76 (main 33fe6194ce merged in). Nothing is handed in: RESULT.md stays INCOMPLETE.

## Done

- Repairs for all five findings (#5116, #5133, #5256, #5257, #5274), with tests (section R13-COP-LEARNER of tests/features_model.py, 38 checks, all pass at this head).
- Live review L1 to L15 mended earlier; L16 and L17 mended at this head. `plan_echo.py` now compares the mean share where the walk ENDS with where it began (an echo below half the walk); begins anew on clean means where the share fits neither; sends a scale that meets a clamp without a clear answer back to the configured one and reads that step; leaves out a draw at the pump's maximum; widens its band by the share's own scatter; tells another hand's scale from a batch of held rows by the scale in force.
- tests/features.py: the stale `_max_pump_rise` / `compute_cop` entry of the humidity allow-list is gone (not re-run since).

## Measured at this head's production code (reviewer's probes of 1a9b3c8301, real coordinator)

- random_homes.py 0 160: mean error main / now: power-led without hot water 0.291 / 0.044, hot water at its own power 0.330 / 0.035, both power-led 0.384 / 0.098. All heat-led and cycling kinds as main or better, no home worse than main by more than 0.02.
- learner_loop.py step 0.74:1.15, 0.7:1.1, 1.35:0.75: 1.150, 1.100, 0.750. learner_loop.py maximum 0.7 0.8 60 2: as main (last run one cut earlier).
- p24_summer_after_a_winter.py own 0.6 0.9 0.02 4: the summer stands at 1.00 about half the time, main stays at 1.60; the winter after it is at 0.90 in all four.
- random_homes.py 160 480, 320 other homes: mean error main / now: power-led 0.371 / 0.060, with own-power hot water 0.352 / 0.080, both power-led 0.384 / 0.040; heat-led kinds lower or equal. Worse than main by more than 0.02 in 4 homes, all cycling pumps: 284 (+0.169), 357 (+0.064), 208 (+0.043), 427 (+0.021). This is OPEN: no kind of house may be worse off.

## Not run at this head

The scoped gate, mutants, pins, null control, the 33 scenarios, p20 to p23, cop_walk.py, closures, structure, typing ruler, doc_claims, archscore. Figures of an earlier cut are not to be quoted.

## Next, in order

1. Mend the 4 cycling homes. What was read there: in 284, 357 and 208 the share stands near 0 from the first row of the watch, where a true scale of 1.3, 0.8 or 0.7 should put it 0.22 to 0.36 away. Likely cause, not yet tried: `MeasuredCop._judge_ratio` lets through only intervals within `COP_ASK_TOLERANCE` (15 %) of the ask, or near the walking ratio, until the ask evidence says `follows`; the watch is fed after that gate (`_fold_cop_evidence`), so it averages a selected share that stands near the ask whatever the scale. Candidate: feed the watch every measured interval before the ratio gates, folded or not. Asking for a walk longer than three standard errors of the share was tried: it leaves 284, 357 and 208 as they are. Then repeat homes 0 to 480 on both trees: `PYTHONPATH=custom_components:tests:tests/hastub python3 probes/random_homes.py <from> <to> <out> real`, and `cmp_random_homes.py`.
2. Reviewer's other probes, then `tests/structure.py`, typing ruler, `tests/doc_claims.py`, `tests/closure.py no-copies`, and the scoped gate on a frozen tree.
3. Mutants, then pins: `tests/mutation_table.py --scope changed --pin-killed --scripts tests/features_model.py`, triage equivalents, `--max 0`.
4. Null control on both trees: `dev/audit/harnesses/r13_cop_learner.py --null OUT`, then `--compare`. Archscore before and after.
5. Rebuild the history so that coordinator.py is one last commit; push to `handoff-wip/r13-cop-learner`; body, prepr with the code steps skipped, RESULT.md.

## Ruled out

- An experiment on the scale for every power-led pump (L1 to L5, L8 to L10): withdrawn for the passive watch.
- Judging by the extremes of the share over the walk (L16). Twelve rows for the step test: runs of one kind fill them.
- A band of three standard errors of the difference of two means: two scattering heat-led homes come back later (+0.02).
- Pricing the external-heat limit at the tank's reading after the rise (0.887 of the threshold by the pump alone, 0.628 at the water the rise began from).
- Refusing a map with a bump in one column: measured maps have them.

Open runs: none that another seat needs.
