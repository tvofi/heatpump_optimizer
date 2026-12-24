Fix review: blocked 99608e5265daada0d3bc259d998cc4e961e2acd1 merge-conflict: tests/features_actuation.py conflicts with origin/main f9d635d981b8afb2b3c771f0dd48fb6ca77b8244
pending-ci: gate

Round 2, delta from the merge verdict at `27a0780521b69252894898ab5947a920cd4231b9`: the two main merges `722c2052bedc97ebde6c001a329f87ef1b0fd74e` and `99608e5265daada0d3bc259d998cc4e961e2acd1`. No other commit lies between. The conflict is the only blocker; the delta itself has no defect that blocks.

## The block

- `git merge-tree --write-tree origin/main 99608e52` exits 1 and names one path, `tests/features_actuation.py`. It is not a claim file, so step 13 makes it a block. Control: the same command against the head's own base `957fc661c1dac3969162e424fc1157738c600bd5` exits 0.
- Main gained the "#4481: a boost or block a clock ahead stamped" section (commit `55d7ddd066`, merged by #4897 after this head was built) at the place where this branch adds "The climate entity shows the running state". Both sides only add.
- Repair: merge main again and keep both sections. The reviewer tried that on `f9d635d9`: `tests/features_actuation.py` passes 221 of 221 and `tests/structure.py` passes, with `module_excess_loc` 21458 against main's 21469. `tests/entities.py` and `tests/doc_claims.py` were not run on that trial tree.
  Carry: dismissed: resolved by the re-merge this block asks for

## The delta

1. `722c2052`: no hand resolution. The branch's own patch is line for line the one reviewed at `27a07805`, except the recorded `module_excess_loc`, which falls 11 on both bases.
2. `99608e52`: every hand resolution was read with `git show --remerge-diff`, and the branch's diff against its base was searched for lines of main that it drops. None is lost without a replacement.
   - Device name (`coordinator.py`, new `entity.device_naming`): main's rule (#4365, the entry title names the device) and this branch's (the name follows the language) both hold. A chosen title carries no translation key; an empty or default title does.
   - `sensor.py: HeatPumpActionSensor.native_value`: this branch's `action_mode`, with main's empty state when no mode is known.
   - Five catalogues: main's sentence, with the name that language shows added. `tests/doc_claims.py` carry 8 keeps main's checks on the title and `_2`, and this branch's check per language. Main's source pattern is replaced by calls to the function.
   - The deleted ledger pin names a line that no longer exists. Main has no pin for the line that replaced it either.
3. Budgets: `tests/structure_budgets.json` moves one value, `module_excess_loc`, 21469 to 21458. No value is above either parent.
4. `VERSION`, the manifest, `RELEASE_NOTES.md` and the golden and claim files are untouched.

## Measured at 99608e52

- Device name on Home Assistant 2026.12.3, real device registry and the shipped catalogues, six languages: a default, empty or missing title shows that language's name, "North House" shows as typed, and an existing device registered as "Heat Pump Optimizer" takes the language's name. The reviewer's own harness, not in the tree; it calls `device_naming` taken from the source, not the whole coordinator.
- Mutants, five by hand, all killed: the `or` for `and`, the guard off, and the dropped translation key in `device_naming` by `tests/doc_claims.py`; `native_value` reading the raw mode, and `native_value` answering "unknown", by `tests/features_actuation.py`.
- `tests/features_actuation.py`, `tests/plan_view.py` and `tests/structure.py` pass; `tests/doc_claims.py` 485 of 485; `env_drift.py --all`: 57 scenarios, no unclaimed drift, no stale fixture. Architecture score dS +0.0000.
- `tests/entities.py`: 3295 of 3295, run at this head in the reviewer's container.
- No CI run exists at this head.

## Carries

The body's forward-carry and friction sections both say none, so there is no destination to open. Both residuals of the previous verdict were dismissed there with a reason, and the delta changes neither.

## Residuals

- Note: root-cause-unanswered: the body's "Red checks" says none, but `gate` is red at the live head `722c2052`. The last of its three runs logs "FAIL tests: no run at this head judged base 'main'", and the test jobs at that head were cancelled.
  Carry: dismissed: cancelled test jobs, not a defect of the change
