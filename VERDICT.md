Fix review: blocked 6d93d2af7989a9ae911011d0378ab58e7eca9c68 class-open: axis d12 unenumerated (e.g. no mode select x own charge)

bus-nonce: ec7e80e809d1933047ab05d12610b2a6

Round: first review of #4281 (no `--reviewed-head`), at head 6d93d2af7989a9ae911011d0378ab58e7eca9c68.

## Block

The owner order in ROUND-NOTES (D12 combination matrix, every reachable row tested) and fix-review.md step 6: fdea0996 changes an actuator write, so it reaches the D12 control-surface and cooling axes. Three reachable rows are missing from the body's matrix or are untested in the tree:

- **No mode select (an install with only a hot-water set-point entity) x own charge.** This row is not in the matrix. Every `_ep_row` configures `heat_pump_mode_entity`. At the head the row writes `(None, 48.0, None)`, the same as a held disinfection, where the base writes the lowered gate `(None, 30.0, None)` (`ev/d12probe_head.txt`). The behaviour is right, but no check pins it.
- **A flow-unit space set-point (`space_setpoint_unit: flow`) x own charge.** This row is not in the matrix either. No `_ep_row` configures a space set-point entity. At the head it writes `('HEATDHW', 48.0, 55.0)`, as a held disinfection does; the base writes `('heat', 48.0, 55.0)`. Not pinned.
- **Cooling select x own charge.** The matrix marks this row "unchanged by construction", but no check drives it. At the head it writes `(None, None, None)`, the same as the base. Not pinned.
- **The switch-on lead write (`_lead_mode` -> `_mode_for`) x own charge.** The body says this path is covered "as well", but no check drives it. My mutant removing `_disinfecting` from `_mode_for` (`pump_arbiter.py:1351`) leaves `tests/features_inputs.py` at `ALL 102 FEATURE CHECKS (inputs) PASSED` (`ev/mutant_M16_mode_for_no_disinfecting.txt`), because `desired` applies `_disinfecting` before it calls `_mode_for`.

To clear: add these rows to the fdea0996 check (or its own check) with their null rows, and list them in the body's D12 table. My probe, `ev/reviewer_d12probe.py`, built by the reviewer and not the finder's harness, already shows the head's behaviour is correct on each row. So the fix is tests only, with no production change expected.

## Evidence

- RESULT head: the worktree measured was at 6d93d2af7989a9ae911011d0378ab58e7eca9c68, the PR's live head per the REST pulls API (`ev/HEAD.txt`).
- RESULT roles-current: `git diff $(merge-base)...origin/main -- dev/governance/roles/` printed nothing.
- RESULT merge: `git merge-tree --write-tree origin/main <head>` rc=0, no conflict (`ev/merge_tree.txt`).
- RESULT mutation proof: all 15 targeted mutants on the changed production lines are killed by `tests/features_inputs.py`, each failing the check that names its reason (`ev/mutants_features_inputs.txt`, driver `ev/reviewer_mutants.py`). That covers metered_run reverted, observe_water dropping the role, shares else/no-None/>=0, observed_duty ignoring the role or mapping NO_HEAT to None, observe_mode ignoring served_since, observe_cycle dropping the role, `_disinfecting` reverted to the base, the dhw_enabled default flipped, own_charge ignoring dhw_enabled / always False / any non-space, and `_floor_on_c` always returning the hold.
- RESULT vacuous-probe: `VACUOUS-PROBE: PASS -- 4 changed production file(s); rule A 0, B 0, C 0 (5 line revert(s), 0 hand-owed)` (`ev/vacuous_probe.txt`).
- RESULT tests at head: `ALL 102 FEATURE CHECKS (inputs) PASSED`; `ALL 205 FEATURE CHECKS (ACTUATION SEAM) PASSED`, including the f25536b5 check.
- RESULT structure: head `module_excess_loc 21593 <= 21593`, `functions_cc_over_15 25 <= 25`; the merge base 2757ee47d5 reads 21597. The -4 comes from inlining the single-caller `_or_hold` and matches the 21597 -> 21593 budget move, so it is earned. No raise.
- RESULT version: VERSION, the manifest, RELEASE_NOTES.md, tests/golden/ and both claim files are untouched in the three-dot diff.
- RESULT finder's harness: the packet names none. The checks the PR adds and my D12 probe are the fixer's and the reviewer's instruments respectively.
- RESULT CI: `merge_train.py classify ... --pr 4281` read `WAIT ... pending: gate red: none` at every poll from 18:18 to 18:27 UTC (`ev/classify.log`). The `gate` failure at 18:14 reads `FAIL run(s) [49144973095] at this head are still being judged; their gate decides`: a premature gate pass, not a code red. `tests / mutation` is red, and the body's `## Red checks` names it as the hand-deleted stale pins that mutation-autofix re-pins (ci-autofix.md).
- RESULT figures that do not match this head: the Null control section quotes `ALL 101 FEATURE CHECKS (inputs) PASSED`, but the head prints 102 (the Figures section has 102). Figures quotes `module_excess_loc` 21577 against 21581, but the head after the main merge reads 21593 against 21593. The delta of -4 still holds.
