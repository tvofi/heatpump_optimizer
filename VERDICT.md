Fix review: merge b38cd08a043824d3985ed0caf025265fd2c7bb82

bus-nonce: fa4af5c54cf33102eac8fcd0a3e2ca01

## Scope

This is round 1, a full review at b38cd08a043824d3985ed0caf025265fd2c7bb82: `3b2068d47b` merges origin/main into the code tip `0a13c06ac9`, and `b38cd08a04` adds the delivery row. Merge base with origin/main is 37086c73d8. The body measured the code at base 659e9bd5d7. Running `git diff <merge-base>...origin/main -- dev/governance/roles/` prints nothing, so the role contract in force is current. The diff touches only tooling under `tools/`, a harness, a delivery row and closure tables. Nothing under `custom_components/` changes, so the kernel-matrix step does not apply.

## Evidence

- CI: `merge_train.py classify b38cd08a043824d3985ed0caf025265fd2c7bb82 --pr 4102` prints `GREEN b38cd08a043824d3985ed0caf025265fd2c7bb82 pending: none red: none` (rc 0). I ran it twice; the second run came just before this verdict. The live PR head is still b38cd08a043824d3985ed0caf025265fd2c7bb82.
- Merge: `git merge-tree --write-tree origin/main b38cd08a043824d3985ed0caf025265fd2c7bb82` exits 0 (tree 3f05e610c3) with no conflict and no claim-file conflict.
- Self-tests at the head (`python3 -I tools/audit/seat/<f>.py --self-test`) match the body exactly: owed_watch 84/0 failed, sweep_gantt 18/0, verdict_audit 20/0, roster_lib 135/0, cloud_dispatch 213/0, review_strength 146/0, plan_table 28/0.
- Harness: I ran `dev/audit/harnesses/tick_owed_p2_readers.py` (sha1 19b05eb643, the copy at the head) in worktrees at 659e9bd5d7 and at the head. The fixer built this harness; it is not a finder's. The carries came from review and body items and named no harness.
  - At the base, the figures reproduce exactly: owed_watch.fired raised ValueError (month 13); sweep_gantt 4 of 49 disagree; verdict_audit 16 of 49; fixer_of against resolve_model 37 of 885; plan_table 21 of 885; base rule 898 of 2103.
  - At the head: 50 read; 0 of 50; 0 of 50; 0 of 885; 0 of 885. The rows arm prints 912 of 2105 with 0 reassigned. At the code tip 0a13c06ac9 it prints the body's 911 of 2103. The extra rows come from main's delivery rows merged in at 3b2068d47b, not from this change.
- My mutants: the driver is ev/mutants-driver.py and its output is ev/mutants-head.txt. I applied each one to a worktree at the head, ran the named self-tests, then restored the file. 9 of 11 were killed:
  - group_model precedence put legacy-first
  - the string model applied to every role
  - the fire_stamp ValueError guard dropped
  - the `FIRED ` lead dropped from FIRED_STAMP
  - row_group reduced to an exact match only
  - row_group taking the shortest prefix first
  - row_group reading the first match only
  - model_refusal made never to refuse
  - plan_table's role order swapped
  
  The 2 survivors are listed under Findings. The body's own hand-run reverts (M1 to M3, H1 to H3, plan_table) target the same hunks; my kills confirm each arm is pinned.
- Null controls: the 20-hours-later arms in sweep_gantt and verdict_audit pass at the head (inside the self-tests above). The rows arm's `0 a base-resolved row now reads as another group` holds at the base, the code tip and the head.
- Class, stamp rule: I re-ran `git grep -nE 'FIRED_STAMP|fire_stamp|recent_fired|recent_lines|\\d\{4\}-\\d\\d-\\dT' -- tools` at the head. It returns ci_probe, gh_calls, merge_train, owed_watch, sweep_gantt, verdict_audit and tools/plan/size_durations, which is the body's list, each with a disposition. I also checked every other `FIRED` reader under tools/audit/seat: gantt_drift.py only substring-matches `FIRED`, and orchestrator_tick.py reads through owed_watch.fired. Neither parses a stamp.
- Class, model rule: I re-ran it at the head. Its file set is cloud_dispatch, finder_overlap, handover_prompt, instruments/cloud_dispatch.py.md, plan_page, plan_table, review_strength, roster_lib, token_ledger, tools/plan/replan.py and tools/policy/fixtures/wave-1b-931dffe.json, which is the body's list, each with a disposition. The rule is scoped to `tools`. I widened it to the whole tree; the one live reader it finds outside `tools` is under Findings.
- Behaviour downstream of owed_watch.fired: `seat_on` (owed_watch.py:117) treats a None stamp as always recent, and `_fired_since` (:201) treats it as never. Before this change, P634-shaped lines (`FIRED <stamp>`, `- FIRED <stamp>`) parsed to None. They now get a real stamp, so they age out of the 120 min seat window and count for blocked-no-fire. That is the intended single grammar, and orchestrator_tick reads only through these two functions.
- Instruments: closures.json adds the harness to a measured closure. selftest_closures.json adds the rosters and cloud_dispatch's imports to review-strength-enumerator's reads, which the new census arm does read. CI's closure-scope, closures and instrument-self-tests checks are green at the head. `git diff --name-only` from the merge base shows VERSION, the manifest, RELEASE_NOTES.md, tests/golden and both claim files untouched.
- Owed reds: `merge_train.py owed-reds` names a set, and none of it is red at this head. The body's `## Red checks: none` matches the checks.
- Forward-carry: the body declares none, and the carries it builds (0, 1 and 2 of R11-CARRY-TICK-OWED-P2 on handoff/audit-r11-roster) are its own. Carries 3 and 4 of that group say nothing is to be built here, and the body does not build them.

## Findings

- Survivors: a boundary mutant from `>=` to `>` survives in both rewritten window lines, sweep_gantt.py:80 (`w >= cut`) and verdict_audit.py (`w.timestamp() >= cut`). No self-test pins a stamp exactly at the 12 h edge. Both survive at base 659e9bd5d7 too, against the old regexes' `>= cut`: sweep_gantt 16/0 and verdict_audit 18/0. So the gap is older than this PR, and the PR does not widen it. Carry: dismissed: pre-existing unpinned window edge, the same at the base; the stamp's minute precision makes the edge one instant, and no caller's behaviour turns on it
- `.claude/workflows/web-fix-wave.js:479-480` reads a group's model as `g.fixerModel ?? 'opus'` / `g.reviewerModel ?? 'opus'`. It is outside the body's `-- tools` model rule and does not read `model.<role>`. On the orchestrator rosters it would differ from `roster_lib.group_model` on 15 fixer models of 895 groups (for example R10-REPLAY-OPEN-LOG opus against sonnet, and R9-F10.8 sonnet against opus). However, roster_lib.py:178-186 records that the orchestrator rosters are not web-fix-wave rosters, whose vocabulary they do not use. The one web-fix-wave roster in the tree, `.claude/workflows/wave-3l-groups.json`, holds only the legacy fields (10 groups, `model` None), where both reads agree. So no live population is read two ways. Carry: dismissed: web-fix-wave.js reads only its own .claude/workflows roster vocabulary (wave-3l, legacy fields only), on which it and group_model agree; no orchestrator roster is a web-fix-wave groupsFile (roster_lib.py:178-186)
