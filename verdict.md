Fix review: merge f344041697405d7e408a5879cd6386f3415d3fa5

bus-nonce: 447c73b758f0bd3e51d74e2a0d22d988
pending-ci: gate

## Scope

Round 6 on #3907. The five earlier rounds were all `blocked`: 46cdd1f919, 6ade1643e2, 8c3f64114f, 4eb26dc4af and 8cd47bdde5. `review_carry.py 8cd47bdde5 f344041697` prints `FRESH-REVIEW`, because `b34c2f3249` is a hand merge (`ev/review_carry.txt`). So this round reviews the delta since 8cd47bdde5 under fix-review.md step 12: the prior finding, the live required checks, and re-driven mutants on the moved span. The PR's own production diff (merge base to head) is unchanged from 8cd47bdde5 line for line: 0 differing `+`/`-` lines under `custom_components/` (`ev/delta_since_8cd47bdde5.txt`). So nothing widens the review.

## Findings

- Surviving hand mutant, re-driven at this head: in `coordinator.py` `_record_accuracy`, I forced the `draw_range.Span` third field `heat_energy.ran_hot_water(heat_energy.meter_of(self).attribution(pending["split"]))` to `False`. Under it `tests/features_plan.py` exits rc 0 with every check passing (`ev/mutants_features_plan.txt`, `MUTANT hot-water-dwell-clock rc=0 SURVIVED`). The body's `## Unpinned sites` discloses this survivor and routes it to a pending orchestrator ruling, one of the two own-group carries `fixer.md` allows. Carry: R11-OUTSIDE-START-APPROACH | pending orchestrator ruling: pin by a meter fixture driving ran_hot_water, or accept the unpinned field
- Note: figure: the body's axis road R3 (`git grep -n "plan_promise(\|power_schedule"`, "19 and 19") does not re-derive under my file set: 52 and 52 over the eight production files at 18849164a8 and d972dae309, 17 and 17 in `coordinator.py` alone. Either way the count is equal at both ends, which is the property the body claims. R1 (25/25), R2 (14 -> 13) and R4 (10/10 over the eight files) re-derive. Carry: dismissed: paperwork; the both-ends equality holds under every file set I tried

## Evidence

- Prior block (8cd47bdde5: `tests/entities.py`'s freeze laundering null control red because `tests/features.py` sat under its frozen `lines` cap): resolved. The PR now records `lines` down, 105813 -> 105803, which the null control treats as routine. At the head `wc -l tests/features.py` gives 105803, and `features_freeze.py --check` gives `FEATURES FREEZE: HOLDS (0 refusal(s))` (`ev/cheap_checks.txt`). CI's `tests / fast (3.14)` re-runs `tests/entities.py` at this head.
- What else changed since 8cd47bdde5: `tests/structure_budgets.json` makes the same four moves rebased onto the new main. `class_excess_loc` and `in_function_copies` go down by 5 and 1, `methods_over_200` 7 -> 6, and `module_excess_loc` is +49 (21419 -> 21468, was 21598 -> 21647). `tests/closures.json` and `tests/case_closures.json` are re-recorded. `tests/features_plan.py` gains one blank line from the union merge. The diff is in `ev/delta_since_8cd47bdde5.txt`.
- Budget raise: `budget_raise_gate.py --base origin/main --head f344041697 --pr 3907` prints `RAISE tests/structure_budgets.json: module_excess_loc: 21419 -> 21468` and then `PASS: an agent approved this head f34404169740 ... under mandate 6893738184 (scope all ...)`. Per module (end line minus 2000, at fd489d1698 and at the head): `optimizer.py` 6757 -> 6797 (+40) and `dhw_planner.py` 2192 -> 2201 (+9), +49 in all. That matches the body, and the raise is predecessor #3805's (still open, head b1e9a7bffb). The payments tried and refused are unchanged from the rounds that judged them, and this delta moves no production line.
- RESULT mutants=8 killed=7 survived=1. Driver `ev/mutant_driver.py`: a `git archive` copy of the head per mutant, exact-match replacement, then the whole `tests/features_plan.py`. Null control: the unmutated run is `ALL 97 FEATURE CHECKS (PLAN SEAM) PASSED`, rc 0 (`ev/features_plan_null.txt`). Killed:
  - `case8a-solve-record`, the prior round's mutation-vacuous block, now killed by the solve-record check
  - `case8b-whatif-solve`
  - `floor-ask-gate` in `approach.py`
  - `mean-excess-max` in `runs.py`
  - `judge-approach-arm` in `accuracy.py`
  - `promise-received` in `coordinator.py`
  - `objective-guard` in `optimizer.py`

  The survivor is under Findings.
- Claims: `env_drift.py --all fd489d1698` prints `NO UNCLAIMED DRIFT: 56 scenario(s)` and `NO STALE FIXTURE: 56`. The two claimed fixtures move as `CLAIMED cycling_cost: 639 leaves moved` and `CLAIMED everything_on: 842 leaves moved` (`ev/env_drift_all.txt`). Both claims are #3805's, inherited by the stack. Their may-drift lines are suspended, not kept, so no fixture is both claimed and may-drift. `claims-for: 10.1.10` equals `VERSION`, and `--claims-only` gives `claims hygiene: ... ok`. The body's "byte-identical" statement is relative to d972dae309, the predecessor merge, and holds there. Against origin/main the claim file carries #3805's two lines.
- `VERSION`, the manifest and `RELEASE_NOTES.md`: no diff, merge base...head.
- Merge with main: `git merge-tree --write-tree origin/main f344041697` exits 0. Its stderr is `MERGE-CLAIM: resolved tests/golden/claimed_drift.txt` (`ev/merge_tree.txt`).
- `tests/structure.py` at the head: `STRUCTURE RATCHET PASSED`.
- The review packet's carry_audit at the head reads `CARRY-AUDIT: 0 finding item(s)`, figure_lint reads `FIGURES: 17 resolved, 7 not verified, 0 refused`, and there are no refusals (`ev/review-packet.md`).
- Live required checks: see `## CI`.

## CI

- `merge_train.py classify f344041697405d7e408a5879cd6386f3415d3fa5 --pr 3907` polled from 08:16 to 08:46 UTC, every run exit 3: `WAIT f344041697405d7e408a5879cd6386f3415d3fa5 pending: gate red: none` (`ev/classify_poll.txt`). No required red at this head while polled, so no `## Red checks` answer is owed by this verdict; the relay posts once CI is green at this head.
- The body's `## Red checks` names the 8cd47bdde5 `tests / fast (3.14)` laundering red with its cheaper detector (`features_freeze.py --check`), answering the prior round's root-cause-detectable note.
