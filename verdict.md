Fix review: blocked 80d94119ea65f630997a2ce6c6a209600090c0c2 architecture-unsound: a pull request that edits only recorded_at turns settled rows back into unsettled ones and passes its own growth; the new self-check builds its repository with a raw git init, which instrument-self-tests refuses; mutant "SEAM_MAP not switched" survives

bus-nonce: aced0ca68d38887d3e1333246b5c116b

Round 2 of this review. Round 1's three items are resolved at this head; the block below is new.

## Block

1. **Rolling `recorded_at` back loosens a settled row, and nothing else reports it.** `unsettled_caps()` decides whether a row is settled from the table at the branch's own `recorded_at`. If a pull request points that field at an older main commit whose table lacks the row, the row reads as landed and not re-recorded, so its cap becomes the measure at its landing, however long ago that was. Driven on this head with this PR taken as main (`ev/rollback_sim.sh`): the pull request adds 260 lines to `optimizer.py` and changes `recorded_at` to `40e513eea4ca`, the parent of the row's landing. No budget number changes.
   - This head: rc 0, `ok module_excess_loc 21779 <= 21779 [landed at 59b17e97ae1b, not re-recorded since; the table says 21519]` (`ev/rollback_sim_260.log`).
   - Null control, the merge base's `structure.py` on the same edit: rc 1, `FAIL module_excess_loc 21779 > 21519 (+260)`.
   - Null control, this head with `recorded_at` untouched (+100 lines): rc 1. With the rollback, the same +100 reads as a gain, rc 2 (`ev/rollback_sim.log`).
   - `budget_raise_gate.py` on the rollback: rc 0, `the diff raises no cap`. On a control that raises the number itself: rc 1 (`ev/raise_gate.log`). Its schema marks `recorded_at` FREE.
   - Other rows whose landing measure is looser than today's number: `class_excess_loc` by 2093, `unloaded_package_imports` by 14, `name_kept_members` by 4, `in_function_copies` by 1 (`ev/rollback.log`). I computed these caps and drove only `module_excess_loc` end to end.
   - To clear it: a row that main's own table already settles must stay settled whatever the branch writes in `recorded_at`. One way is to count a row as settled when either the merge-base table's `recorded_at` or the branch's has it. Add the rollback as a check in `unsettled_row_self_check()`.

2. **The diff turns `instrument-self-tests` red.** `python3 -I tests/throwaway_git.py --check` is rc 0 at the merge base, and rc 1 at this head and on the merge with main: `REFUSE tests/structure.py:4846: subprocess.run(["git", "init", "-q", "-b", "trunk", str(root)],` (`ev/throwaway_git.log`). `selftest_scope.py select` picks `throwaway-git-helper` for this diff (`ev/selftest_scope.log`), so CI will run it.
   - The refusal has a real effect here. The self-check's git calls inherit the caller's environment, and its scenarios run `update-ref`, `checkout` and `config`. With `GIT_DIR` set, `tests/structure.py` in a disposable clone moved that clone's `HEAD` and `refs/remotes/origin/main` and wrote `merge.ledgermerge.driver` into its config. The merge base's `structure.py` under the same `GIT_DIR` changed none of the three (`ev/gitdir_leak.log`). I found no git hook that runs the script today, so this is latent.
   - To clear it: build the repository with `throwaway_git_init` and pass the environment it returns to every git call in the scenarios, including those made through `_git_out` and `measure_at_rev`, and re-derive the closure.

3. **One surviving mutant that is not equivalent.** Deleting `SEAM_MAP_FILE = tmp_path / "tests" / "seam_map.json"` from `measure_at_rev()` leaves all 47 checks green (`ev/reviewer_mutants.log`, `ev/reviewer_mutants_2.log`). At `2b6c5b876e` the head measures `seam_cut_total` 405; the mutant cannot measure that commit, because it reads the live tree's seam map (`ev/seam_mutant.log`). The body's mutant list does not include this line. Every scenario uses the same empty seam map. To clear it: add a scenario whose base has a different seam map.

## Findings

None beyond the block: each item above is for this pull request to settle.

## Evidence

- RESULT round 1 item 1, round 1's simulation at this head: `hidden-growth` rc 1, `21599 > 21559 (+40) [PR-local row`; `false-red` rc 0, `21599 <= 21599` (`ev/hidden.log`, `ev/falsered.log`).
- RESULT round 1 item 2, on #3735's commits: PR head, main after landing and an unrelated pull request are each rc 0 at 21779 (`ev/landing.log`).
- RESULT round 1 item 3: the `breached=` and ref-order mutants are now killed.
- RESULT mutants: 15 of my own and an unmutated control that passes 47 checks. 13 are killed and 2 survive: the one in block item 3, and the `_flow_static.cache_clear()` removal, which round 1 judged equivalent. The first log's `breached const` kill was a syntax error in my mutant; the second log has the corrected one, killed by two checks.
- RESULT head: `python3 tests/structure.py` rc 0, with every row settled (`ev/structure_head.log`).
- `git merge-tree --write-tree origin/main` at main 6502411cdb is clean.
- CI: `classify` prints RED on `gate` alone (`ev/classify.log`). That run was cancelled in the queue drain, and it is not a reason for this block. The stand-in `ciproxy/4849-80d94119` reads `VERDICT: FAIL`: its `run.sh` did not finish, and it reports the same `throwaway-git-helper` refusal. It attributes its other five nonzero steps to a replay fault; I did not check those.
- The diff touches `tests/structure.py`, `tests/closures.json` and one delivery row: no claim file, `VERSION`, manifest, release notes or budget value.
- The body says `ci_predict.py` predicted no red. I did not re-run it.
- Not re-derived: the census of the other ten budget tables, the archscore line, the `policy_lint` and `field_coverage` lines, runs A, B, E and F, and the gate run at 5f83b4b901.
- The simulations and mutants are the reviewer's own instruments. The group names no finder harness.
- Comms: the inbox held `CMD 1 STOP`, sent 11:04:17Z, saying the result is on origin. This seat claimed its job at 11:41Z and had returned nothing, and the topic is shared with round 1's seat, so I read the command as meant for that seat and finished the review. I sent single heartbeats, not the 10-minute loop.
