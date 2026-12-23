Fix review: merge fa69ae2fb1992634530fb69c4fd98d22a882fb55

Scope: delta. What the conflict resolution changed against the patch reviewed at `dd42e81ccac9f774cf0dc654fcc17946874ed425` (blocked only on this conflict), plus that verdict's findings. Base: #4808's head `cfd6c77fc5`, which stands on a base whose tree is identical to main `6502411cdb`.

## The block, resolved

- `tests/features_frozen_budgets.json`: `lines` is 106190, exactly the line count of the merged `tests/features.py`. It is also the value the last verdict asked for. `features_freeze.py --check` holds at 106190 and refuses 106189 (`ev/freeze.txt`).
- `git merge-tree` with main `6502411cdb` exits 0.

## The resolution

- The pull request's own patch is unchanged. Of 22 files, 20 carry the same added and removed lines as the reviewed patch, and no file was added or dropped (`ev/patch_compare.txt`). So nothing of main is undone and nothing rides along.
- The two files that differ are `tests/features_frozen_budgets.json` (above) and `tests/structure_budgets.json` (recorded numbers only).
- The resolved hunk is one recorded number. It touches no production code, so there is no production mutant to run. The freeze check above is the control.
- `tests/golden/claimed_drift.txt` carries the same seven claims as the reviewed patch, under `claims-for: 11.0.5`, which equals VERSION.

## Measured at this head

- `tests/structure.py`: rc 0, and the re-recorded budgets equal their measurements: class_excess_loc 16361, module_excess_loc 21502, max_class_loc 7422, seam_cut_total 412 (`ev/structure.txt`).
- `env_drift.py --claims-only`: ok. VERSION, manifest and notes are untouched.

## Findings

- The reviewed verdict's five findings were all dismissed there, and the resolution does not touch the code they concern. Carry: dismissed: ruled on at the reviewed head, unchanged here
- That verdict read `tests / mutation` red on 23 unpinned sites, with the pinning job still running. This head carries no commit from that job. Carry: dismissed: a live check to read once the pull request is at this head, not a defect of the resolution

## Not run here

The behaviour tests and the golden drift run of the merged tree belong to the full test of the batch, which this verdict does not repeat or vouch for.
