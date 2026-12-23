Fix review: blocked 53fb9802fced404dbf612545f7614d020213d5b3 mutation-vacuous: branch settled on base, main settled on base
pending-ci: gate

Round 5 of #4849, a delta review: `git diff 1f907121 53fb9802` (one commit, `tests/structure.py` only) and the block at 1f907121c58764a4819bb1a00f64c783093ccc39 (`probe/pre-4849-1f907121`). That block's class is closed, shown by command below. I found no fault in the rule at this head that lets growth through. What blocks is a line this delta writes that no check pins.

## Block

**Reading the branch's `recorded_at` on main's line is not pinned.** In `unsettled_caps()`, changing `settled_rows(recorded, line)` to `settled_rows(recorded, base)` leaves all 91 checks green (`ev/mutants.txt`, "branch settled on base"). It is not equivalent. Driven in the self-check's own repository (`ev/survivor_sim.py`, `ev/survivor_sim.txt`):

| scenario | head | mutant |
|---|---|---|
| S1 adds a row at 150 and lands; S2 is cut from S1's tip, grows by 40, writes 190 and `recorded_at` = S1's tip | rc 1, `190 > 150 (+40) [PR-local row` | rc 0, `190 <= 190` |
| the branch's base merged main after main re-recorded; nothing grows | rc 0, `150 <= 150` | rc 1, `would unsettle module_excess_loc` |

So the mutant passes a stacked pull request's own growth, and it also refuses a pull request that moves nothing. In the first scenario main is still rc 1 after landing. The body's `## Figures` says all three callers of `settled_rows()` pass main's line; its 63 mutants include that swap for the values main held (`once: settles on base`), not for the branch's value or main's.

To clear it: add either scenario to `unsettled_row_self_check()`. No production line needs to change.

The second survivor, `settled_rows(main_recorded, base)`, showed no difference in either scenario. By reading, `once_settled()` reads the same value on main's line and restores what the swap would lose, so I judge it equivalent. It is in the first line only because the contract lists every survivor.
Carry: R12-RATCHET-LOCAL-ROWS

## Prior finding

The block at 1f907121, a new row settled by a side-branch commit: resolved, and the class is closed by command.

- The previous reviewer's `planted_sim.py`, unchanged: the third pull request's growth is rc 0, `190 <= 190`, at 1f907121 (`ev/planted_sim_1f907121.txt`), and rc 1, `190 > 150 (+40) [landed at`, here (`ev/planted_sim.txt`). The control is rc 1 at both.
- `two_pr_sim.sh`, only the head SHA changed: PR 1 rc 1; PR 2 with PR 1 forced onto main rc 1; control rc 1.
- One more route to the same end, a merged side commit that already contains the landing: refused, rc 1, `would settle module_excess_loc at 190 without re-recording` (`ev/stacked_sim.txt`).
- Reverting either half of the fix, or both, is killed.

Carry: dismissed: resolved at this head

## Note

Note: stacked-gain: a stacked branch that shrinks a newly landed row and re-records it now needs a second re-record. S1 adds a row at 150 and lands; S2, cut from S1's tip, shrinks it to 140 and runs `--record`, which writes S1's tip as `recorded_at`. S2's head is rc 0, but once merged with main the tree is rc 2, `gain ... 140 (budget 150, -10)`. At 1f907121 the same steps are rc 0 (`ev/stacked_sim.txt`, `ev/stacked_sim_1f907121.txt`). It does not block: it lets no growth through, one `--record` on main's line repairs it (driven, rc 0), and `tests / fast` checks out GitHub's merge ref, so a run made after S1 landed shows it on the pull request. The body does not state it; a sentence there is enough.
Carry: R12-RATCHET-LOCAL-ROWS

## Evidence

- RESULT `unsettled_row_self_check()` at this head: 91 checks, 0 failed.
- RESULT mutants: 16 on the rule lines the delta adds or changes, 14 killed, 2 survive (`ev/mutants.txt`). I did not repeat the body's other mutants.
- RESULT census, the previous reviewer's `census.py` run from this head: 298 commits, 194 move `recorded_at`, 1 refused, `d25e5333d7` (`ev/census.txt`). The body's 300 and 196 count from a different tip; the refusal is the same.
- RESULT `tests/structure.py` in a clone at this head: rc 0, STRUCTURE RATCHET PASSED. `throwaway_git.py --check`: rc 0, 0 sites refused.
- Conflicts with main: none. `git merge-tree --write-tree` at main 5edddfc24fb7260b968a935ad02e100433a4824a, which contains 114a0cb4, is rc 0; the ledger driver resolves `tests/closures.json`.
- The pull request's diff is `tests/structure.py`, `tests/closures.json` and one delivery row: no claim file, `VERSION`, manifest, notes or budget value.
- The handoff ref was still at this head when I re-read it before publishing.
- `stacked_sim.py`, `survivor_sim.py` and `mutants.py` are mine; the other three scripts are earlier reviewers'. The group names no finder harness.
- Not run: the gate, `tests/entities.py`, `tests/doc_claims.py`, the closure derivation, archscore, `ci_predict.py`, and the census of the other ten budget tables.
