Fix review: merge e5a548d3ad7f70d02bdcab77b66fb834d44e9a31

Round 6 of this group, a delta round: 833d27396e..e5a548d3ad (one commit, `roster_lib.py` and its instrument page). The re-cut owed since round 4 is the one round 5 asked for.

## The last round's blocks: both closed

- `ev/attack.py` (round 5's, unchanged): 9 wrong readings at 833d27396e, 0 at the head, 0 on the merged tree.
- `live_case.py` on the round-13 roster 49df82287f: the source read done at 833d27396e and reads carries-open at the head, "holds no carry with its text" (`ev/live_case.txt`).

## Attempts to settle a wrong carry (`ev/attack2.py`, 34 cases, mine)

Of the cases that must read open, 16 of 19 do: text followed by more words, no space or a line break after the colon, a short text as the last words of another, marks inside the text, a mark with no space before it, an empty text beside other carries, a blank dismissal, other case, a wrapped copy at a refused group, copies at two destinations, two copies with one still pending behind a move, an implemented mark replaced by a move. The three that settle are notes 1 and 2; all three settled at 833d27396e too. An implemented copy beside a pending one settles the source, as the rule states; the pending copy keeps its own finished group open.

## Attempts to keep a rightly settled carry open

Of the cases that must settle, 10 of 15 do. The other five read open, the safe side: note 3.

## Live rosters

- Round 12 at 4600f0adf5, 49df82287f and 4dccbbd14a, round 13 at 49df82287f; as read and with the rule forced; every moved carry too: 1622 readings, none differs between 833d27396e and the head, in stage or reason. So no group needs a named reason.
- Forced on round 12, 6 groups read done and round 5's strict check finds no remaining carry in them (`ev/live-rosters.txt`).

## Mutation proof

- Deleting each of the delta's 7 statements in `_unsettled`: all killed (`ev/delete_lines.txt`).
- 13 altered conditions: 12 killed, 1 survived, note 4 (`ev/mutants2.txt`). The unaltered run passes.

## Join with main 112bd310b5

No conflict. On the merged tree the self-tests of 12 tools, structure, policy_lint, policy_lint `--budgets` and brief_lint pass (`ev/merged-tree.txt`), and both attacks and the live readings equal the head's. The branch touches no production file, golden, claim file, budget, closure or version.

## Notes

1. Note: residual-form: a carry that only cites the text but ends in `: ` and it counts as a copy, so `The harness is noisy on this one, not on: <text>`, implemented, settles it. The instrument page says a citing carry is not a copy; for this ending that is not so. I do not block: on the live rosters all 31 such endings in the two newest are routings (`From`, `Routed from`, `Re-routed from`), none a citation. Asking for one of those openings would close it.
   Carry: dismissed: no live roster holds such a carry
2. Note: residual-form: an empty text is settled by a carry ending in `: ` with nothing after it.
   Carry: dismissed: no live carry is empty
3. Note: safe-side: these read open though settled: white space at the end of only one of the two texts; a wrapped text moved to a group that holds it bare; words after the text; a live pending copy beside one moved back in a circle.
   Carry: dismissed: reads open, which is the safe side
4. Note: test-gap: no row pins the order of copies. With `return whys[-1]` in place of the last line the self-test passes, as its row has the dismissed copy first. The code is right in both orders (`ev/attack.py` has the pending copy first). One more row with the two swapped would pin it.
   Carry: dismissed: the code reads both orders rightly

## Not run

- `env_drift.py --all` and the gate: the delta reaches no solver, fixture or production file. The builder reports a scoped gate at rc 0; I did not repeat it.
- Red history was not read here; there is no pull request.
