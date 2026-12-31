Fix review: merge a2d563d0244d7c64c81a17beaae706b260087edb

# review-r13-ci-time-closures

Reviewed at that SHA, base `9fdad610b6`, against main `112bd310b5`. Programs and logs are in `harness/`. All of them are mine; none is the builder's. Nothing ran on GitHub.

## In short

- **The split stage did not end green in any case where the whole one was red.** 20 planted faults, all refused; three heads, same verdict.
- **`tests/entities.py` still sees a changed tree** at all ten places.
- **The gain is real, but its size is uncertain.** My 30 runs: 85.6 to 57.6 minutes in the median (33 %; 95 % of resamples 5 to 41 %). The builder's sample gives 16 %. Eleven of my 30 runs draw one shard, and five runs become 0.6 to 2.1 minutes slower.
- **The join with main, #5043 and `deps/r13-ha-types-3` is clean,** and `tests/entities.py` passes whole on it.

## 1. Can the split end green where the whole was red?

I ran the workflow's own join step on planted artifacts for the real roster of 46 scripts (`harness/join_attack.txt`).

| case | result |
|---|---|
| shard failed, was cancelled, was skipped, or result empty (artifact whole or not) | red |
| shard reports success but uploaded nothing, or an empty folder | red |
| shard of an older commit under the right name | red |
| a script never ran; ran twice; a third artifact | red |
| a recording cut after signing | red |
| drawn as 1 or 3 shards while the plan says 2; list cut to one shard | red |
| scoped artifacts under a full case; scoped case with an empty list | red |
| controls: both shards; scoped; push without a list; `closure-scope` failed and all recorded | green, whole table |

- **A shard rerun alone** replaces its own artifact and is joined with the other's from the first attempt. Both carry the same tree, so this is sound. After three days the kept artifact is gone and the rerun is red.
- **Guards deleted one at a time:** the selftest catches 15 of 16 (`harness/join_mutants.txt`). See note 1 for the other.
- **Which copy grades:** the pull request's own, in the merged tree, as before. `closures` ran the head's `closure.py check` before this change too. A head that weakens the plan or the join could pass itself, exactly as one that weakens `check` can today. `closures-autofix` still uses the base's copy.
- **A fork's pull request:** the new job asks for the same read rights the old one had. The repair job does not run for forks, as before. Read, not run.

## 2. The tree measured once

- **Ten places, one planted dead function before each** (`harness/ten_places.txt`): both sides give the same red checks each time, and no place got an old result. The head measured 3 or 4 times instead of 10. Edits 0 and 11 in the log are controls: no edit falls before a measurement there.
- **Not every place can catch a planted fault, on the base either.** A fault planted before place 1 or 2 turns the check at place 2 red. Place 3 expects a refusal anyway, and places 4 to 10 read script counts only, never the score.
- **Null control:** with the key made blind to file contents, 8 and 5 later places get an old result, and the new check goes red.
- **What the key notices** (`harness/key_inputs.txt`): Python, translations, card, services, manifest, `structure.py`, the score's own code, a new file, a deleted file, the switched-off counters. An edit with the old file time is noticed too.
- **The kept parse of `tests/features.py`:** nine planted cases, same answers as the base, and the tree is unchanged by use (`harness/freeze_same.txt`).
- All 343 files the key opens are in the committed closure of `tests/entities.py`, so the change does not make itself under-scoped.

## 3. Same verdict on three heads of mine

Each head was recorded whole and in two forced shards, then checked (`harness/whole_vs_split.txt`). `tests/entities.py`, `tests/features.py` and `tests/harness_headers.py` were left out for time.

| head | change | whole | split |
|---|---|---|---|
| A, 8 scripts | card edit | clean | clean |
| **B, 4 scripts, under-scoped** | `layout.py` and `open_meteo.py` read a file their closures do not list | red, 3 scripts named | red, the same 3 |
| C, 10 scripts | `services.yaml` edit, and a script that exits 3 | clean, exit 3 recorded | the same |

- **The recorded files are equal in every script but `class_ratchet.py`.** Whole against split, that one differs in 244, 295 and 263 files. Two whole runs of one tree already differ in 250, so it varies without any split.
- The other differences are folder names inside the commands a script started.
- Head B had to be made twice: my first plant opened a path that does not exist.

## 4. The replay

My program reads the first attempt of the 30 newest pull request runs whose `closures` job took over 3 minutes, and times each script from its own log lines (`harness/replay2.txt`).

| case | median, minutes | saving | 95 % of resamples |
|---|---|---|---|
| as built | 85.6 to 57.6 | 32.7 % | 5 to 41 |
| only the once-measured tree | 85.6 to 83.3 | 2.6 % | -1 to 25 |
| only the split | 85.6 to 79.0 | 7.7 % | -1 to 22 |
| `entities.py` saves half as much | 85.6 to 63.4 | 25.9 % | 4 to 34 |

- **The usual pull request:** 19 of 30 draw two shards. `closures` decided the end in 23 of 30; afterwards `coverage` or its followers often do, and that limits the gain.
- **Runner minutes:** +1.0 in the median inside this stage. The builder's 38 fewer also counts `coverage` and `fast`; in a full run I looked at, `tests/entities.py` ran in all three. I did not re-derive the 38.
- **`tests/entities.py`:** 1392 s on the joined tree against 2438 s on the base, started together in this box: 43 % less. The builder measured 46 %.
- **Not measured:** real queueing for the extra jobs. I assumed 1.8 minutes for the join job's start.

## 5. The joins

- `git merge-tree` is clean against main, #5043 (`546a9c4677`) and `deps/r13-ha-types-3` (`bafd9cb66c`), and all three merge together.
- On that joined tree: `tests/entities.py` passes whole (3533 checks). The selftests of closure, prelude, gate and `ci_ratchet`, `no-copies`, `structure.py`, `policy_lint --budgets` and my join faults pass too.
- **Read set tables:** every script of the joined roster has a recording, the plan still draws two shards, and all 344 files the key opens are listed. The tables were not recorded afresh on the joined tree.

## Notes

1. `harness`: `shard-join` refuses an output folder that already holds recordings, and no test covers that line. A fresh runner's folder is always empty, so nothing can go wrong there today. Add one case to `_selftest_shard_join`.
   Carry: R13-OWNER-CI-TIME
2. `harness`: older than this change and the same on main: on a `workflow_dispatch` whose case is `skip`, the fast arm of `closures` stops at `HEAD: unbound variable` (`harness/dispatch_fast_arm.txt`). It fails red, never green. Setting `HEAD=$(git rev-parse HEAD)` in that arm repairs it.
   Carry: R13-OWNER-CI-TIME
3. `ci`: when a shard dies, `closures-autofix` finds no recordings and goes red without a repair. Before, a job that lost one script could still upload the rest. The builder names this; `ci-autofix.md` does not list the case.
   Carry: R13-OWNER-CI-TIME
4. `figure`: the body should give the 15.8 % with its range (4.5 to 31.4 %), because another 30 runs give 33 %.
   Carry: R13-OWNER-CI-TIME
5. `ci`: at the first run on GitHub, look for two shards drawn, the artifacts joined, and one failed shard rerun alone. None of that can be shown here.
   Carry: R13-OWNER-CI-TIME
