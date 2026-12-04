Fix review: merge 0cedc30f6aee6d4edf54d9cd12ae5286208e95b0

bus-nonce: 42d1f4927e53d8a1e02e97bb5f5eb44c
pending-ci: gate

Round 2, a delta review over the reviewed head fc98361a2cdf93624593f2c20233a0ef9cf8702b (fix-review.md step 12). The delta touches only tests/entities.py and tests/mutation_table.py. It has no custom_components/ change, so the scope is not widened.

Note: body-stale: the `## Head` section also names e35398d2e50a47085b21e8e3ed91d22a380e50a8, which is not in this head's history (0cedc30f is the merge of 4243f41f into fc98361a). Paperwork only.

## Findings

none

## Evidence

- Head reviewed: 0cedc30f6aee6d4edf54d9cd12ae5286208e95b0 (ev/HEAD.txt). It is the PR head per the pulls API at review time. The three-dot diff from merge base 60bf20fb touches dev/programme/delivery/4069.md, tests/entities.py and tests/mutation_table.py only. VERSION, the manifest version and the notes heading are untouched.
- Merges with origin/main: `git merge-tree --write-tree origin/main <head>` rc=0 (ev/merge-tree.txt). `git diff <merge-base>...origin/main -- dev/governance/roles/` is empty.
- Previous block resolved. RESULT M3 (`owed = 0.0` in drive_pool, ev/M3.diff): KILLED, rc=1. The only top-level FAIL is the new arm: `budget admission charges the shared runs ... [out=(['LIVES', 'LIVES'], 50)]` (ev/entities_M3.log). The `aN:` FAIL lines in every mutant log are nested self-test null-control output, which the head's run also prints.
- Owed-arm determinism, checked by reading drive_pool. Each worker's first drive waits at the barrier, so the second worker's admit() runs while mutant 0 still owes 24 x 400 s. That gives spread (9600+10000)/2 = 9800 > 7200, so the second mutant is refused. Without the owed term the spread is 5000 and the mutant is admitted. The refused worker helps sweep mutant 0, which releases the barrier. No interleaving reaches the second admission with fewer than 24 owed.
- Previous follow-up 1 (partial_note) resolved. RESULT M5 (`tail = 0`, ev/M5.diff): KILLED, rc=1, by `a run whose mutants all timed out ... and the tails cut` (ev/entities_M5.log).
- Previous follow-up 2 (_drained) resolved. RESULT M6 (`if v in ("SKIP-BUDGET",)`, ev/M6.diff): KILLED, rc=1, `[survivors=[] tail=['x.py:0 CLAMP', 'x.py:1 CLAMP', 'x.py:2 CLAMP']]` (ev/entities_M6.log). survivors.txt and survived.json both read through `_drained`, so the hold-back is consistent for both.
- The body's M1, M2 and M4 kills and its null control (head entities.py over fc98361a's mutation_table.py) were not re-run in this round. Round 1 measured M1, M2 and M4 at fc98361a, and the delta does not touch those lines.
- At the head: `PYTHONPATH=tests/hastub python3 tests/entities.py` rc=0, `ALL 2867 ENTITY CHECKS PASSED` (ev/entities_head.log).
- Body figures re-derived at the head (ev/figures.log): `MODE: SCOPED -- 3 script(s) run, 35 scoped out.`, `ALL 449 checks PASSED`, `ALL 112 HARNESS HEADER CHECKS PASSED`, `STRUCTURE RATCHET PASSED`. All match the body.
- No finder's harness is named. This is a CI hotfix, and its harness is the fixer's unit checks in tests/entities.py.
- CI: `merge_train.py classify` printed `WAIT 0cedc30f6aee6d4edf54d9cd12ae5286208e95b0 pending: gate red: none` from 02:17 to 02:47 UTC (ev/classify.log), with no red. tests / nightly-status is red but is not in `merge_train.py owed-reds` (tests / mutation, tests / typing, validate / validate-hacs), so it is neither answered nor a block. Earlier `gate` runs completed red while this head's required jobs (tests / fast, closures, coverage, arch-score, budget-raise-gate) were still running; classify, which decides, reads no red. Returned with pending-ci after about 30 minutes of polling.
