Fix review: merge e1c44daaab8359cb07bae88178453401a8c0e618

First verdict of this reviewer on this work, base e6494df9f1. Most runs were made at 9e0e1697e4. Two commits came on top during the review and both were read:
- b16da3926b: one type annotation in coordinator.py. With annotations dropped, the two syntax trees are equal: no value changes.
- e1c44daaab: expected counts in two harness headers, no code. Both harnesses, run at this head, print the new numbers (12 and 55).

**In short.** The product line that changes a house's behaviour is right, and its pins fail without it. No block. This agrees with the earlier review (bc107c9121).

## Blocks

None.

## The product line

`_buffer_load_key` in thermal_learning.py: a store with no recorded tank volume now counts as unchanged. Harness `buffer_rate.py`, store written by v11.3.5, 500 L tank, owner's rate 0.42 with no learned samples:

| tree | rate after loading, tank still 500 L | tank now 1000 L |
|---|---|---|
| v11.3.5 | 0.42 | 0.42 |
| 3321d46ddb, before the repair | 0.163 | 0.129 |
| 9e0e1697e4 | **0.42** | 0.42 |
| 9e0e1697e4, repair taken out | 0.163 | 0.129 |

A store saved by the new version keeps 0.42 on a restart and takes the new tank's own 0.129 after a real change to 1000 L. A volume changed in the same step as the upgrade cannot be seen; the old rate stays, as in v11.3.5.

## Harnesses and suites

- guard_pins.py: all 1092 pass at 9e0e1697e4 and again at b16da3926b. With the repair taken out exactly three fail: buffer cases 1, 2 and 3.
- `pinmut.py` at 9e0e1697e4: of 17 mutants, 14 are caught; the other three are the ones the ledger marks equivalent. The null row's `_sidM_night_hold_tie FALSE: np.True_` is the harness's printout of a true value.
- features_actuation.py 739, features_surface.py 1460, open_meteo.py, closeout self-test 77, structure.py, class_ratchet.py: all pass at 9e0e1697e4.
- features.py: all 6442 pass at 9e0e1697e4.
- `git merge-tree` against main: clean. VERSION, manifest version and release notes untouched.

## Read

The product code (all Python) from e6494df9f1 to the head, and from 3321d46ddb on also the main test files, workflow, tools, claims, blueprints and three docs pages. Translated option texts and the remaining docs were not re-read here. No wrong behaviour or wrong test found.

## Checks on GitHub

Reds at 9e0e1697e4, read from their logs. No check had started at the new head when this was written, so none of the repairs is confirmed there yet.
- typing: two arg-type errors in coordinator.py. b16da3926b is the repair; the type checker was not run here.
- fast 4/4: five header counts in harness_headers.py, all restated by e1c44daaab and matching the harness output here.
- arch-score: note 1.
- nightly-status: main's nightly run, not this work, and not a required check.
- gate: red; its log was not read here.
- Red history of the range: not read.

## Notes

1. arch-score is red: `coord_footprint` 2058 to 2071 (dS +0.0206) needs a `## Architecture score` section in the pull request's body naming the metric and why it rises. Text only, but the check stays red without it.
   - Carry: dismissed: body text, owed before the merge
2. The meter test on the emitter store (`_load_folds`, "power meter or heat meter") is not pinned: with "or" turned into "and", guard_pins.py stays at 1092 passed. The line itself is right.
   - Carry: #5016

The earlier review's other notes, repeated for their destinations and not measured again here:

3. The quick-setup text and the setup page disagree on which wood-tank probe the two-tank model needs.
   - Carry: #4965
4. Danish `space_setpoint_low_limit_entity` still says the controller rejects a write.
   - Carry: #4965
5. notifications.yaml: "inputs that report only on change are exempt" says too much.
   - Carry: #4965
6. configuration.md omits two small details (shortest hot-water leg, Modbus prefix page).
   - Carry: dismissed: small omissions, nothing a user would do wrongly
7. closeout.py: the upper end of "rounds 1..n" is not pinned.
   - Carry: R12-CLOSEOUT-CLEANUP
8. "still_fans nzone guard" holds with its guard removed.
   - Carry: dismissed: equivalent by the ledger
9. Stress scenario winter/1z/space/valve-hybrid has no partner on main yet.
   - Carry: #4967
