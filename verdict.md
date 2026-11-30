Fix review: merge 745b7770215d1149989cb8339257373d27c5d81e

bus-nonce: 06eb60828c527fdf7485c7f3066c544a
pending-ci: gate

## Round

Round 8 on #3933. The earlier verdicts were: merge 7c18ebb557, merge 8db54b12cb, blocked d70f2ef0fa, blocked 9e745e558d, merge d0533a3744, blocked 0b3ed12155, and merge 70ae6343f9. The fourth-round re-cut threshold has long passed, and the orchestrator has not ordered a re-cut. This is a delta review against the last verdicted head `70ae6343f908b9a9e1bab76ff6583ae2ea87b09a` (merge, probe/rev-3933-734ab14c), under fix-review.md step 12.

## Delta

- `review_carry.py 70ae6343f9 745b777021` prints `CARRY` (`ev/review_carry.out`). The 3 branch-only commits (`6760506d0a`, `b10aebc2c8`, `745b777021`) are all merges of origin/main.
- Each merge commit's tree equals `git merge-tree --write-tree` of its parents (`869699878b4a`, `869699878b4a`, `1e93f87edd9e`), so no line was resolved by hand. No `MERGE-CLAIM` marker was printed.
- The PR's own diff is the same set of 76 files, `2917 insertions, 371 deletions`, at both heads. It is taken against each head's merge base with origin/main (`908956ba3c` for the old head, `4ef8f59891` for the new one). Comparing the +/- lines, exactly one pair differs: the base value of `module_excess_loc` in `tests/structure_budgets.json` (21419 -> 21804 before, 21468 -> 21853 now). That is main's own movement; the PR's +385 is unchanged (`ev/own_diff_70ae.diff`, `ev/own_diff_745b.diff`).
- No production delta, so no widening is owed.

## Evidence

- RESULT `git merge-tree --write-tree origin/main 745b777021`: rc 0, no conflict (`ev/merge_tree.out`). Origin/main `4ef8f59891` is this head's own merge base.
- RESULT the targeted mutants were re-run at this head on `tests/features_surface.py`, which holds the part B span. Unmutated: `ALL 113 FEATURE CHECKS (surface) PASSED` (`ev/surface_unmutated.txt`).
  - `sysid.py:1382` `armable`'s `and not probe_missed` dropped: `3 of 113 FEATURE CHECKS (surface) FAILED`, namely the three [CE] 2 precondition checks the body names (`ev/surface_m1.txt`).
  - `draw_range.py:1070` `elif not sweep:` turned to `else:` (carry 8's null mutant): `5 of 113 FEATURE CHECKS (surface) FAILED`, namely the five routing checks the body names (`ev/surface_m2.txt`).
  - Both mutants were made on throwaway copies; the reviewed worktree was not modified.
- RESULT `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`. `python3 dev/audit/harnesses/features_freeze.py --check`: `FEATURES FREEZE: HOLDS (0 refusal(s))`.
- RESULT `VERSION`, `manifest.json`, `RELEASE_NOTES.md` and both claim files are untouched three-dot.
- RESULT `git diff $(git merge-base origin/main HEAD)...origin/main -- dev/governance/roles/` is empty, so the role contracts are current.
- RESULT review packet (`ev/review-packet.md`): `CARRY-AUDIT: 3 finding item(s): 3 routed, 0 unrouted, 0 bad destination(s)` and `FIGURES: 11 resolved, 1 not verified, 0 refused`. The unverified figure is a bare `node`. Its refusal `introduced-red: unreadable` was taken while `governance / instrument-self-tests` was in progress; classify decides, as the brief directs.
- The measurements of the earlier rounds carry under C4, and their evidence stands on the earlier probe refs: the fix's harnesses `ev/flat_starve.py` and `ev/abort_starve.py`, the `_served` and `_experiment_duty` mutants, and the archscore figure. The CI heavy runs (`tests / fast`, `tests / mutation`) are cited, not re-run.
- CI at this head: `merge_train.py classify 745b777021 --pr 3933` printed WAIT from 13:54 to 14:23 UTC. Its last line was `WAIT 745b7770215d1149989cb8339257373d27c5d81e pending: gate red: none` (`ev/classify.log`). The check runs at the cutoff are in `ev/checks_at_cutoff.txt`. The relay posts this verdict only once CI is GREEN at this head.
- Owed reds (`merge_train.py owed-reds`) are `tests / coverage-ratchet`, `tests / fast (3.14)`, `tests / mutation`, `tests / typing` and `validate / validate-hacs`. Classify reads no red among them at the cutoff. The `tests / mutation` failure the digest shows is the by-construction unpinned-sites red that the body answers under `## Red checks` and `## Unpinned sites`.

## Notes

- Note: stale-figure: the body's `## Figures` says `ALL 101 FEATURE CHECKS (surface) PASSED` at this head, but this head prints `ALL 113 FEATURE CHECKS (surface) PASSED`. This is paperwork, not a block, and it was already noted at 70ae6343f9. Carry: dismissed: body figure only, no code or later stage depends on it

## Findings

none
