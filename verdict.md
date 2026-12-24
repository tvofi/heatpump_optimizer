Fix review: merge 72a1ee4c1ed813531e0ba4149e63b6d049edf9f2

pending-ci: gate

R12-SEAM-services-repairs-F, second review. Read as the difference from c2efbac305, which was blocked: the repair (cd45ab518a), two fixtures (9b4f1c8acd) and the merge of main 29be5a7849. The first review's other results stand; none of its lines changed.

## The blocking finding is cured

An install without hot water saves the Hot water page again. My own probe (`ev/page_probe.py`) drives the real options step with the values the form shows; stored off window 06:00-07:00 unless named:

| install and save | 29be5a7849 | c2efbac305 | this head |
|---|---|---|---|
| never set up, untouched | saved | refused | saved |
| switched off, untouched | saved | refused | saved |
| either, with the minimum set to 31 | saved | refused | saved |
| switched off, a clashing schedule still stored, untouched | saved | saved | saved |
| switched off, clashing windows typed (they turn hot water on) | saved | refused | refused |
| switched off, clear windows typed | saved, on | saved, on | saved, on |
| hot water on, clashing windows typed | saved | refused | refused |
| hot water on, a contradiction already stored, another field edited | saved | saved | saved |
| null: off window 02:00-03:00, or none | saved | saved | saved |

The five saves that turn nothing on leave hot water off. What the page judges is what `_hot_water_finish` then stores: the same two functions, in the same order. The suggested-keys page judges with `explicit=True`, as its own save does.

The what-if and N1 are cured by reading: `_refuse_quiet` drops the windows an entry without hot water does not keep, and `_hot_water_week` is empty there whatever is stored. The new check covers three installs, three actions and four calls; it was read, not run by me.

The finder's harness `f_off_overlap.py`, base then head: accepted_overlaps 2 and 0, null 0 and 0, control 2 and 2.

## The merge of main

Two files were resolved by hand. `button.py` keeps both imports. The structure budgets go down only. No version, claim or golden file is in the diff.

## Notes

- Note: main has moved, and `git merge-tree` against b3809bfe1a now conflicts in one place, the allowed-log table in `tests/entities.py` (rows of `disinfection.py` and `pump_arbiter.py`). The resolved table must hold what the check counts on the merged tree. That resolution needs its own reading. Carry: dismissed: owed by whoever merges main into this branch, before the merge
- Note: turning hot water on without naming a window, over a stored off window inside the default schedule, is accepted as at the base. The body says so. Carry: dismissed: not a regression, and stated
- Note: not run by me: `tests/features_surface.py`, `tests/entities.py`, the mutation sites and the gate. Carry: dismissed: owed by the cloud test, see `pending-ci`
