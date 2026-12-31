A merge train started in the background ran on after the session that started it was gone. It now needs a loop lease to start: an owner, an end time and one line naming the sign of effect, optionally a pinned head. A watcher reads the lease while the train runs and ends the whole process tree when the end time has passed, when the pinned head has moved on origin, or after 60 failed readings in a row. The session hook names lease registrations that are expired or unreadable and stops nothing. The self-test bound in `pr_args.sh` ends a whole session by pid, and the CI self-test job now runs the lease self-test. Silence alone ends no loop.

What a running loop needs after the merge:

- A train already running under the old script has no lease registration. The hook says nothing of it and the watcher does not end it; it runs to the end of its batches.
- A new start needs `--lease FILE`, or `--owner-session`, `--end-time` and `--sign-of-effect`, or the matching `HPO_LOOP_*` variables. `merge_train.py sweep` and `add --auto` supply a 12 h lease for the fields left open.
- `train.sh add` with no live train, and `merge_train.py add` without `--auto`, supply none: that start is refused unless the caller's environment carries `HPO_LOOP_*`. The hand launch written in `tools/policy/platform_antigravity.md` passes none either.
- A long train is renewed in its lease file. After a machine sleep past the end time the owner has 10 minutes awake to renew.

## Head

3614f1660a590afcf6bd12d9b5ffb0045eeb79d3

Two commits on 62196b68ea9f35f3ca89038843bfca6455c3fc3f, three files, no production code: the three self-test clones are built through `throwaway_git_clone`, and the `hooks-setup` read set is recorded again. The delta review read only that difference; its verdict at the head is `merge`.

## Mutation proof

Each applied alone at 62196b68 in a scratch worktree, then `python3 -I tools/audit/seat/hooks/liveness.py --self-test`:

- `_say` without its `except OSError`: rc 1, 46 checks, 2 failed: `watcher: E1: disk full at the end time: the loop is still ended` and `watcher: E2: disk full for one failed reading, then free: the loop is still ended`.
- `watch_lease` without its `os.kill`: rc 1, 46 checks, 10 failed, among them `watcher: the end time ends the loop by SIGTERM, with no grace while awake` and `watcher: an unreachable origin is read again; a moved head ends the loop`.

For the three new clones the delta review mutated what each clone holds and read the same set of red rows at 62196b68 and at the head: `origin_head` answering from a local ref (5 of 46 rows of the lease self-test, and 1 of 46 where only an origin-less clone does so), and four faults of the B1 row of the merge train self-test (1 of 56 each). The unmutated trees are green at both.

## Null control

At main (d04c3bef) neither `tools/audit/seat/train.sh` nor `tools/audit/seat/hooks/liveness.py` contains `check-lease` (`git show d04c3bef:<path> | grep -c check-lease` prints 0 for both): a train starts with no lease and nothing ends it on time. Unmutated at 62196b68 the self-test above reads 46 checks, 0 failed.

## Figures

At the head, the delta review's runs:

- throwaway git check 0 refused, 0 stale: `python3 -I tests/throwaway_git.py --check`
- throwaway git self-test 49 checks, 0 failed: `python3 -I tests/throwaway_git.py --self-test`
- self-test wiring, 0 unwired: `python3 -I tools/ci/selftest_wiring.py --check`
- self-test scope, 145 gated steps, 0 problems: `python3 -I tools/ci/selftest_scope.py static`
- self-test scope self-test 188 checks, 0 failed: `python3 -I tools/ci/selftest_scope.py --self-test`
- lease self-test 46 checks, 0 failed: `python3 -I tools/audit/seat/hooks/liveness.py --self-test`
- merge train self-test 1003 checks, 0 failed: `python3 -I tools/audit/seat/merge_train.py --self-test`

At the head, the builder's runs, not repeated by the review:

- hook setup self-test 82 checks, 0 failed: `python3 -I tools/audit/seat/hooks_setup.py --self-test`
- pre-PR self-check 637 passed, 0 failed: `bash tools/pr/prepr.sh --self-test`

At 62196b68, not taken again at the head:

- scoped gate `MODE: SCOPED -- 4 script(s) run, 41 scoped out`, rc 0: `GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=d04c3bef186f3f4df0bc8d4eead12773a32b869c ./tests/run.sh`
- structure ratchet passed: `python3 tests/structure.py`
- policy budgets rc 0: `node tools/policy/policy_lint.mjs --budgets`
- brief lint rc 0: `node tools/policy/brief_lint.mjs`
- launcher self-test ok: `bash tools/audit/seat/train.sh --self-test`
- argument library self-test 319 checks, 0 failed: `bash tools/audit/seat/pr_args.sh --self-test`

No CI run exists for the head. The builder's `prepr.sh` run was scoped, with the code steps skipped, and could not read code-scanning alerts (HTTP 403). The head is not merged with main past d04c3bef; the review reads no conflict with f0bc7a27.

## Red checks

Both were red on 62196b68.

`instrument-self-tests`: three steps failed. The raw-git check refused three clone sites in this branch's self-tests; the pre-PR self-check's fixtures that run that check then failed (635 passed, 2 failed); and `selftest_scope.py static` read the `hooks-setup` entry as stale. The head's two commits repair all three, and the runs above read them green at the head. Cheaper detectors exist: `python3 -I tests/throwaway_git.py --check` took 0.46 s and `python3 -I tools/ci/selftest_scope.py static` 0.33 s on a 4-core box. `tools/pr/prepr.sh` runs the first only when its code steps are not skipped, and does not run the second, so a scoped run cannot see either. Carry: R13-OWNER-CI-TIME

`nightly-status`: not a required check. It grades main: the scheduled nightly run 52873220992 at dfbf8029 failed in `slow` and had `setup-outcomes` cancelled. This diff changes no nightly lane and no production file. The cause of that run was not investigated here, and the next dispatched or scheduled nightly on main is where it shows. No cheaper detector: the check only reports that run.

## Forward-carry

The six notes of the last review verdict (refs/heads/probe/pre-t-review-r13-loops-end-5, RESULT.md), none blocking. R13-LOOPS-end is a group of the round-13 roster (`origin/handoff/audit-r13-roster`):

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

