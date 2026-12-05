Fix review: blocked 9f9a499011ba879b5abc998e2e02d6e8d3f0a870 class-open: axis d12 unenumerated (e.g. combi hot-water store under a learned approach)

bus-nonce: 58cc66d6a6c5750db1939b017f9c19c4

## Scope

This is round 10 on #3907, a delta review under fix-review.md step 12. The reviewed head is ed81004e79 and this head is 9f9a499011. `review_carry.py` prints `FRESH-REVIEW` because `27873884c7` is not the automatic merge of its parents. The PR's own `custom_components/` diff at the two heads differs only where main merges were resolved by hand. Two such resolutions touch production code:
- `27873884c7`, `optimizer.py`. Main's descent arms (`arm_through`, `_first_solve_branches`) are unioned with the PR's `_shipped_and_received` received draw. `self._approach` is set before `_solve`.
- `faa2eff813`, `coordinator.py`. `compressor_running=` is dropped in favour of main's `duty_switch.solve_fields` / `solved_fields`, which supply it. The PR's `approach=` is kept.

The review is widened to exactly `optimizer.py` `arm_through`. The risk is that the received draw is lost on the descent-arm path, which is non-obvious, but CI does detect it (see Evidence).

## Block

- The owner order (tvofi 2026-12-04/05), round notes, and fix-review.md step 6 at main (`2823e7b802`) apply to this PR because the diff touches `custom_components/` (8 files). Under them the PR must carry `D12.md`'s combination matrix over the axes it reaches, with each row tested, plus the null control. Neither the PR body nor the approved design note (`design/R11-OUTSIDE-START-APPROACH` at 869c3441a3) contains a D12 matrix. `grep -i 'd12\|matrix'` finds no matrix in either.
- The change reaches these axes: DHW present/absent, combi store, buffer tank, priced stop (control surface / duty floor), power meter mapped/omitted, and modulating vs on/off (min == max) pump. The axes are reached through `runs.received` → `_shipped_and_received` → `arm_through`'s objective (combi via `combi_dhw_net_series`) and through `draw_range.solve_approach` (the configured range).
- The approach section of `tests/features_plan.py` (lines 2393–2985) covers only some of these rows:
  - tested: DHW on/off, a priced stop, another configured range, no evidence.
  - untested: a combi store, a buffer tank, two zones / mixing valve, an on/off pump (`min_electrical_power == max_electrical_power`), and the descent-arm (`branch_descents=True`) solve under an approach.
- The fixer owes the matrix and a test for each reachable row.
- Round-note probe (R11-RCA-MUTATION-VACUOUS), at this head against base 004f30d3f5: `VACUOUS-PROBE: FAIL -- 8 changed production file(s); rule A 0, B 0, C 19`. The round note makes each unanswered line a reviewer block. These 19 line-reverts have no killed-by result or disposition in the body:
  - `accuracy.py`: 1285, 1305
  - `coordinator.py`: 4999, 5275, 9759, 9762, 9971
  - `draw_range.py`: 725, 1108, 1110
  - `optimizer.py`: 570, 5529, 5595, 5735
  - `runs.py`: 201, 250, 264, 279
  - `sensor.py`: 2133

  These are unmeasured, not survivors I drove. The fixer owes a run of each (`--spec-out`), recording killed-by or a disposition (`ev/vacuous_probe.txt`).

## Notes

- Note: round: round 10 on #3907. fix-review.md owes a re-cut from the fourth round. Carry: R11-OUTSIDE-START-APPROACH
- Note: ci-pending: `gate` is red only because it waits on `tests / mutation` (run 47556855491, in progress): "FAIL run(s) [47556855491] at this head are still being judged; their gate decides". classify reads `WAIT ... pending: gate red: none` (rc 3). This is not a defect. Carry: dismissed: CI still running at verdict time, not a finding

## Evidence

- RESULT head=9f9a499011ba879b5abc998e2e02d6e8d3f0a870, the live PR head per `gh api pulls/3907` (`ev/HEAD.txt`).
- RESULT previous block resolved. `tests/features_frozen_budgets.json` `lines` is 106383, and `tests/features.py` at the head is 106383 lines (re-recorded in `20f00216ac`, then kept through main's merges).
- RESULT merge-tree origin/main(004f30d3f5) head: rc 0, no conflict (`ev/merge_tree.txt`). The head contains main's tip.
- RESULT `VERSION`, manifest and `RELEASE_NOTES.md` are untouched in the three-dot diff.
- RESULT hand-resolution mutant: `optimizer.py:5965` (`arm_through`'s `heat = _shipped_and_received(...)[2]`) reverted to main's `space if avail is None else duty_legs.delivered_space(space, ...)`. `PYTHONPATH=tests/hastub python3 tests/features_plan.py` gives `FAIL the published trajectory simulates runs.received of the shipped plan; with no approach, the shipped plan (hot-water solve)` and `1 of 142 FEATURE CHECKS (PLAN SEAM) FAILED`, rc 1 (`ev/mutant_arm_received.txt`). Tree restored afterwards.
- RESULT `coordinator.py` resolution: `duty_switch.solve_fields` / `solved_fields` return `compressor_running` (duty_switch.py:657/677), so dropping the explicit keyword loses nothing.
- RESULT classify: `WAIT 9f9a499011ba879b5abc998e2e02d6e8d3f0a870 pending: gate red: none` rc 3 (`ev/classify.txt`). Every check but `gate` (waiting) and `tests / mutation` (in_progress) is success or skipped (`ev/check_runs.txt`). I did not wait further: the block is on missing tests and does not depend on CI.
- RESULT review packet: `required-red` on `gate` and `head-ready` unreadable (GraphQL 403 in this session). Both were read through the REST check-runs API instead.
