Fix review: blocked 98543848ec10615a066f19bd28ca8196feb7fea5 mutation-vacuous: the fork-path half of the race repair survives its reinstatement, no check drives two concurrent folds with jobs>1

bus-nonce: 431b35704aa170b1a74a69f32541da4d

## Block

The repair is correct at this head, but half of it is untested. In-process (`jobs == 1`), `fold` now passes `ctx` as an argument. With forked workers (`jobs > 1`, the default `fold_jobs()` path every multi-CPU CI host takes), it hands `ctx` over through `Pool(jobs, _fold_worker_init, (ctx,))` (`tools/ci/selftest_scope.py:670`). The body claims both halves keep two concurrent folds apart. The new race arm (`fold: two folds at once over two roots ...`) runs both folds with `jobs=1` only, so it pins only the in-process half. The previous verdict also measured the defect with forked workers (`jobs=4`, 1/20).

Surviving mutant (reviewer's, hand-run against `python3 -I tools/ci/selftest_scope.py --self-test`):
- `fork-parent-global`: put back the reviewed head's shape on the fork path only. That means `globals()["_FOLD_CTX"] = ctx` in `fold`, and `Pool(jobs)` without the initializer, so each worker inherits the parent's module global at fork time. Result: 183 checks, 0 failed (`ev/mutants.txt`).

That this survivor is a real defect is measured with `ev/race_fork.py` (reviewer-built, not the finder's). Two threads fold two git roots at once with `jobs=2`, six 20 000-line traces each, and each result is compared with that root's serial fold, over 40 rounds:
- the mutant: 5/40 concurrent pairs differ from serial (one fold's steps come out with empty `files`, folded against the other root);
- head `98543848`: 0/40 (`ev/race_fork.txt`).

Repair direction (the fixer's call): run the race arm, or a second one, with `jobs>1` too, so that both folds take the fork branch. Show that it fails on the mutant above and passes at the head. The arm's hold sits in the parent's `trace_end`, which forked workers call in the child, so the hold must move. For example, hold the second fold between building `ctx` and creating the pool.

## Findings

- None beyond the block. The previous verdict's finding (module-global `_FOLD_CTX` races in process) is resolved at this head: the reinstatement mutant `M1-global-ctx-inproc` is killed by the new arm (`ev/mutants.txt`). Carry: dismissed: resolved at this head

## Evidence

- Review round: second, a delta over `3ef958909f27dd96fd2c0bb7b29f165a7fb01626`. The delta touches only `tools/ci/selftest_scope.py`. No `custom_components/` path is touched, so the review does not widen, and no kernels or D12 matrix are owed.
- RESULT self-test at head: `selftest_scope self-test: 183 checks, 0 failed`, rc 0 (`ev/selftest_head.txt`). The base figure of 178 was not re-taken.
- RESULT mutants (`ev/mutants.txt`): `M1-global-ctx-inproc` (in-process shared global with reset) is killed by the race arm, 1 failed. `M4-initializer-deleted` (`Pool(jobs)` alone) crashes the self-test with rc 1, which matches the body's M2. `M2-fork-parent-global` survives: 0 failed.
- RESULT vacuous probe: `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0` (`ev/vacuous_probe.txt`).
- merge-tree with origin/main: clean, rc 0 (`LEDGER-MERGE: resolved tests/closures.json`).
- The three-dot diff does not touch VERSION, the manifest or RELEASE_NOTES.
- The PR head read by REST equals `98543848ec10615a066f19bd28ca8196feb7fea5` (`ev/HEAD.txt`).
- CI: `merge_train.py classify 98543848ec10615a066f19bd28ca8196feb7fea5 --pr 4203` printed `WAIT 98543848ec10615a066f19bd28ca8196feb7fea5 pending: gate red: none`, rc 3 (`ev/classify.txt`). The check-runs listing is in `ev/checks.txt`. I did not wait for CI to finish, because this block rests on tests, not on CI. The `nightly-status` red is outside the owed-reds set that `merge_train.py owed-reds` printed.
- Finder's harness: none named. `ev/race_fork.py` is the reviewer's own instrument. The body's census and fold-timing figures were not re-derived, so they are not verified.
