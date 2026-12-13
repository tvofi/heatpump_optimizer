Design review: approve 1c412a80cda9fcb9c40b640f0364766f6e7b8041

Round 2, delta review (`git diff 1f76cda741 1c412a80 -- design.md`) from a detached worktree at 1c412a80; code read at base 448d4ad113. No full re-review: no named reason.

## Prior revise point

1. product-tradeoff-regression: resolved by the verdict's first fix. At the base `_published_walk` (optimizer.py:2210) routes `arm == _OFF and wood is not None` to the loop at :2212-2221 (`space_demand=space`, `space_of(..., None)`, None when unconverged) and calls `_avoid_priced_switches` only on the other branch (:2211). The note leaves `_co_optimize` (:4276-4318) and `arm_through` (:6025-6031) unedited, so the off arm's seed is unchanged (1a). It confines the `pinned` mask and the new loops to `_BOTH`/`_OPERAND`/`_UNPRICED` with a coil, so the off arm's build is unchanged (1b). The new off-arm byte-identity row (D12 matrix, "coil, off arm"), under both NPY settings, and the `pinned`-on-`_OFF` mutant pin it. The claim plan limits moved goldens to descended coil arms and treats an off-arm move as a defect.

## Prior fixer notes

- switch-comparator: addressed in the shape. Loop A runs first and sets `opt._dhw_requirement`, which `_avoid_priced_switches` reads as `kept_requirement` (:481). The candidate is built at `forecast(W_A)`. It has its own row and mutant.
- combi-row-unreachable: addressed. The row is now combi byte-identity only, with thermal_model.py:320-325 cited.
- spike-shape-remeasure: carried by the note to the fixer (Evidence, second bullet). The spike figures are labelled as reachability evidence only.

## Decision routed in round 1, now ruled

- Serial order: stated in the note's "Hot files, serial position, carries" ("orchestrator ruling 2026-12-13": R11-ZERO-POWER-BUILDS-T3 first, R11-COLD-RANK-BOUND-REMEASURE takes `after:` and re-measures at its merge-base). No `design/r11-cold-rank-bound-remeasure` ref exists on origin, so no design in flight claims the seam.

## Owner constraints, checked in the note

T3 and the features_model.py P1 checks are not weakened, and they are the failing tests. NPY dispatch pinning in CI is refused (Alternatives). Every evidence row runs under both NPY settings. Goldens are claimed in tests/golden/claimed_drift.txt and never re-recorded.

## Notes for the fixer (carried, not revise points)

- The note says `_avoid_priced_switches` gains a `wood_temps` keyword and a fourth return slot, and that "both of its call sites are inside `_published_walk`". Those are the production call sites. Tests also call it directly and unpack or compare its return: tests/features.py:98794 and :99266, and tests/features_plan.py:6528. Two spies forward positional arguments only and would raise on a keyword: tests/features_plan.py:6502 (`lambda *a: ... real(*a)`) and `_cr_avoid_spy` (features_plan.py:6666). tests/features.py is not in the note's hot-file list. Either keep the existing 3-tuple and positional signature, for example with an inner function that returns the ban which the existing name wraps, or add tests/features.py to the hot files and update those rows without changing what they assert. Carry: R11-ZERO-POWER-BUILDS-T3 (item avoid-signature-test-sites)
- In loop B, the candidate was adopted by `_hot_water_better` against loop A, but loop B's last round ships without being compared against loop A again. Either state why loop B, with the ban held, cannot rank worse than loop A's last round, or keep loop A's result when loop B's last round ranks worse (`_hot_water_better`, the same comparator). Add a row either way. Carry: R11-ZERO-POWER-BUILDS-T3 (item loopB-no-recompare)
- tests/features_model.py:2149 records `_avoid_priced_switches` as a P1 producer (`_wf_rec(..., "_avoid_priced_switches")`). When the candidate is adopted, the shipped build becomes loop B's last round, so the P1 pairing (`_wf_pair`) has to name that build and not the candidate. Confirm that the P1 checks pair the shipped build on the priced-stops coil row. Carry: R11-ZERO-POWER-BUILDS-T3 (item p1-pair-loopB)

## Checked without a point

- The owning seam is unchanged and narrower. The only production edits are `_published_walk` and `_avoid_priced_switches` in optimizer.py.
- Cost: the same six hot files, plus the carried tests/features.py question. Each descended coil arm now costs up to 2 x `_SELF_PRICED_ROUNDS` rounds, gated by the D9 medians, with a stop and no raise. This fits size L.
- vacuous_probe.py was not run: there is no code (design-review.md).
