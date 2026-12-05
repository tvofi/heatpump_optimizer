Fix review: blocked b6828434784ff78884502f9398f20e3d417135e8 mutation-vacuous: disposeconflict

bus-nonce: 9b90b335df3ec8c3b4ef9451cd5a993a

Round 1 (first review of #4099; full scope).

## Block

- mutation-vacuous: disposeconflict. The body's Carry 1 says `dispose refs/heads/handoff/<topic> <sha>` records every refused key that tip holds in `cloud-handoff-failed`, `.tries` **and `.conflict`**. I dropped `"$hf.conflict"` from dispose's `cut -f1` (cloud_relay.sh, the `# mut:disposerecord` line). The mutant SURVIVED `bash tools/audit/seat/cloud_relay.sh --self-test` (ev/mutants_reviewer.txt; spec in ev/reviewer_mutants.json). The self-test's dispose rows only dispose `ancestry reds` and `unpinned sites` refusals, never a CONFLICT (76) key. Its sibling `disposetries` (dropping `.tries`) is KILLED. Without the `.conflict` keys, a disposed conflicted update stays owed as `handoff-update ... CONFLICT main=...: fixer reconcile` and reruns once main moves. That is the P750 "disposed refusal comes back" defect this PR fixes, left open for the conflict class. The code as written looks right, but nothing pins it. Repair: one `chk` row that disposes a CONFLICT-held key at its tip and asserts it is neither owed nor rerun after main moves, then re-run `disposeconflict` and record it KILLED (add it to dev/audit/harnesses/r11_relay_update_conflict_mutants.json).

## Evidence

- Head reviewed: b6828434784ff78884502f9398f20e3d417135e8 (ev/HEAD.txt). PR head re-read via the API at verdict time: unchanged.
- The body's figures were measured at 987059beb6. `review_carry.py 987059beb6 b6828434784ff78884502f9398f20e3d417135e8` prints CARRY, and `git diff 987059beb6 b6828434784ff78884502f9398f20e3d417135e8 -- tools/audit/seat/` is empty, so the code tree is the one measured.
- RESULT merge-tree: `git merge-tree --write-tree origin/main b6828434784ff78884502f9398f20e3d417135e8` rc 0, tree 34af955077 (origin/main 9c5cb56925). No conflict (ev/merge-tree.txt).
- RESULT CI: `merge_train.py classify b6828434784ff78884502f9398f20e3d417135e8 --pr 4099` prints `GREEN b6828434784ff78884502f9398f20e3d417135e8 pending: none red: none`, rc 0 (ev/classify.txt). There are no reds, so no `## Red checks` answer is owed.
- RESULT PR mutation proof re-run: `mutant_run.py --spec dev/audit/harnesses/r11_relay_update_conflict_mutants.json --cmd 'bash tools/audit/seat/cloud_relay.sh --self-test'` printed SURVIVED NULL and 8/8 KILLED (conflictexit, conflictmain-hold, conflictmain-never, disposedkey, disposerecord, stalefixer, verdictkind, replayfixer), rc 0, in one run (ev/mutants_cloud_relay.txt).
- RESULT reviewer mutants: SURVIVED NULL, SURVIVED disposeconflict, KILLED disposetries, rc 0 (ev/mutants_reviewer.txt).
- RESULT `bash tools/audit/seat/cloud_relay.sh --self-test`: `cloud_relay self-test: 565 checks, 0 failed`, rc 0, matching the body (ev/cloud_relay_selftest.log).
- RESULT `bash tools/audit/seat/update_pr.sh --self-test`: `pr_args self-test: 306 checks, 0 failed`, rc 0, matching the body. The rows for mut:updcodeconflict, mut:updconflict and mut:conflictpaths, and both flipped CONFLICT (76) rows, all print ok (ev/update_pr_selftest.log).
- RESULT closure select at this head: `MODE: SCOPED -- 1 script(s) run, 38 scoped out`; `scope.run` names tests/doc_claims.py. The body's "37 scoped out" was taken at 987059beb6, before the main merge added a script. That is a figure at another head, not a defect (ev/closure_select.txt).
- RESULT `PYTHONPATH=tests/hastub python3 tests/doc_claims.py`: `ALL 449 checks PASSED` (ev/doc_claims.txt). `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED` (ev/structure.txt).
- Class check: the body's rule `git grep -n 'merge_main_with_drivers \|merge_or_conflict ' -- tools` at this head returns exactly the body's seams: update_pr.sh:92 and :101 converted; handoff_push.sh:201 and :218, open_pr.sh:150 and remerge_main.sh:52 hand-run, plus the pr_args.sh definition and self-test rows. None is missing.
- No VERSION, manifest-version, RELEASE_NOTES or claim-file change in the three-dot diff (ev/diffstat.txt).
- No finder's harness is named. This is a design-carry group (R11-CARRY-RELAY-P12 part 2), and its harness is the instrument's own self-test plus the committed mutant spec.
- `fixer-round` is an existing ledger.py KIND ("derived"). The relay's level lines reach owed_unactioned.py through its generic `OWED: OWED <utc> <kind> <ref> <sha>` keyer, so the new kind needs no keyer change.

## Friction

- The cloud seat's Stop hook repeatedly asked for untracked files to be committed. The only untracked path in the checkout was a stray directory named `".git\n/"`, which this seat did not create. Nothing was committed: the brief permits writes only to the return probe ref.
