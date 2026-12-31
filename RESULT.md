Fix done: 12b9456800e8289e0aa52a8afc2672ef95ec4d27

# build-r13-ci-time-3: the program that cuts the scripts, first of two changes

Branch: refs/heads/handoff-wip/r13-ci-time-3, on r13-ci-time-2 joined with main 3080188d92. Main has moved 45 commits since; the merge is clean. Body and title: BODY.md, TITLE.txt.

**This change saves no CI time yet.** It adds the program, proves it on both scripts, and closes the review's notes 1 to 3. Using it in the `coverage` job is the second change; `next/README.md` lists its steps.

**Expected from the second change** (replay, median time to the gate, lanes in `coverage` only):

| sample | after r13-ci-time-2 | with the lanes | saving | 95 % of resamples |
|---|---|---|---|---|
| builder's 30 runs | 80.9 min | 68.1 min | 15.7 % | 0 to 23.5 % |
| reviewer's 30 runs | 55.6 min | 50.6 min | 9.0 % | 0 to 30.1 % |

- That is above the 5 % limit in both, but the ranges start at zero. No run ends later. Runner minutes: 3.1 more, and no change.
- Cutting the scripts in `closures` too gains nothing, so the second change is smaller than planned.
- The starting figures credit `coverage` with the faster `tests/entities.py`, at the factor seen in `closures`. One measurement supports it: 140 seconds under coverage, 75 without.

## Before it opens

1. **Tick the licence box.** `prepr.sh` (scoped, code steps skipped) refuses the body only for that.
2. **Owner review:** `tests.yml`, `governance.yml`, and one sentence in `ci-autofix.md`.
3. **Nothing ran on GitHub,** and the full gate was not run here.

## What was shown

| question | `tests/features_plan.py` | `tests/features.py` |
|---|---|---|
| a check lost or doubled | none of 690 | none of 6597 |
| ten planted faults, red checks whole and in lanes | the same 15, at least one per lane | the same 27, at least one per lane |
| covered lines | 1 lost, 134 more; the lost one is covered by the other script | equal, 47267 |
| lanes in another order | same checks | same checks |
| lane reads what the whole run read | yes, but for two clock values | **no: three leaks** |
| longest of four lanes | 30 % of the script | 26 % |

- **`tests/features.py` is refused by the program, and should be.** In three places a block works with what an unrelated earlier block left behind. The checks pass either way. The clearest: line 44814 switches off the restore of the heat curve, so no later block tests it on a stale plan.
- **The open question of the last part is settled.** Input differences are no longer accepted because one run showed them. They are refused, except clock values shown by a second whole run and nine names listed by hand with reasons. The old rule would have hidden the three leaks.
- **An edited script can still be cut:** a version with 112 other statements gave all 702 checks.
- **29 mutants** of the program, all red. `tests/entities.py` whole: 3501 checks passed at the head.
- **Why not separate files:** each new test file raises a CI budget, and about 4200 mutation pins name these two scripts.

## Also seen

- **One check failed once under load:** `#524`, "a worker that dies mid-reply is a transport fault", in one of five whole runs of `tests/features.py` and in none of 12 runs alone. The program was recording at the time; the twin recording passed.
  Carry: R13-OWNER-CI-TIME
- **The nine names were judged by reading the code,** not by a run that changes them.

## Files

`logs/compare.txt` (whole against lanes), `logs/last.txt` (final recording and join), `logs/leaks.txt`, `logs/mut.txt`, `logs/replay3.txt`; the programs are in `harness/`. The replay reads cached GitHub answers that are not included.
