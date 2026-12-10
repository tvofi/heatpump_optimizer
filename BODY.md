The selftest-absorb job (`.github/workflows/selftest-absorb.yml`): main's push runs measured self-test reads `tools/ci/selftest_closures.json` misses, and this pull request commits them -- 13 read(s) added to 10 step(s), absorbed from run(s) 48432464983 by the parent's own `selftest_scope.py absorb`. The diff is that table alone, which is outside code ownership (`.github/CODEOWNERS`, owner ruling 2026-11-29 D1); the job merges it once `selftest_absorb.py`'s automerge guard and `verify` pass at the head (D2).

## Head

`1ff5dc915061e1a0c349db756c37242fa955ee42` (the standing ref's commit on main's tip; its message names the `--at` and `--run` ids the review regenerates)

## Mutation proof

n/a: generated data only -- the one file is `tools/ci/selftest_closures.json`, written by `selftest_scope.py absorb`; there is no code here to mutate.

## Null control

n/a: no quantified claim beyond the review below, whose control is the regeneration it runs.

## Figures

- the review, re-run at the head: `python3 -I tools/audit/seat/selftest_absorb.py verify --repo-dir . --head 1ff5dc915061e1a0c349db756c37242fa955ee42` -- the head changes the table alone, a regeneration at its parent over its runs is byte-identical, and `selftest_scope.py grows` finds no read of the parent's table dropped.

## Red checks

Measured at head `1ff5dc915061e1a0c349db756c37242fa955ee42`, main tip `44bcd608243a2333aecde2f6be61460c67f2bc58` (= the merge base), 2026-12-10, from `gh api repos/tvofi/heatpump_optimizer/actions/runs/48443882163/attempts/{1,2}/jobs` and the `gate` job logs. Run 48443882163 never finished: attempt 1 ended `cancelled` at 01:04:11Z, attempt 2 (re-run by `github-actions[bot]`) ended `cancelled` at 01:21:26Z. No owed job concluded `failure` on a step of its own.

- `gate`: red because its inputs were cancelled. Code run's gate log: `FAIL tests / fast (3.14, 1/4): cancelled (this run)`, likewise 2/4-4/4, `tests / arch-instrument`, `tests / closures` and `governance / env-matrix`; review run 48445451468's gate log: `FAIL tests: no run at this head judged base 'main'`. Nothing in the diff to repair. No cheaper detector exists, because nothing failed. A fresh run of the code workflow at this head clears it.
- `tests / closures`, `tests / arch-instrument`, `governance / env-matrix`, `tests / fast (3.14)`: `cancelled` in both attempts, never `failure`. Same answer as `gate`.
- `tests / nightly-status`: main's known nightly red, outside `merge_train.py owed-reds`. Not repaired here.

## Forward-carry

none

## Friction

- selftest-absorb-verify: cost: `selftest_absorb.py verify --head 1ff5dc915061` could not run from the cloud seat because the agent proxy refused `productionresultssa0.blob.core.windows.net` (HTTP 403), so it printed `VERIFY-REFUSED ... UNREADABLE no selftest-closures artifact in run(s) 48432464983`. It is an environment limit, not a property of the head, and the job's own `verify` in CI is the authority. Carry: dismissed: cloud-seat network policy, not repository state

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none

