Fix review: merge c3b73bdd68e1d7c648da6c44b260601203228417

pending-ci: gate

R12-SEAM-services-repairs-F, third reading. This head is 72a1ee4c, which I had found ready to merge, with the stack 740a5e5f under it (main b3809bfe1a, #4908, #4914 at 7174152c, #4909 at ab8f1d38) and three structure rows recorded lower.

## The resolution, read against git's automatic merge

- The four write latches (both ECL110 topics, the supply switch, the frequency) are the stack's, whole. Each logs one error and one end line, as this group asked, and a refused frequency write still answers True, so it stays owed. This group's side would have dropped that retry.
- The unreadable-mode notice: `issues.clear_issue` now answers whether the clear went through, and the coordinator keeps the notice open where it did not. `ev/notice_probe.py`: one entry whose first clear fails keeps the notice and the second clear removes it; with two entries, one's clear leaves the other's up.
- `issues.py` keeps both `note_plan_breaches` and `release`; the rename to `_notice_holders` is complete, and `tests/closure.py no-copies` passes here.
- The allowed-log table takes the stack's row, which has the writes that are latched now removed.
- Nothing else differs from the automatic merge but one mutation pin and the budget rows, which only go down against either parent's own record.

What follows is the second review, at 72a1ee4c; none of the code it reads changed in the merge.

## Second review

Read as the difference from c2efbac305, which was blocked: the repair (cd45ab518a), two fixtures (9b4f1c8acd) and the merge of main 29be5a7849. The first review's other results stand; none of its lines changed.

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

- Note: the edge the merge leaves: where re-showing the second entry's text fails, the notice stays up with the first entry's text until the second clears. Carry: dismissed: the notice is still true, and a failure of the notice registry itself is needed
- Note: this head holds #4909 at ab8f1d38, which has moved since. Its later head comes in by an ordinary merge. Carry: dismissed: owed by whoever merges it in, read with review_carry
- Note: turning hot water on without naming a window, over a stored off window inside the default schedule, is accepted as at the base. The body says so. Carry: dismissed: not a regression, and stated
- Note: not run by me: `tests/features_surface.py`, `tests/entities.py`, the mutation sites, the architecture score and the gate. Carry: dismissed: owed by the cloud test, see `pending-ci`
