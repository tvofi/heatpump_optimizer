Fix review: merge cfd6c77fc547bbcf96dfb4e1c96b83611880307f

bus-nonce: 30c72ef9545ee9da39d27efd0f4d9798
Scope: delta. What the conflict resolution changed against the patch reviewed at `9e37c828db7d75b082ff2140466485b48b840c1c` (verdict: merge), and nothing else. Base: `1cae42546b`, whose tree is identical to main `6502411cdb`.

## The resolution

- The pull request's own patch is unchanged. Of 203 files, 202 carry the same added and removed lines as the reviewed patch, no file was added or dropped, and 199 also match in three lines of surrounding context (`ev/patch_compare.txt`, `ev/context_compare.txt`). So nothing of main is undone and nothing rides along.
- The one file whose lines differ is `tests/structure_budgets.json`: three recorded numbers and `recorded_at`.
- `debugger.py`: the import from `.drift` carries this pull request's five names, and main's `TYPE_CHECKING` block from #4860 stands beside it. All four annotations that use the block's name are there.
- `notifier.py`: main's `TYPE_CHECKING` import is kept, and `timedelta` is dropped. The merged file does not use `timedelta`.
- `tests/manual_plan.py`, merged by git: both sides' new tests are present and both are called from `main()`.
- The commits main gained between the two bases add no local-clock subtraction or comparison in `custom_components/`, so this pull request's class is not reopened.

## Measured at this head

- `tests/structure.py`: rc 0, and every re-recorded budget equals its measurement: class_excess_loc 16362, max_class_loc 7422, module_excess_loc 21504, seam_cut_total 412 (`ev/structure.txt`).
- The P1 enumerator reads seams_flagged=39, the count the pull request records. This was re-run because #4860 edits `debugger.py` too.
- `features_freeze.py --check` holds, `env_drift.py --claims-only` is ok. VERSION, manifest and notes are untouched.
- `git merge-tree` with main `6502411cdb` exits 0.

## Focused test of the two resolved modules (`ev/probe.txt`)

The reviewer's probe drives `floor_return_silence`, `trace_add` and `replay_window` across Stockholm's two clock changes.

- Main: 3 of 4 checks fail. This head: 4 of 4 pass.
- Mutant, `floor_return_silence` back to local-clock subtraction: killed.
- Mutant, `trace_add` back to a local-clock comparison: killed.
- Mutant, the `.drift` import resolved to main's side: killed, with a NameError.
- Null control, a comment: 4 of 4 pass.

## Findings

- None from the resolution. Carry: dismissed: no finding to route. The two residuals of the reviewed verdict were dismissed there, and the resolution does not touch them.

## Not run here

`tests/dst_checks.py` was stopped unfinished on a loaded machine, and the full `tests/class_ratchet.py` was replaced by its P1 enumerator. Both belong to the full test of the batch tree, which this verdict does not repeat or vouch for.
