Fix review: blocked 1f907121c58764a4819bb1a00f64c783093ccc39 class-open: a new row whose recorded_at names a side-branch commit that carried the row is settled at its written number once it lands, so the next pull request's growth passes
pending-ci: gate

Round 4 of #4849, a delta review: `git diff 145018f7 1f907121` (one commit, `tests/structure.py` only) and the block at 145018f7004e16daae0ccbbf437614e32c9e4591 (`probe/pre-4849-145018f7-local`). That block is resolved. One seam of the same class is still open; it was open at 145018f7 too and no earlier round named it. The role contract says a re-cut is owed from the fourth round; whether this one-condition fix needs one is the orchestrator's call.

## Block

**`recorded_at` still raises the cap for the next pull request when the row is new.** The three new refusals cover rows main already holds. The one that catches "settled at a number nobody re-recorded" is behind `if rerecorded:`, and `rerecorded` is false for every row absent from the merge base. Driven in the self-check's own repository (`ev/planted_sim.py`, `ev/planted_sim.txt`):

1. PR 1 carries a commit X whose table has the row, and a later commit that drops it. Main's table does not change, but X is now an ancestor of main.
2. PR 2 adds the row at 190 where main measures 150, with `recorded_at` = X. `ratchet()`: rc 0, `ok module_excess_loc 150 <= 150 [PR-local row: ...; the table says 190]`. No refusal.
3. PR 3 grows the tree by 40 and edits no number: rc 0, `ok module_excess_loc 190 <= 190`.

- Control, the same steps with `recorded_at` = r0, a main commit without the row: PR 3 is rc 1, `FAIL module_excess_loc 190 > 150 (+40) [landed at ...`. Only `recorded_at` differs.
- Control, X on PR 2's own branch: rc 1, `not an ancestor of origin/main`. So PR 1 is needed.
- `budget_raise_gate.file_raises()` returns nothing for a new row at an inflated number; on an existing row raised it reports the raise (`ev/raise_gate.txt`).

This contradicts the body's "`recorded_at` alone moves no cap, in either direction, in this pull request or the next one", and the body's enumeration does not name it. How likely it is: `--record` never writes such a value, so it takes a hand edit and a planted commit merged beforehand. That is harder to reach than the last round's one-line edit. PR 2's log does print "the table says 190".

One limit of the simulation: PR 1 is rc 1 there, because the test repository measures the row before any table carries it, and its starting commit r0 is rc 1 for the same reason. I did not drive the case where PR 1 brings in and removes the metric together with its row.

To clear it: make that refusal cover absent rows as well. I tried `if key in (settled or ()) and budgets[key] > cap:` in place of `if rerecorded:`. PR 2 is then refused, `would settle module_excess_loc at 190 without re-recording`, the r0 control is unchanged, and all 74 checks pass. Add the scenario to `unsettled_row_self_check()`.
Carry: R12-RATCHET-LOCAL-ROWS

## Prior findings

1. Round 3's block, the rollback over two pull requests: resolved. The previous reviewer's script at this head (`ev/two_pr_sim.txt`): PR 1 rc 1, `recorded_at 40e513eea4ca is not main's 8178ae9f363a or a descendant of it`; PR 2 with PR 1 forced onto main rc 1, `21779 > 21519 (+260)`; control rc 1, same line. Its `budget_raise_gate rc=1` lines are about the script's placeholder body, which has a raise section without the required lines, not about a raise. Carry: dismissed: resolved at this head
2. Rounds 1 and 2: the delta does not reopen them. Their self-check scenarios pass and `throwaway_git.py --check` is rc 0 with 0 sites refused. I did not re-run those rounds' simulations. Carry: dismissed: resolved at earlier head

## Evidence

- RESULT `unsettled_row_self_check()` at this head: 74 checks, 0 failed.
- RESULT mutants: 12 on the lines the delta adds, 12 killed, the revert of both mechanisms included (`ev/mutants.txt`). I did not repeat the rest of the body's 69.
- RESULT false refusals: over the last 300 first-parent commits of main that touch the table, 196 move `recorded_at` and 1 of those is refused, `d25e5333d7`, a real rollback (`ev/census.txt`). This agrees with the body: its second case, `2385df6348`, keeps an old value and does not move it.
- RESULT `tests/structure.py` in a clone at this head: STRUCTURE RATCHET PASSED. `tests/doc_claims.py`: ALL 476 checks PASSED, rc 0.
- `git merge-tree --write-tree origin/main` at main d92805c868: clean, rc 0.
- The PR's diff is `tests/structure.py`, `tests/closures.json` and one delivery row: no claim file, `VERSION`, manifest, notes or budget value.
- The pull request branch is still at 145018f7; this head is the handoff ref, which had not moved when I re-read it before publishing.
- The simulations, census and mutants are the reviewer's own, except `two_pr_sim.sh`, which is the previous reviewer's with the head SHA changed. The group names no finder harness.
- Not run: the gate, `tests/entities.py`, the closure derivation, archscore, `ci_predict.py`, and the census of the other ten budget tables.
