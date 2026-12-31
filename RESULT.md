Fix review: blocked 833d27396eb713b803448108866c86cc6896e8f7 class-open: roster_lib._unsettled settles a moved carry by a different, longer carry that contains its text

Round 5 of this group; from the fourth a re-cut is owed (fix-review.md). The repair below is small enough to be that cut. Scope: the delta after 3e6bf8bd32 (28f429e4ae, 6c86556930 and the row b7083ea6d1), main's own files apart.

## Blocks

1. `_unsettled` takes every carry of the destination for which `text in str(d)` holds, and the first settled one answers. A different, longer carry therefore settles one that nobody implemented, dismissed or received. `ev/attack.py`, `ev/attack-head.txt`: the group reads done where the owner's rule asks open when
   - the longer carry's id starts with this one's (`D14-k1-1`, `D14-k1-12`), and it is implemented, dismissed, or pending at a live group;
   - the longer carry only cites this one;
   - the exact text is pending at the finished destination and the longer carry is implemented.

   Why the roster is plausible:
   - The live round-13 roster (49df82287f) holds `R12-TEXT-comments-production` carry 12, `round12 register D5-s3-04, comment half only: ...`. `ev/live_case.py` moves the whole item `round12 register D5-s3-04` there with `mark-carry` and marks the comment half implemented. Both groups read done, and the whole item is unmarked nowhere. The source group is mine: no live group holds the bare text today.
   - Carries that are only a register id are common: 35 on the round-12 roster, 17 on round 13.
   - `mark-carry ... moved` does not ask whether the destination holds the text. On the round-12 roster 77 of 103 moved carries have no copy at their first destination, so there this test alone decides.
   - Null: with an id that does not contain the other, the same roster reads open.

   The containment test was already in the head that round 4 passed; this delta rewrote the function and kept it, and this round's brief asks for it.
   Carry: dismissed: repaired in this branch before it merges

2. Same function, the same text twice: one copy dismissed as a duplicate, the other pending at a finished or refused destination. The source reads done with a remaining carry that no live group has. Less grave, as the pending copy stays visible: a finished destination reads open itself, and `carry_audit.py` lists a pending carry on a closed group as STRANDED (read in its code, not run).
   Carry: dismissed: repaired by the same change as item 1

**Smallest repair** (`ev/repair.diff`, a reviewer's prototype):
- Compare `carry_text(str(d))`: equal to the text, or ending in `": " + text`. That is the form of all 36 longer copies on the two live rosters (`Routed from <group> (...): <text>`).
- An implemented copy settles; otherwise every copy found must be settled.

The first point alone closes item 1. With both, wrong readings go from 9 to 0, `--self-test` of roster_lib, roster_edit and plan_audit passes, and no live roster reads differently. Rows to add: id prefix, a citing carry, and pending beside a dismissed copy. Replacing the test by plain equality already fails a row, so the wrapped form is pinned.
Limit: the rosters of rounds 10 and 11 also have copies with words after the text (`(items ...)`, `Carry: ...`). In a round-13 roster such a copy would read open, which is the safe side; the instrument page should name the accepted form.

## Asked, and sound

- Attack on the rule: chains up to four groups, circles (back to the start, past the start, to itself), a receiver that becomes done, carries-open, refused, refuted, deferred or absorbed, a receiver removed, a sink, a replaced move. All read as the rule asks. A group with only dismissed or moved carries reads open.
- `mark-carry` on a moved mark: the old mark stays. Refused: the same group, the group itself, an unknown group, a finished group, a dismissal, an implementation, and a move after a dismissed or implemented mark. By itself it settles nothing; a move to a live group without the text settles only through item 1.
- Live rosters: round 13 has no merged group, so nothing reads done. Round 12 is read as written: 161 groups read done, 17 of them with an unmarked carry, as the pre-13 exemption means. With the rule forced on it 6 read done, none with a remaining carry by an independent strict check (`ev/forced.py`, `ev/live-rosters.txt`).
- Mutation proof: 13 mutants over the delta's conditions, all killed; the unmutated run passes (`ev/mutants.txt`).
- Merge with origin/main 9fdad610b6: no conflict. On the merged tree the self-tests of 12 tools, structure, brief_lint and policy_lint `--budgets` pass (`ev/merged-tree.txt`).
- The diff touches no production file, golden, claim file, budget, closure or version.

## Not run

- `env_drift.py --all`: stopped at my 220 s limit, no result. The diff reaches no solver or fixture.
- `beat_jobs` self-test and mutants, the `r10_roster_ops_mutants.py` plants, and the gate. Red history was not read; there is no pull request.

## Note

- `implemented` at a destination settles the source without a check of its sha. A merged destination is judged on its own marks; a refused, deferred or absorbed one never is. `mark-carry` documents that it records shas on main, so this needs a hand-written mark. Carry: dismissed: only a hand-written mark reaches it
