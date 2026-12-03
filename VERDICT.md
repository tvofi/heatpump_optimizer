Fix review: blocked fc98361a2cdf93624593f2c20233a0ef9cf8702b mutation-survivor: drive_pool owed term (owed = 0.0) survives tests/entities.py

bus-nonce: 5fb9ef36545ff4d35bbe48a0ab463375

## Block

Round 1. The fix's admission in `drive_pool` (tests/mutation_table.py) charges `overruns(owed, need, workers, ...)`, where `owed` is the outstanding shared work of admitted, undecided mutants: the half of the predicate that keeps a pool from admitting more than the workers can sweep by `--budget-minutes`. Replacing its computation (`owed = sum(cost.get(s, 0.0) for j in granted if verdict[j] is None for s in todo[j])`) with `owed = 0.0` (ev/M3.diff) leaves `PYTHONPATH=tests/hastub python3 tests/entities.py` at rc=0 (ev/entities_M3.log): both budget checks read `ok`. With that mutant, every mutant whose own sweep fits would be admitted regardless of what earlier mutants still owe, so the pool can overrun the budget into the job's 160-minute timeout, the failure #4034's budget exists to prevent, and no check would notice. The new check drives a single-mutant pool (`_mut_pr_run` passes one mutant), so it cannot read `owed`; the R9-F10.12 arms do not separate it either. Owed: a drive_pool arm with several mutants at workers > 1 whose admission turns on the owed term (e.g. a second 25-driver mutant refused while the first is undecided), killing `owed = 0.0`.

## Findings

- Follow-up: `partial_note` counts only `SKIP-TIMED-OUT` and `SKIP-BUDGET`. `drive_pool` now returns `SKIP-BUDGET-TAIL` (before this PR only `drive_pin_pool` could), so a per-PR or sampled run whose only shortfall is a tail cut prints `MUTATION TABLE PASSED` with no `(partial: ...)` suffix; `budget_refusal` still prints each `TAIL CUT` line. Count the tail cut in `partial_note`. Carry: dismissed: owed by this PR's next round, which the block already sends back to the fixer
- Follow-up: `--drain` runs `drive_pool`; `_drained` holds back only `SKIP-BUDGET` anchors, so a `SKIP-BUDGET-TAIL` site, unmeasured to a verdict, now lands in `survivors.txt` for a human verdict instead of going back to the stock. Decide whether a tail cut is held back like `SKIP-BUDGET`. Carry: dismissed: owed by this PR's next round, which the block already sends back to the fixer

## Evidence

- Head reviewed: fc98361a2cdf93624593f2c20233a0ef9cf8702b (ev/HEAD.txt); three-dot diff from merge base 60bf20fb40194468d6edf4f81dba2632449dd37d touches dev/programme/delivery/4069.md, tests/entities.py, tests/mutation_table.py only. VERSION, manifest version and the notes heading are untouched.
- Merges with origin/main: `git merge-tree --write-tree origin/main <head>` rc=0 (ev/merge-tree.txt). No role-contract change on main since the merge base.
- RESULT M1 (PR-named, `overruns(owed, need, 1, ...)`): KILLED, rc=1, pr-lane `(['SKIP-BUDGET'], 0)` (ev/entities_M1.log), as the body states.
- RESULT M2 (PR-named, drop the longest-run floor): KILLED, rc=1, one-run-too-long `(['LIVES'], 1)` (ev/entities_M2.log), as the body states.
- RESULT M3 (reviewer's, `owed = 0.0` in drive_pool): SURVIVED, rc=0 (ev/entities_M3.log). The block.
- RESULT M4 (reviewer's, no `SKIP-BUDGET-TAIL` in `exclusive_tail`): KILLED, rc=1, exclusive arm `(['killed by tests/a.py', 'LIVES', 'LIVES'], [0, 1, 2], 90.0)` (ev/entities_M4.log).
- Null control: the base's tests/mutation_table.py with the head's tests/entities.py fails both budget checks, pr-lane `(['SKIP-BUDGET'], 0)` and exclusive `(..., 'SKIP-BUDGET'], [0, 1], 50.0)`, matching the body (ev/entities_NULL.log).
- At the head both budget checks read `ok` (ev/entities_head.log); that run hit the reviewer's 900 s timeout (rc=124) after they printed, so the head's full entities.py rc is not re-derived here. The mutant runs (timeout 1500 s) completed.
- Soundness of the spread model in drive_pool: owners sweep serially only while the queue is non-empty, and the queue empties (helpers join) exactly when admission closes, so the estimate is optimistic by at most one in-flight run per worker. Accepted.
- No finder's harness is named: this is a CI hotfix, and the body's harness is its new unit check, the fixer's own.
- CI: `merge_train.py classify` printed `WAIT ... pending: gate red: none` from 22:33 to 22:48 UTC (ev/classify.log). The poll was stopped once the review blocked. No red to answer.
- Body figures (scope 3 scripts, doc_claims 449, harness_headers 112, structure PASSED) were not re-derived by this seat. figure_lint resolves all 5 at the head (review packet).
