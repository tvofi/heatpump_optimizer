Fix review: merge a9eca8bb69fcea22e4d3f1f6fced4df83a1069cc
pending-ci: gate

Round 3, a delta review: only the merge of main `0bd38e01a5` into the reviewed head `bc300ffae0`. The previous verdict is at `probe/pre-4887-bc300ffa`; it had no findings, so there was no earlier `Carry:` destination to check.

## What was checked and holds

- **No hand resolution**: `git merge-tree` of the two parents exits 0, and its tree is the head's tree exactly.
- **The branch's change is untouched**: the zero-context changed lines of merge base `a25b8599e5` to `bc300ffae0` and of main to this head are identical (1229 lines each, file headers included). `review_carry.py bc300ffae0 a9eca8bb69` prints `CARRY`.
- **The two files both sides changed**: `tools/ci/selftest_closures.json` matches a three-way merge by key (948 leaves, 0 conflicts, 0 mismatches). In `tests/entities.py` both sides' checks are present and the script passes: all 3292 checks.
- **No budget, version, manifest, release-notes, claim or `custom_components/` file** differs from main, so no budget is raised over either parent.
- **Both sides' agreement entries are still needed** (ev/checks.txt): `agreement_py.py --run` is ok (54 shared grammars, 0 unregistered). Deleting main's stamp-subject entry, or the #4575 `SUMMARY_LINE=.*` entry, gives `unregistered=1` each.
- **Other checks at this head**: `agreement.mjs --self-test` 253 of 253, `shell_hazard.py --check --all`, `selftest_scope.py static` (135 steps, 0 problems), `policy_lint.mjs` (0 errors), `structure.py` and `harness_headers.py` (112 checks) all pass.
- **Self-tests at this head** (ev/selftests.txt): the 13 instruments the body lists, plus `ci_predict.py`, `review_packet.py` and `fold_ledger.py`, which main changed. All pass, `bus.sh` with the note below.
- **Main has moved** to `9e8d9ab5f8`: the head merges with it without a conflict, and agreement, `shell_hazard.py --check --all` and `selftest_scope.py static` pass on that tree.

## Notes

1. Note: flaky-self-test: `bus.sh --self-test` failed one of its 271 checks in the first of four runs at this head, "null control: a dead holder's lock is taken over and released (P354)". The other three runs, and one on main's parent, passed all 271. This pull request changes neither that check nor the lock code it drives. The cause is not established: the failed run did not record which of the check's three conditions was false.
   Carry: dismissed: code untouched here, seen once in four runs and not reproduced

## State and limits

- The pull request's head was still `94646949ab` when I read it; this commit came from `handoff/r12-merge-4887` and had no check runs. The verdict holds for this SHA.
- Not run: the gate, `prepr.sh --self-test`, and the finders' harnesses. The body carries those harness readings from `c2534f72f0`; I did not re-take them. pending-ci: gate

RESULT resolution_lines=0
RESULT branch_changed_lines_moved=0
RESULT closures_mismatches=0
RESULT agreement_unregistered=0
RESULT entry_drop_mutants_killed=2 of 2
RESULT entities_checks_failed=0 of 3292
RESULT bus_selftest_runs_failed=1 of 4
