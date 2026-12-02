Design review: approve f94315c18c9fb86ed5e78fc618d60782ba0667b7

Read at design SHA f94315c18c (revision 3, the ref's tip during review; dispatched at 143e8b3033, which it supersedes). Detached worktree; modules opened at base 6aee1e5b92. Revision 2's one point (design-verdict at 09bdb07e7f, class-open: ci_probe.py `do_cancel`) is answered. ci_probe.py:229 is now listed in carry 10's row and in section 4. `write` (:171-186) calls `record` (:163-169) on ok, FAILED and dry-run. `--log` is refused when absent (:135-136). Harness row E2 subtracts only `ok` lines and prints its inputs.

## Checked against the tree at 6aee1e5b92

- Seam (step 1). Each part has one owner file: A merge_train.py, B orchestrator_tick.py, C gate.py, D merge_throughput.py plus merge_train.py's recorder, E cancel_superseded.py.
  - A budget arm: `merge_fastpath.file_class` already takes `measured` (merge_fastpath.py:60,70), and `admit` at merge_train.py:4244 passes none. `closure.unit_of` (tests/closure.py:482) returns the path itself outside `UNIT_DIRS`, so passing {`tests/structure_budgets.json`} frees only that file. The other ten `*_budgets.json` stay `budget`.
  - A pending: `policy_refusal` (:3549) is the one reader of `wait`, and `land`'s loop is at :3471.
  - A lock: `queue_lock` (:1463) is per state dir. The `--state-dir` defaults are at :11949 and :12006. bus.sh:647 and :655 match the carry 5b row.
  - C: `refresh` (gate.py:380-410) matches, and `MACHINERY_JOBS` (:330) is untouched.
  - E: `post_cancel` (cancel_superseded.py:216) and `priority_step`'s direct POST (:312) are both named.
- Shape (step 2). Every changed behaviour maps to carry 2, 3, 5b, 5d, 5e, 1(i), 0/9 or 10. Rows 5a, 5c, 6, 7 and 8 are dismissed with the base commit that fixed or built them.
- Siblings (step 3). Section 4's greps cover gate readers, state dirs, re-run posts, merge loops, cancel posts and `file_class` callers. `git grep -i cancel` at base adds no production canceller beyond cancel_superseded.py, ci_pause.py:128 and ci_probe.py:229. ci.yml:83's `cancel-in-progress` is GitHub's own concurrency cancel at a superseded synchronize, not at a live head.
- Evidence (step 4). Each part has a failing-first row, a null control that moves under its perturbation, and a mutant. Part D's null arm is the brief's forced-serial arm: serial-routed entries from the `#<pr> serial:` line at :4246, split by parity, with a planted 30 % positive control.
- Siblings in flight (step 5). design/R11-INTAKE-R10-RESIDUE (af8f7048ad) holds no part on `one_pr` or `judge`. design/R11-PRE-PARALLEL-PIPELINE is merged (#3675). R11-CARRY-TOOLCHAIN is ordered after this group on merge_train.py and train.sh.
- Cost (step 6). Five parts in four owner files plus one evidence harness. C is conditional on a count, and E is measure-only.

## Not revise points

- decision: orchestrator. The brief's carry 11 (the BOT_HEAD stop count since 2026-10-20, and how many of those heads had approved pull_request runs at refusal time) has no row in section 1. The design changes no BOT_HEAD behaviour: in part A the bot tip stays serial, and `Train.merges_as_is` is untouched. The carry's own text says the count is owed by the seat holding the train logs (merge_train.py:1237 `BOT_HEAD`, raised at :2131), not by a cloud fixer. Either the orchestrator runs the count with part D's train-log pass on the host that holds the log, or the fixer records `Carry: dismissed:` with the number. Carry: R11-CARRY-MERGE-TRAIN (item c11)
- Revision 3 dropped revision 1's note n1 without saying why. n1 was the self-test text at merge_train.py:7262 ("the latest run (highest id)"), while `latest_runs` (:403) orders by `started_at`. The fixer corrects that check's label in part A, where it touches `latest_runs`'s fixtures. Carry: R11-CARRY-MERGE-TRAIN (item n1)
- Carries 4 and 10 stay decision: owner, as section 3 states. No build waits on them.
