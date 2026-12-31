Fix done: a2d563d0244d7c64c81a17beaae706b260087edb

# build-r13-ci-time-2: `closures` handed off alone

Branch: refs/heads/handoff-wip/r13-ci-time-2, on main 9fdad610b6. Body and title: BODY.md, TITLE.txt. `coverage` is built but held; see "The next part".

**Median time to the gate, replayed over the 30 runs: 98.0 to 82.5 minutes (15.8 %).** The owner's 30 % is not reached by this part. With `coverage` split and two scripts cut the replay gives 67.5 (31 %).

## Before it opens

1. **Tick the licence box.** `prepr.sh` refuses the body only for that. It is a certification by whoever submits, so I left it open.
2. **Owner review:** `.github/workflows/tests.yml` and one sentence of `tests/README.md`.
3. **Nothing has run on GitHub.** Look at the first run for: two shards drawn, the artifacts joined, and a re-run of one failed shard.

## Findings that changed the plan

- **`tests/entities.py` measured the same tree ten times**, about 64 seconds each. Fixed here; statement time 1965 to 1069 seconds.
- **So `closures` needs no cut script.** With that fix whole scripts reach the same median as cut ones. The risk named in the brief, a table wrong from pieces of a script, does not arise.
- **More than two shards gain nothing** in any replay: one script is the floor. The program still computes the count, up to four.

## The brief, point by point

| point | state |
|---|---|
| 1 same verdict | Three real heads, equal to the byte except `tests/class_ratchet.py`, which also differs between two whole runs. Rosters of 26, 27 and 8 scripts, without the longest ones. One head clean in CI is under-scoped in this box. Shard dies, is cancelled, returns nothing: red, no table written (`logs/faults.txt`). |
| 2 readers | `closures` keeps its name, check and artifacts. `gate.py`, `ci-autofix.md` unchanged and still true. New: a failed shard leaves `closures-autofix` nothing to repair from. |
| 3 main and nightly | A full push uses the same split; two idle shards of about a minute each. `nightly.yml` has no closures lane, so nothing changed there. |
| 4 runner minutes | 4.5 more per run for start and closing job, about 42 fewer from `tests/entities.py`: 38 fewer in the median. |
| 5 replay | 98.0 to 82.5; quartiles 81.0 and 138.5 to 62.5 and 124.1; 95 % of resamples 4.5 to 31.4 %. Shard times are each run's own per-script seconds packed by the plan, not measured shards. |
| 6 checks | Self-tests of closure, prelude, gate, shards, ci_ratchet; `structure.py`; `policy_lint --budgets`; `tests/entities.py` whole (3501 checks at 88d9919210, green again at the head). `prepr.sh` scoped: only the licence box. |

The full gate was not run here; the diff touches gate files, so the pull request's own run is `full`.

## The next part: `coverage`

- **Built, held** (`next/coverage-patches`, on the first version of this branch, so they need a rebase). Joined figures equal the one-job figures except for `tests/features_cycle.py`, which varies by itself. It plans one shard today, because `tests/entities.py` is recorded as longer than the whole stage divides into; it would only add two jobs.
- **It pays once `tests/features.py` and `tests/features_plan.py` are cut.** `tests/features.py` now runs as four lanes with all 6597 check lines, none missing, the longest 25 % of the script (`next/lane.py`, `next/lane-vs-prototype.diff`). The first prototype lost 2665 lines through four kinds of missed links.
- **Still owed there:** planted faults with the new rules, `tests/features_plan.py` with them, and a decision on the admission step, which accepts input differences seen in one reference run. It could hide a check that passes for another reason.
- **Found on the way:** on a push that reuses the base, the coverage job copies its new data into a subfolder and saves the old data as this commit's. The `cp` behaviour was reproduced locally, not on a real cache entry. The held patches fix it.
  Carry: R13-OWNER-CI-TIME
