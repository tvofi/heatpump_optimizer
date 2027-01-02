INCOMPLETE - second reader from the home's side, R13-SEAM-LIFECYCLE, head 02794f2b06 (base 84e9033049)

## Findings by weight
1. (not blocking, by path) Carry R13-INTAKE-R12-RESIDUE#84 is half built. After a person's set-point change the entry reloads and
   the old plan is published again. The new mark (first_solve_pending_since, first_solve_pending_bound_s) is in the payload only:
   sensor.py:1622 gives the two keys only on the path without a plan, and the card's startupPhase() asks for state "no plan".
   So the person sees the old plan, unmarked, until the first solve lands. The carry asks to show it on the card. origin/main has
   no mark at all.

## Suspicions, not yet settled (no probe has run so far)
- fault_log.async_close(entry) pops the record by entry, not its own: an end that outlasts the next set-up's 5 s wait closes the new
  run's record. Base released its own record synchronously.
- _close_books waits for an off-loop replay on a second-source house before it saves totals, heartbeat and ledger: past the 5 s
  bound none of the three is saved.
- cycle_draw is detached at release, before the last close: a meter that changes in between books the cut interval at the instant.
- The census of throttled saves sees SAVE_* and *_SAVED_AT names only.

## Carries with no build seen at this head
prework-learner-and-scope.md:4 and :5, prework-stale-and-restore.md:3, R13-INTAKE-R12-RESIDUE#51 and #69.

## Followed and found right, by reading
EntryTasks; the order settlement then energy save; no double booking at a stop with a cycle in flight; _still over prepare, solver,
experiment and tail; gate let go at release; overlapping store reads; fuse advice restored with the ledger document.

## Unread
The homes' hour-by-hour walk, legionella.async_track, notifier and dhw_learning save cadence, tests/_sl_* bodies in part.
