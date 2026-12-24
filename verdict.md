Fix review: blocked 50a225b2e14ae2b01dec5c2a1ea7559c1948b8e3 instrument-self-tests: five governance steps this pull request turns red, all still red at this head, and the body calls the reds none
pending-ci: gate

Round 4, delta (b5bc7cb2..50a225b2), of PR #4899 (R12-OWNER-HOME-PATH). Body judged at 52b65387eaeadc1f95e68f3a8c9262eddcf84659; it names this head. The previous block is resolved and its class is closed. What blocks is older than the delta: CI finished on the pull request's head dfa75e93 (previous code head bab690e1) after round 3, and no earlier round reports it. A fourth round owes a re-cut decision; every item below is a small wiring repair, not a design fault.

## Blocking

1. **Five steps of `governance / instrument-self-tests` are red, and `merge_train.py classify --pr 4899` calls all five INTRODUCED.** Each was reproduced here at 50a225b2 and is green at the merge base d92805c8 (ev/ci_reds.out). They have four causes:
   - `content_guard.py` (lines 329, 406), `origin_scan.py` (202, 204) and `.claude/hooks/session-start.sh` (221) build their fixture repositories with a raw `git init`. `tests/throwaway_git.py --check` refuses them, and with it the pre-PR self-check. Repair: `throwaway_git_init`.
   - `owner_only_channel.py` runs `ref_privacy.py guard --commits` in a scratch tree that has no `content_guard.py`, so the guard stops on ModuleNotFoundError and the harness's null control fails. Repair: copy the module into that tree.
   - `agreement_py.py --restore` names `content_guard.py` as covered by no restore pathspec of the wave script. The CI predictor's five failures are all in its wave-script lane, which fits the same cause. Repair: add the pathspec.
   - `selftest_scope.py static` calls `push-names-the-host` STALE: its run text changed. The body leaves this to the absorb job, which adds reads and does not clear a changed run text; it needs `selftest_scope.py record --step push-names-the-host`.
   Carry: R12-OWNER-HOME-PATH
2. **`tests / closures` is red: UNDER-SCOPED.** `tests/entities.py` reads `tools/audit/seat/content_guard.py`, which its committed closure does not list, at this head too. The autofix job ran and declined, so the re-record is the fixer's: `./tests/derive_closures.sh --single tests/entities.py`, on Linux.
   Carry: R12-OWNER-HOME-PATH

## The previous block

Resolved. Round 3's harness, unchanged: with the branch deleted on origin and still tracked, the address is on origin after the edit at b5bc7cb2 and is not at this head, with the hook or without; the edit itself is sent. Null: over a live branch the edit is sent at both ends (ev/roster_stale.head.out, ev/roster_stale.prev.out). Its note (branch behind) stands as dismissed: dfa75e93 and this head merge without a conflict.

## The class

Every push whose commit stands on its own ref's tip and is judged over that tip was enumerated: `bus.sh`, `body_push.sh` (two), `state_docs.py`, `roster_edit.py`, `cloud_dispatch.py` (two). All seven now carry a lease on the tip that was judged. Each caller of `write_roster` (`roster_edit.py`, `roster_queue.py`, `roster_sync.py`) fetches through `fetch_branch`, and so does the retry after a lost race. No other site of the class was found.

## Notes

- Note: root-cause-unanswered: `## Red checks` says none were seen. `instrument-self-tests`, `tests / closures` and `pr-contract` are red on dfa75e93; the last is red because the body does not name the second. `prepr.sh --self-test`, `throwaway_git.py --check` and `selftest_scope.py static` would have shown most of it before the push.
   Carry: R12-OWNER-HOME-PATH
- Note: residual-race: `merge_main_bot.py` pushes a merge onto a pull request's branch with no lease, so a branch deleted in the seconds between its read and its push is made again. It is older than this pull request and is registered as republishing.
   Carry: dismissed: outside this class, since it is not judged over its own tip

## Confirmed

- Mutants: 12 of 12 of the reviewer's mutants of the delta are killed, each by the arm for a deleted ref or a null beside it, and the unedited null is green (ev/mutants.out, ev/mutants.py). They take out each of the seven leases, the drop of the tracking ref, the kept old tip, the missing-ref test and the fetch after a lost race.
- The earlier rounds' harnesses: the bus arms read the same at b5bc7cb2 and here; the probe and the hook arm read as they did in round 3 (ev/bus_arms.out, ev/probe.head.out, ev/hook_arm.head.out).
- Self-tests of the changed files, run here: all pass, among them bus 276, roster 333, body 81, cloud 268 and sync 100, the body's figures (ev/selftests.out). `ref_privacy.py --check`: 0 refused. `policy_lint.mjs`: 0 errors, and 0 on the body, which that run read without the live checks.
- The delta holds no merge and touches no version, notes, claim, golden, budget or closure file. The head merges into main 0bd38e01 with `tests/closures.json` resolved by its merge driver.

## Not done

- CI has not run on this head. The gate and the mutation table were not run (CI's), nor the macOS lane. No cloud test result for this head was on origin.
- `prepr.sh --self-test` had not ended when this was written: its raw-git arms had failed at this head and passed at the merge base.

RESULT blocked: 2 blocking items, 2 notes; the previous block resolved
