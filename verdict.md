Fix review: merge 1ef62960777c0f0c0cce6fa9695e9cd6eab123a7
pending-ci: gate
unsigned: no pull request and no bus nonce yet

This head is bc3b69f9c3e5 (merge: `probe/pre-batch-outside-F-bc3b69f9-local`, whose text follows) merged with batch F's repair abdbc16458d5 (merge: `probe/pre-4935-abdbc164-local`). It differs from bc3b69f9c3e5 in that repair's two lines and nothing else: an owner for `tests/solve_state.py` in `.github/CODEOWNERS`, and an escape in `tests/card.mjs` that gives the same pattern for every name the test can collect. The box ordered for the earlier heads counts here.

Delta review of one merge commit: 5fb7274c0567 (merge: `probe/pre-batch-outside-E-5fb7274c-local`) with batch F fdd988437eeb (merge: `probe/pre-batch-f-fdd98843-local`). Only the join is judged here.

bc3b69f9c3e5 is that merge, 8b9e5b884929 (merge: `probe/pre-batch-outside-F-8b9e5b88-local`), plus one commit of one line, read in full: `seam_cut_total` in `tests/structure_budgets.json` goes from 401 to 400. Both parents hold 401, so it tightens the budget and needs no raise. The batch's owner reports 400 from `tests/structure.py`; this review did not measure it, and item 1 covers it.

Before the merge:

1. `tests/structure.py`, `tests/run.sh` and `tests/closure.py check` rc 0 at this head. The box ordered at 8b9e5b88 counts for the last two, since only a budget figure differs; `structure.py` must pass with the new figure.
2. Answered: the stress pair at 5fb7274c (`ciproxy/job-stress-pair-outside-5fb7274c`) shows solve times within 0.6 % and equal evaluations on both sides, so its red is the machine. It holds here: this merge changes one comment line in `optimizer.py` and nothing else of the solver.

## What was read

- Every hunk where the result differs from both parents (`git show --cc`), in the eleven files that have one.
- For each file, that the first parent receives what batch F changed and the second what the outside batch changed, line by line, counted from both merge bases (9cd84063 and fa4cebec). What is left over: the one card line below, the three budgets and the line count below, two blank lines in each of two test files, and lines both parents already carried.
- Every name used in `custom_components` in the result exists in a parent, and no name that one side removed is still used by the other.

## The resolutions

- `supply_hold.py` `cycle_pass`: batch F's entry type and the outside batch's description. Right.
- `pump_arbiter.py` `_supply_restored`: batch F's type and `switch=True`, the outside batch's `end_hold()`, which also keeps when the hold ended. Right: the stop and unload path of the power switch now records the end of the hold as every other path does.
- `coordinator.py` `_dhw_probe_temperature`: batch F's shorter text over the outside batch's condition. The condition is the same as before.
- The card's expiry text: batch F's `sameDay()` helper with the outside batch's `todayKey`. One line joins both; it does what both meant, and the card parses.
- `card_claimed_drift.txt`: the claims of both sides stand, none twice.
- `structure_budgets.json`: no row is above the lower of the two parents; four fall below both (`seam_cut_total` 400, `class_excess_loc` 15414, `max_class_loc` 6630, `module_excess_loc` 19764).
- `features_frozen_budgets.json`: 105525 lines is main's figure with both sides' reductions taken off. The measurement is in the gate.
- `tools/audit/check_scopes.py --ref` at 8b9e5b88: every dimension passes.

## Findings

None.

## Not run

Nothing but the scope check, the card's parse and the comparisons above. The scripts are the gate's.
