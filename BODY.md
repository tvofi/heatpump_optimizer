The round's plan now carries one closing date, `summary.closure`, computed by `replan.py` alone. It adds to the work list what that list leaves out: design notes still owed, what a week's allowance has been buying, what each account has already used, and the late groups still to come. A group counts as merged whatever follow-ups it still has open, and a recorded merge that cannot be read leaves no date. The plan page shows that date as a day, with its back-tested error beside it, its parts in hours and their sources, the approved plan's date beside it, and a list of what is left before the round can close: open batches, merged batches with undecided follow-ups, the closing stamp as the last step, and what was put after it. When an input cannot be read the plan names it and gives no date.

Not in this change: a recorded check of each batch against main, a hand-set estimate, and the two forecast tiles of the page overlay, which are in no tracked file.

The fixed terms are in `tools/plan/durations.json` under `closing`, for round 13 only. Another round has no closing date until its entry is written.

D12 matrix: n/a: nothing under `custom_components/` changes.

## Head

`74f122bce75c41f5c5979000f3792a7c88b48a62`, which holds main at `4a56951fdb79024aee6ab0f2222a0be2eccc716f`.

## Mutation proof

`python3 tools/plan/replan.py --self-test` deletes each of these in a copy and requires the copy's self-test to fail; all do: closing-one-merge, closing-merge-window, closing-late-arrived, closing-late-window, closing-own-pace, closing-no-pace, closing-cap-age, closing-fresh-week, closing-notes-owed, closing-unread-date, closing-pauses-apart, closing-late-paid, closing-stamp-last, closing-check-one, closing-carries-open, closing-merge-unread, closing-pr-merge, closing-shallow, closing-account-share, closing-next-reset, closing-window-scaled, closing-due-in-pause, closing-live-weight, closing-note-weight, closing-share-named.

closing-notes-owed survived at first (the fixture had no open batch that owes no design note); the fixture now has one.

The page's fifteen, by `python3 dev/audit/harnesses/r10_plan_page_mutants.py` with their names (`phases-discovered` and the fourteen `closing-*`), are each killed, 0 survived.

## Null control

The unmutated copy's self-test exits 0. A plan with every closing term at zero is the work list's plan, every instant to the minute, and each part is 0 h. A plan without the closing record draws no block and no approved date.

## Figures

none

## Red checks

none

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
