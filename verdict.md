Fix review: blocked bb63f4218f57e26c13414f6b3583c46d8e08bd1e mutation-vacuous: disposeanykey, conflictclear

bus-nonce: 52a48170b95ae75f1aadeb9061e7b126

Round 2 (delta review over the round-1 head b6828434784ff78884502f9398f20e3d417135e8, whose block was `mutation-vacuous: disposeconflict`).

## Block

- mutation-vacuous: disposeanykey. The body (Carry 1) and the code comment say that `dispose refs/heads/handoff/<topic> <sha>` records the refused keys **that tip holds**. The `awk -v p="${1#refs/heads/handoff/} $2 " 'index($0, p) == 1'` filter on the `# mut:disposerecord` line enforces that scope. I replaced the filter with `awk 1`, so every refused key of every topic and tip goes into `cloud-handoff-failed.disposed`. The mutant SURVIVED `bash tools/audit/seat/cloud_relay.sh --self-test` (ev/mutants_reviewer.txt; spec ev/reviewer_mutants2.json). Every dispose row in the self-test runs with only `topic-a` at `$HS2` in the failed files, since `rtreset` clears them. So no row shows a dispose leaving another topic's or another tip's refusal alone. Without the filter, one orchestrator dispose silences every other open PR's owed `handoff-update` refusal and stops its rerun: the "owed until disposed" contract inverts for every PR but the one disposed. Repair: add a second refused key (another topic, or topic-a at another tip) before the `dispose refs/heads/handoff/topic-a "$HS2"` row, and assert that key is still owed and still reruns after the dispose. Then add `disposeanykey` to dev/audit/harnesses/r11_relay_update_conflict_mutants.json and record it KILLED.
- mutation-vacuous: conflictclear (listed as a survivor per survivor_list.py; lower weight). This mutant replaces with `:` the `awk ... '$1 != k' "$f.conflict" > "$f.conflict.$$"; mv ...` line in `handoff_arm` that drops a conflict entry once main moves. It SURVIVED. The awk readers take the last matching line, so a re-conflict at the new main reads correctly, and the effect I can derive is a `.conflict` file that keeps stale entries. Pin it (assert the entry is gone, or replaced by exactly one at the new main, after the "once main moves it runs again" row), or remove the line if it is dead.

## Findings

- Follow-up: the round's prior block is resolved. The new row group (cloud_relay.sh self-test, "a disposed CONFLICT is not owed again ...", "nor rerun once main moves", "nor owed at the new main") KILLS `disposeconflict` at this head. Carry: dismissed: resolved in this PR, no later stage owed

## Evidence

- Head reviewed: bb63f4218f57e26c13414f6b3583c46d8e08bd1e (ev/HEAD.txt). The PR head re-read through the API before this verdict is unchanged. `git diff 23cefd9919 bb63f4218f` is empty (bb63 is a no-op merge of 23cefd9919), and the delta over the round-1 head is 13 added lines: one self-test row group and one spec entry. No production line moved.
- RESULT CI: `merge_train.py classify bb63f4218f57e26c13414f6b3583c46d8e08bd1e --pr 4099` printed `GREEN bb63f4218f57e26c13414f6b3583c46d8e08bd1e pending: none red: none`, rc 0, both at start and at verdict time (ev/classify.txt). There are no reds, so no `## Red checks` answer is owed.
- RESULT merge-tree: `git merge-tree --write-tree origin/main bb63f4218f57e26c13414f6b3583c46d8e08bd1e` rc 0. No conflict.
- RESULT reviewer mutants at this head (ev/mutants_reviewer.txt): SURVIVED NULL; KILLED disposeconflict, disposetries, disposedcat, conflictrecord; SURVIVED disposeanykey, conflictclear; rc 0.
- RESULT PR mutant spec at this head (ev/mutants_pr_spec.txt): SURVIVED NULL; KILLED conflictexit, conflictmain-hold, conflictmain-never, disposedkey, disposerecord, stalefixer, verdictkind, replayfixer. The run reached the background time limit before its 9th entry, disposeconflict, which is KILLED in the reviewer run above under the same --cmd at the same head.
- RESULT `bash tools/audit/seat/cloud_relay.sh --self-test`: `cloud_relay self-test: 568 checks, 0 failed`, rc 0, matching the body's 568 (ev/cloud_relay_selftest.log). The three new rows print ok.
- RESULT `bash tools/audit/seat/update_pr.sh --self-test`: `pr_args self-test: 306 checks, 0 failed`, rc 0, matching the body (ev/update_pr_selftest.log). The rows for mut:updcodeconflict, mut:updconflict and mut:conflictpaths print ok.
- RESULT closure select: `MODE: SCOPED -- 1 script(s) run, 38 scoped out`, matching the body (ev/closure_select.txt). `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED` (ev/structure.txt).
- RESULT class rule: `git grep -n 'merge_main_with_drivers \|merge_or_conflict ' -- tools` returns exactly the body's seams: update_pr.sh:92 and :101 converted; handoff_push.sh:201 and :218, open_pr.sh:150 and remerge_main.sh:52 hand-run; plus the pr_args.sh:72 definition (ev/class_rule.txt).
- The three-dot diff touches no VERSION, manifest, RELEASE_NOTES or claim file, and nothing under custom_components/ or www/, so no D12 matrix is owed (ev/diffstat.txt).
- carry_audit on the body: `CARRY-AUDIT: 1 finding item(s): 1 routed, 0 unrouted, 0 bad destination(s)`.
- The body names no finder's harness. This is a design-carry group, whose harness is the instrument's own self-test plus the committed mutant spec.

## Friction

- The cloud seat's Stop hook asked for untracked files to be committed and pushed. The only untracked path is `".git\n/hpo-unread.json"`, which this seat did not create. Nothing was committed, because the brief permits writes only to the return probe ref. Carry: dismissed: environment artefact outside this PR, not a code finding
