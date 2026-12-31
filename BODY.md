A merge train started in the background ran on after the session that started it was gone. It now needs a loop lease to start: an owner, an end time and one line naming the sign of effect, optionally a pinned head. A watcher reads the lease while the train runs and ends the whole process tree when the end time has passed, when the pinned head has moved on origin, or after 60 failed readings in a row. The session hook names lease registrations that are expired or unreadable and stops nothing. The self-test bound in `pr_args.sh` ends a whole session by pid, and the CI self-test job now runs the lease self-test. Silence alone ends no loop.

What a running loop needs after the merge:

- A train already running under the old script has no lease registration. The hook says nothing of it and the watcher does not end it; it runs to the end of its batches.
- A new start needs `--lease FILE`, or `--owner-session`, `--end-time` and `--sign-of-effect`, or the matching `HPO_LOOP_*` variables. `merge_train.py sweep` and `add --auto` supply a 12 h lease for the fields left open.
- `train.sh add` with no live train, and `merge_train.py add` without `--auto`, supply none: that start is refused unless the caller's environment carries `HPO_LOOP_*`. The hand launch written in `tools/policy/platform_antigravity.md` passes none either.
- A long train is renewed in its lease file. After a machine sleep past the end time the owner has 10 minutes awake to renew.

## Head

3614f1660a590afcf6bd12d9b5ffb0045eeb79d3

The reviewed head 62196b68ea9f35f3ca89038843bfca6455c3fc3f with two commits on it: the three self-test clones in `tools/audit/seat/hooks/liveness.py` and `tools/audit/seat/merge_train.py` are built through `throwaway_git_clone`, and `tools/ci/selftest_closures.json` records the `hooks-setup` step again (only its `run_sha` changed). The figures below were read at the earlier head except where Red checks says otherwise.

## Mutation proof

Each applied alone at this head in a scratch worktree, then `python3 -I tools/audit/seat/hooks/liveness.py --self-test`:

- `_say` without its `except OSError`: rc 1, 46 checks, 2 failed: `watcher: E1: disk full at the end time: the loop is still ended` and `watcher: E2: disk full for one failed reading, then free: the loop is still ended`.
- `watch_lease` without its `os.kill`: rc 1, 46 checks, 10 failed, among them `watcher: the end time ends the loop by SIGTERM, with no grace while awake` and `watcher: an unreachable origin is read again; a moved head ends the loop`.

## Null control

At main (d04c3bef) neither `tools/audit/seat/train.sh` nor `tools/audit/seat/hooks/liveness.py` contains `check-lease` (`git show d04c3bef:<path> | grep -c check-lease` prints 0 for both): a train starts with no lease and nothing ends it on time. Unmutated at this head the self-test above reads 46 checks, 0 failed.

## Figures

- scoped gate: `MODE: SCOPED -- 4 script(s) run, 41 scoped out`, 7 test scripts passed, rc 0: `GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=d04c3bef186f3f4df0bc8d4eead12773a32b869c ./tests/run.sh`
- structure ratchet passed: `python3 tests/structure.py`
- policy budgets rc 0: `node tools/policy/policy_lint.mjs --budgets`
- brief lint rc 0: `node tools/policy/brief_lint.mjs`
- lease self-test 46 checks, 0 failed: `python3 -I tools/audit/seat/hooks/liveness.py --self-test`
- hook setup self-test 82 checks, 0 failed: `python3 -I tools/audit/seat/hooks_setup.py --self-test`
- merge train self-test 1003 checks, 0 failed: `python3 -I tools/audit/seat/merge_train.py --self-test`
- launcher self-test ok: `bash tools/audit/seat/train.sh --self-test`
- argument library self-test 319 checks, 0 failed: `bash tools/audit/seat/pr_args.sh --self-test`

## Red checks

`governance / instrument-self-tests`, red at 62196b68 (job 163963792445), from this diff:

- Three raw `git clone` sites. They now use the shared helper, with no allow entry. `python3 -I tests/throwaway_git.py --check`: 3 refused before, 0 refused at this head.
- `prepr.sh --self-test`, the raw-git null control and the line after it: cured by the same change, 637 passed, 0 failed.
- `tools/ci/selftest_scope.py static`, `hooks-setup` recorded against older step text: recorded again on Linux with strace (1 step, 0 failed, 0 broken traces). `static`: 145 gated steps, 0 problems.

Would `prepr.sh` have shown it in seconds with its code steps on? For the raw clones, yes: its `throwaway git` step runs the same check, which takes 0.35 s, and that step is skipped under `PREPR_SKIP_CODE`. For the stale recording, not established in seconds: `static` takes 0.1 s, but `prepr.sh` reaches this through the self-test scope precheck in `ci_predict.py`, which traces the step, and recording `hooks-setup` took 438 s. Neither was run at the red head with code steps on.

The job's steps for this diff (a gate file changed, so all of them) were run locally at the clone commit plus the new recording: all exit 0.

## Forward-carry

The six notes of the last review verdict (refs/heads/probe/pre-t-review-r13-loops-end-5, RESULT.md), none blocking. R13-LOOPS-end is a group of the round-13 roster (`origin/handoff/audit-r13-roster`); the carry check reads the newest roster main names, which is round 12, so it refuses that destination until main carries round 13:

- Note 1, no self-test row holds the RENEW line against a full disk. Carry: R13-LOOPS-end
- Note 2, a lone surrogate in `head_ref` or `name` raises past `_say` and the hook's print. Carry: R13-LOOPS-end
- Note 3, a disk still full when the watcher ends the train leaves the reason unwritten. Carry: dismissed: a log on a full disk cannot hold it
- Note 4, removing `flush=True` or the UNWATCHED print stays green. Carry: dismissed: neither lets a loop outlive its lease
- Note 5, no self-test holds the 30 s settle time. Carry: dismissed: a tuning constant, measured by the reviewer
- Note 6, the review was in its fifth round. Carry: dismissed: the orchestrator decides the form of the next round

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
