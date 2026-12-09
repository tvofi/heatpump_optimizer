Main's `governance / instrument-self-tests` push run at `d6da72aa` (job 148278917780, CI run 48296399123) was cancelled at its 120-minute timeout, four seconds after its last step ended, every step green. The previous push run, `f2a3169d` (job 148262715559), was cancelled at 22 minutes with 27 of its 147 steps done: superseded by the next push, not the same overrun.

Cause: no step regressed. Over main's ci.yml push runs whose job ran every step, the per-step medians sum to 85.5 minutes from 2026-12-06 to `d6da72aa` against 78.9 over 2026-11-25..27, a +6.6-minute drift spread thin (cloud-relay +131 s, corpus-mirror +78 s, the scope mutants +58 s). The wall is dominated by the host: 20 runs finished in 60.8 to 118.4 minutes, with every step moving together (2.0x between `004cfc92` and `d6da72aa`), so a slow host meets the 120-minute cap. The steps run under strace on a push; the 29 steps a PR run (untraced) shares with the `d6da72aa` push took 88 minutes traced against 26 to 36 untraced.

Fix: the drift step's fold (450 to 908 s of those runs, one Python process reading 0.3 to 0.7 GB per trace) now folds trace files in one forked worker per CPU, largest first (`selftest_scope.py` `fold`, `fold_jobs`, `_fold_file`), with the same result as one process; each fold keeps its run context (root, tracked set, git dirs) per call: the in-process branch passes it as an argument and a forked worker receives it once through the `Pool` initializer (`_fold_worker_init`), so two folds at once (precheck's `base_trace` thread beside the head's `trace_steps`) cannot read each other's; and the push timeout moves 120 -> 150, its margin and reason stated beside it in `governance.yml`. Alternatives that lost: sharding the job splits its check name, its `selftest-closures` artifact and the drift check across jobs that the selftest-absorb beat row and the required-check readers key on by name; moving more steps beside the job is unsafe for the next slowest (policy-lint-mutants writes its mutants into `tools/policy/` in the checkout; cloud-relay and verdict-bus carry `kill -0`/poll races in their fixtures), and corpus-mirror alone buys about 8 minutes; a raise alone leaves the fold's serial wall in place.

Cheaper detector for "a job exceeds its timeout budget": none exists for this job. The only duration-against-`timeout-minutes` instrument in the tree is `tests/replay.py`'s `headroom_offenders`, which reads the replay lane alone. A beat row reading main's completed push runs against each job's `timeout-minutes` would have flagged `5e31b97e` (118.4 of 120) and `0dca3ae4` (117.4) on 2026-12-06, three days before the cancel, at the standing cost of one runs listing and one jobs listing per beat.

The trace-rule mutant `an undecorated path resolved against the instrument's own checkout` in `tools/ci/selftest_scope_mutants.sh` searched the line text this diff hoists (`str(root)` -> `root_s`); its search text follows the line, its mutation unchanged.

## Head

`8cd3ea21480dab54784ddbb27296f5399c8bc792`: the review repair of verdict/4203 `06d67d36` (blocked `98543848` mutation-vacuous: the fork-path half of the race repair survived its reinstatement) on top of `98543848ec10615a066f19bd28ca8196feb7fea5`, which merges the authored code head `f66911dc383c1715254d129d5ea564bdd6e0ddb4`. It touches `tools/ci/selftest_scope.py`'s self-test only. `git merge-tree --write-tree origin/main HEAD` is clean, so main is not re-merged.

`f66911dc383c1715254d129d5ea564bdd6e0ddb4`: the review repair of verdict/4203 `cae09fad` (blocked `3ef95890` code-defect: `fold`'s module-global `_FOLD_CTX` raced between two concurrent folds) on top of `3ef95890`, which it keeps.

Review repair: `_fold_file(src, ctx)` takes the context as an argument; `fold` builds `ctx` as a local and passes it in process (`:666`), or to each fork worker once through `Pool(jobs, _fold_worker_init, (ctx,))` (`:670`), where `_FOLD_CTX` (`:606`) is set in the worker alone (`:623`) and read by `_fold_worker` (`:626`); fork hands `initargs` over without pickling, so the worker path keeps the timeout gain. The reviewer's `race.py` at this head: jobs=1 0/20 three times, jobs=4 0/20 twice (at `3ef95890` it measured 1/20 and 2/50, every one the TypeError).

## Mutation proof

The fix's own revert is the in-process branch taken for every job count, which `mutant_run.py --probe` draws as `654 CONST_SWAP` (`if jobs == 2:`): a one-job fold forks and a many-job fold stays in process.

```
PROOF tools/ci/selftest_scope.py:654 CONST_SWAP: killed by tools/ci/selftest_scope.py, which the diff changed; green on the head and on an inert edit
PROOF tools/ci/selftest_scope.py:651 CONST_SWAP: killed by tools/ci/selftest_scope.py, which the diff changed; green on the head and on an inert edit
PROOF tools/ci/selftest_scope.py:622 CMP_BOUND: killed by tools/ci/selftest_scope.py, which the diff changed; green on the head and on an inert edit
PROOF tools/ci/selftest_scope.py:624 CONST_SWAP: killed by tools/ci/selftest_scope.py, which the diff changed; green on the head and on an inert edit
```

The race arm (`:1949`, `fold: two folds at once over two roots each fold their own root, as each does alone`) holds one fold inside its first trace (a `trace_end` stand-in) until a second fold over another git root has run to its end, each of the held fold's three traces reading a file only its own root tracks, and requires both results equal to each fold alone. Hand-run with `python3 -I <mutant> --self-test`:

```
fix reverted (3ef95890's fold/_fold_file, the arm kept)   rc=1  FAIL fold: two folds at once ... (183 checks, 1 failed)
M1 in-process reads a module global set per fold (:666)   rc=1  FAIL fold: two folds at once ... (183 checks, 1 failed)
M2 Pool(jobs) without the initializer (:670)              rc=1  TypeError: fold_trace() missing 5 required positional arguments
M3 the initializer sets _FOLD_CTX = () (:623)             rc=1  TypeError: fold_trace() missing 5 required positional arguments
```

The fork-path half (`8cd3ea21`): the race arm now runs at jobs=1 and at jobs=2 (`:1923` to `:1984`). At jobs=1 the head fold is held in `trace_end`. At jobs=2 it is held between building `ctx` and forking its pool (a `multiprocessing` stand-in whose `Pool` waits), because a forked worker calls `trace_end` in the child, where the parent's hold never runs. The other root now carries three traces, so both folds take the fork branch (`min(2, 3) = 2`). The reviewer's mutant `fork-parent-global`: `globals()["_FOLD_CTX"] = ctx` after `ctx` is built in `fold`, and `Pool(jobs)` without the initializer:

```
fork-parent-global, run 3 times   rc=1  FAIL fold: two forked folds (jobs=2) at once, the first held before its pool forks, each fold their own root, as each does alone (R11-CI-SELFTEST-TIMEOUT race, fork path)
                                        selftest_scope self-test: 185 checks, 1 failed   (3/3)
head 8cd3ea21, run 3 times        rc=0  selftest_scope self-test: 185 checks, 0 failed   (3/3)
```

Command, each run: `python3 -I tools/ci/selftest_scope.py --self-test`, with the mutant applied to the worktree's `tools/ci/selftest_scope.py` and then restored, the restore checked by `git diff --quiet`. Under the mutant the null control `fold: two forked folds (jobs=2) one after another each fold their own root` stays green. So the arm measures the concurrency, not the fork path alone.

M1 survived the arm's first cut, whose held fold read root-independent traces after the hold; the arm now gives each of its traces a root-dependent read, and M1 is killed. These mutants are not added to `selftest_scope_mutants.sh`: M1 edits two sites, and that script runs inside the job whose timeout this PR fixes.

Command: `python3 -I tools/audit/seat/mutant_run.py --probe --diff $(git merge-base origin/main HEAD)...HEAD --mutant 'tools/ci/selftest_scope.py:<line> <OP>' --cmd 'python3 -I tools/ci/selftest_scope.py --self-test'`.

## Unpinned sites

`mutant_run.py --diff ... --cmd 'python3 -I tools/ci/selftest_scope.py --self-test'` over every drawn mutant; each survivor and its disposition:

- `:462`, `:481`, `:562`, `:565`, `:575`, `:576` LINE_REVERT: the hoisting's own revert (`str(root)` per line back from `root_s`, the compiled `_RESUMED` back to `re.match`); equivalent by construction, measured identical on real traces by the harness `fold` mode below.
- `:606` STMT_DEL (`_FOLD_CTX: tuple = ()`): the declaration only; every reader runs in a worker whose initializer assigned it first. Equivalent. (The `finally` reset this list named at `3ef95890` is gone with the repair.)
- `:671` CONST_SWAP (`chunksize=2`): result-identical; the chunk size sets only which worker reads which file (load balance, largest first), a wall-time property the self-test does not time.
- Lines in `self_test` (`:1843` to `:1873`, CONST_SWAP `jobs=4`, STMT_DEL/CALL_DEL of the arms' own setup or `ck` calls): the self-test's own lines, not production.

## Null control

Unmodified tree: `python3 -I tools/ci/selftest_scope.py --self-test` at origin/main prints `selftest_scope self-test: 178 checks, 0 failed`; at the head, 185 checks, 0 failed (the seven new arms: two forked folds (jobs=2) at once, the first held before its pool forks, each fold their own root; two forked folds one after another each fold their own root (the fork arm's null control); two folds at once over two roots each fold their own root; workers fold exactly as one process; one job or no trace folds in process, more fork; `fold_jobs`' parse and its uncountable-CPU fallback; a refusal a worker finds is the one-process refusal, over an EMPTY trace). On real traces the base fold and the head fold print `RESULT fold IDENTICAL`; the harness prints `RESULT fold DIFFER` on any difference of the two folds' JSON.

## Figures

- push runs with every step, 2026-12-06 to `d6da72aa`: finished=20, 60.8 to 118.4 minutes, cancelled=1 (`d6da72aa`, 120.0); drift step 450 to 908 s: `python3 dev/audit/harnesses/r11_selftest_timeout.py 2026-12-06 2026-12-09T12:05:00Z 2026-11-25 2026-11-27`
- same command: per-step median sum 85.5 minutes (20 runs) against 78.9 (12 runs, 2026-11-25..27); grew most: cloud-relay +131 s, corpus-mirror +78 s, scope mutants +58 s.
- fold of three traces recorded under `tools/ci/selftest_step.sh` with SELFTEST_TRACE=1 (verdict-bus, corpus-mirror, ci-predictor; 1.24 GB): base 54.9 s, head 25.3 s at 4 workers, `RESULT fold IDENTICAL`: `python3 dev/audit/harnesses/r11_selftest_timeout.py fold <trace dir> origin/main 4`
- projected slowest push: 120.0 minutes less the fold's saving at 4 workers, bounded by the largest trace; at 2x (not 4x) it is 120.0 - 448/60 = about 113 minutes, under 150 by 37.
- `python3 tests/structure.py`: STRUCTURE RATCHET PASSED.
- `tests/closure.py select`: `MODE: FULL` (the diff touches `tools/ci/selftest_scope.py`, a gate file); left to CI.

## Red checks

none

## Forward-carry

none

## Friction

- seat-identity: contradiction: the fire's setup line pins `git config user.name hpo-fixer`, and the brief's standing terms name `tvofi`; the commit carries `hpo-fixer` and the noreply email both name. Carry: dismissed: pending owner confirmation of the seat identity, no code action owed
- prepr-scoped: cost: prepr run with `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` per the owner ruling; closures-autofix covers the new harness's classification. Carry: dismissed: owner ruling, no action owed

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none


