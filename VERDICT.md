Fix review: merge fc4d57c55aaeeb63e5baf052224b1cf41d55b783

bus-nonce: 36bec51cea7bb1657064fdfc794c7f67

## Scope

This is round 5 of the review. It is a delta round over the reviewed head 6909d2f1e6 (fix-review.md step 12). `review_carry.py 6909d2f1e6 fc4d57c55a` prints FRESH-REVIEW (`ev/review_carry.txt`). `git diff $(merge-base)...origin/main -- dev/governance/roles/` is empty (`ev/roles-drift.txt`).

To isolate the PR's own delta, I merged the reviewed head onto the current base: `git merge-tree --write-tree 36e00b6655 6909d2f1e6`, giving tree 3c5a0a51d1. I then diffed that tree against the head (`ev/own-delta.txt`). The delta is:
- `custom_components/heatpump_optimizer/arbiter_record.py` and `pump_arbiter.py`: the resolution of main's #3845 `save_held` routing. `persist_record(held, store, owner)` now saves through `store.save_held` and holds a failure on the config entry. `night_before` stays in the payload. The unused module logger is dropped.
- `tests/features_surface.py`: the D1-s3-05 census file set names `arbiter_record.py` instead of `pump_arbiter.py`.
- `tests/structure_budgets.json`: `module_excess_loc` 21444, re-recorded.
- `tests/case_closures.json`: reorder and re-record only.

Widened, as the production delta requires, to exactly one path and one risk: `custom_components/heatpump_optimizer/arbiter_record.py:persist_record`. The risk is the latch owner. `log_latch._HELD_CONDITIONS` is a `WeakKeyDictionary`, so an owner that cannot take a weak reference would raise inside `save_held`'s except arm, on the failure path only, which CI does not drive. The config entry is already the `log_held` owner at `coordinator.py:5947`, `coordinator.py:11138` and `heat_curve.py:366-401`. So the owner is the production precedent, not a new kind. The payload is byte-for-byte the reviewed one.

## Evidence

- RESULT mutation M1 (`persist_record`'s `save_held` replaced by a swallowing `try/except Exception: pass`): KILLED. The D1-s3-05 census fails, 1 of 50 (`ev/features_surface-M1-swallow.txt`, `ev/mutants.md`).
- RESULT mutation M2 (`_persist` owner `coord.entry` -> `None`): SURVIVED, 50 of 50 pass (`ev/features_surface-M2-owner-none.txt`). This is under Findings.
- Baseline at the head: `ALL 50 FEATURE CHECKS (surface) PASSED` (`ev/features_surface-head.txt`).
- The body's figures, re-derived:
  - The census null at 1ea7c29634: the census FAILS, and its dump lists 19 held sites and swallowed `[]` (`ev/features_surface-1ea7c29634.txt`). At the head, 50 of 50 pass.
  - The ledger driver's 21442: the synthetic merge above printed `module_excess_loc: 21468 + both deltas = 21442`.
  - The body's dS claims:
    - At the head, `score.py --diff 36e00b6655` reads `dS +0.0006 IMPROVES`, with `coord_footprint 2482 -> 2481` (`ev/archscore-head.txt`).
    - Control for the body's "handing it the coordinator ... read dS +0.0000 NULL": with the owner changed to `coord`, the same command reads `dS +0.0000 NULL` (`ev/archscore-owner-coord.txt`). So the owner choice earns its dS (step 14).
- Structure: `tests/structure.py` prints `STRUCTURE RATCHET PASSED`, and measures `module_excess_loc=21444`, equal to the recorded figure (`ev/structure-head.txt`).
- Budgets, three-dot against merge base 36e00b6655 (`ev/budgets-three-dot.txt`):
  - `class_excess_loc` 17087 -> 17101 (+14), `max_class_loc` 7650 -> 7663 (+13), and features `lines` 105871 -> 106894 (+1023). These are the same raises judged under mandate at 1d64b7fbfd and carried since. The delta adds no new raise.
  - `module_excess_loc` 21456 -> 21444 and `seam_cut_total` 413 -> 412 fall.
- Merge: `git merge-tree --write-tree origin/main fc4d57c55a` exits 0 with main at 39c91a61a1 (`ev/merge-tree.txt`).
- Untouched: VERSION, the manifest, RELEASE_NOTES.md and `tests/golden/` all have an empty three-dot stat (`ev/untouched.txt`).
- Body head: the first `## Head` entry names fc4d57c55aaeeb63e5baf052224b1cf41d55b783, which is the head measured here, and `gh api pulls/3897` reports the same head.
- CI: `merge_train.py classify fc4d57c55a --pr 3897` exited 4 (`ev/classify-1.txt`). Quoted: `APPROVAL-OWED fc4d57c55aaeeb63e5baf052224b1cf41d55b783 3 budget raise(s), first tests/features_frozen_budgets.json: lines: 105871 -> 106894 (a cap went up): a raise is the owner's (0013): tvofi's approval is on 6909d2f1e658, not this head fc4d57c55aae: an approval covers only the commit it was given on`. So I judge the head GREEN. Live check-runs are in `ev/check-runs.txt`.

## Red checks

- `budget-raise-gate / budget-raise-gate` and `gate` are red at this head only on the owner's approval, which an earlier head carried and the head move voided (`merge_train.approval_owed`, quoted above). This is not a defect, and no cheaper detector applies: the approval follows this verdict.
- `tests / nightly-status` is red, but it is not in the `merge_train.py owed-reds` set (`ev/owed-reds.txt`). It is owed nothing.

## Findings

- Residual: M2 survives. Changing `pump_arbiter._persist`'s `save_held` owner from `coord.entry` to `None` passes every check in `tests/features_surface.py`. The census reads only the call shape, and the latch is pinned only generically in `save_held`'s own checks. So a duty-record save failing on every pass would log at ERROR every time instead of latching. Control: the M2 mutant in `ev/mutants.md`. Carry: #3755
- Residual: M20 survives (from the previous verdict, untouched by the delta). It removes the cycle's `async with pump_arbiter.state_for(self).tail_lock:` around `_async_step_tail()` in `_actuate_plan`. Control: the M20 mutant of the 1d64b7fbfd verdict's `ev/mutants.py`. Carry: #3755
- Residual: M21 survives (from the previous verdict, untouched by the delta). It removes `not inp.entry_released and` from `_step_writes`' `run = ...`, and nobody has measured whether the mutant is equivalent. Control: the M21 mutant of that verdict. Carry: #3755
