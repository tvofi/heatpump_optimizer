Design review: revise e106dec9ee973d45130f1377c1eb36107a27108c architecture-unsound

# review-design-r13-ci-time

Reviewed at that SHA against base `dfbf802919`. Programs and logs: `harness/`. Local runs used Python 3.14 on 4 processors.

## In short

- **The direction is right.** Shard the two lanes that repeat the scripts, cut the longest scripts, and let measured times move the blocks.
- **Four safety gaps need closing first.** In each one a check can be lost while everything stays green. Each was reproduced here. The fixes are small.
- **The 31 % on pull requests is about 28 %** once a closing job, its queue and the uncut long section are counted. The 45 % on main is about 40 %.
- **A smaller cut gives the same median on pull requests:** 1a, 1b, 1c, and two shards for each measured lane with the two long scripts cut. Merging the two passes and dividing `fast` add almost no time there.

## Points to revise

**1. The proof for dividing a script cannot see a check that has lost its input.** (RESULT.md 2.2 and "Risk and proof", row 3; `harness/slicerun.py`)

- Small script (`harness/lostlink_gen.py`): section one fills a list through a function whose result is kept, and section two checks that no value in the list is negative.
- The slicer does not see the link. The lane with section two checks an empty list and prints `ok`.
- The comparison reports "missing 0, failing only in a lane 0", so the script would be admitted. With a wrong production value the whole run is red and all three lanes are green. `--wide` does the same.
- The proof is also made once, while scripts change daily. After part 4 no run executes a whole script any more, not even on main, so nothing would notice later.
- Wanted:
  - `fast` on non-light pushes to main keeps running whole scripts, and a disagreement with the blocks is red and makes that script whole again.
  - A script is admitted only after planted faults turn the same checks red in the blocks as in the whole run.
  - Links are recorded at run time for every divided script, not only for `features.py`.
- Carry: r13-ci-time

**2. A block that ends early with rc 0 counts as done.** (2.3 item 6; `harness/divide.py`, `once`)

- The receipt names the block and nothing about its checks. A block that stopped after 1 of 40 checks gives the same receipt as a full one.
- Whole scripts have this gap today: `tests/run.sh` looks for the summary line only when rc is not 0. Cutting creates many more ends that nobody sees.
- Wanted: the receipt carries an end mark and the number of check lines per block. The closing job refuses a missing mark, and a count that fell without an edit to that block. Step 4 of the gate design adds such a mark for whole scripts; use the same one.
- Carry: r13-ci-time

**3. Two sections with the same title are one block to the closing job.** (`harness/divide.py`, `once` compares sets)

- With two equal titles listed and only one run, `once` reports no fault. With both run it reports "ran 2 times", so it would stay red.
- This exists today: `tests/features_model.py` has the title "#4926: an edit of a setting a learner owns counts; ..." twice.
- Wanted: block names carry their position among equal titles, and the closing job compares counts.
- Carry: r13-ci-time

**4. Part 1b can let a raised budget pass the body check.** (2.5 "Checkout"; `pr-contract.yml` is in 1b's list)

- `tools/policy/budget_raise_gate.py:771` (`_show`) returns nothing when `git show` fails, and `file_raises` reads that as "no file before", where a raised cap is no raise.
- Tried in a checkout without old contents whose host does not answer: a cap raised from 14725 to 14775 gives an empty list. With the host answering, the raise is named.
- `budget-raise-gate.yml` is not in 1b's list and keeps the full checkout. The early check in `pr-contract` would go quiet, and the same would happen to the gate itself if the change were extended to it.
- One draft run with equal verdicts, the proof offered, does not show this, because it needs a failed fetch.
- Wanted: a path that the tree lists but whose contents cannot be read is an error. Also list the other readers of old contents in the four workflows.
- Carry: r13-ci-time

**5. The table in section 3 does not simulate what the design says.** (`harness/replay.py`)

- **The merged pass is in no arm.** `onepass` is never used, so `--both` has no effect. The rows for part 2 and later show two lanes sharded separately.
- **"Proven only" cuts what was not tried.** It cuts the long section of `entities.py` (71 % of the script) into 17 pieces. In the trial that section ran whole.
- **The closing job and the later start of the last shard are missing.**
- Wanted: the corrected table, and "below 30 % on pull requests after part 3" said plainly.
- Carry: r13-ci-time

## 1. Safety, tried

**Slicing on more scripts**, 4 lanes, every check line compared by exact text with numbers kept:

| script | whole run, checks | longest lane | result |
|---|---|---|---|
| `tests/features_model.py` | 1204 | - | **failed**: lane 3 stopped with an exception, 504 lines missing (412 with `--wide`) |
| `tests/features_surface.py` | 1460 | 39 of 175 s | all found, same text |
| `tests/features_actuation.py` | 737 | 114 of 259 s | all found, same text |
| `tests/features_inputs.py` | 405 | 41 of 149 s | all found, same text |

- The failure was loud (rc 1), as it should be. With `features.py`, two of the seven scripts tried so far cannot be cut by this method.
- The whole runs shared the machine with each other, so the seconds are rough.

**Planted faults:** ten random one-token faults in production, on `features_surface.py` and `features_inputs.py`. In 6 of 20 pairs the whole run was red, and the lanes were red in the same 6, with the same failing checks. One of the ten faults stops both scripts before their first check and proves little. This is a small sample.

| attack | outcome |
|---|---|
| new check in a new section | runs; the closing job lists blocks from the tree |
| new check before the first section | runs in every lane |
| block with inputs measured too small | read, not tried: today's comparison names it. A block recorded from a slice with a missing link would record too little as well, so this rests on point 1 |
| statement linked to the wrong lane | **silent** (point 1), or loud as in `features_model.py` |
| table empty, all zeros or negative | every block runs once, all in one shard: slow, nothing lost |
| table with NaN or text | the spike stops with an exception. The promised fall back to the committed seconds is not in it |
| lane that never starts | refused by `once`. `tools/ci/gate.py` also reads a skipped or absent job as red |
| lane or block that ends early, rc 0 | **silent** (point 2) |

## 2. The figures

The published table reproduces exactly on the kept data. With the assumptions changed (579 and 87 heads, 2 shards):

| after part 3 | pull request | 80th pct | main |
|---|---|---|---|
| as published | 62.3 (31 %) | 127.6 (12 %) | 50.0 (45 %) |
| long section left whole | 62.8 (31 %) | 128.6 (12 %) | 54.7 (40 %) |
| closing job and queue added | 64.0 (29 %) | 139.2 (5 %) | 51.8 (43 %) |
| all of these, two separate passes | **65.2 (28 %)** | 140.0 (4 %) | **55.1 (40 %)** |
| all of these, one merged pass at 1.08 | 65.2 (28 %) | 141.0 (3 %) | 53.6 (41 %) |

- The closing job is taken as 1.6 min plus the run's median wait. The last shard's delay comes from the waits in the same run. Both are estimates.
- **What one head sees is less than the change of the median.** The median saving per pull-request head is 23 % as published and 15 % with the harder assumptions; 41 % and 34 % of heads save 30 % or more. On main it is 40 % and 38 %.
- **Slow pull requests gain little:** 3 to 5 % at the 80th percentile once queues count. In the harder replay with 3 shards, 13 % of pull-request heads end later than today.
- **Two shards are enough.** 2, 3 and 4 give the same median, because `features.py` stays whole. One shard gives 13 %.

**Fresh runs of 28 to 30 December**, drawn at random (15 drawn, 14 countable):

| | n | seen | as published | harder |
|---|---|---|---|---|
| pull requests, median | 8 | 58.4 | 30.9 | 30.9 |
| main, median | 6 | 113.3 | 66.8 | 73.0 |

The 47 % for these pull requests comes from two full runs. Six of the eight save 6 to 14 % as published, and one would end 22 min later in the harder replay. The sample is too small for a rate. `harness/ten-runs.txt` has every run.

## 3. Rebalancing

- **It works without a person.** Nobody edits a table.
- **After a script grows by ten minutes** (30 made-up scripts, 3 shards), the longest shard is 2150 s against a best of 1760 s for the first two main runs. After the third it is at the best, because the median of five needs three new values.
- **A new ten-minute script** is priced at 240 s in the same example. The longest shard is then 1990 s instead of 1760 s. It runs in every case.
- **Not shown:** the backtest uses the self-test steps, which do not depend on each other. A block's time includes the statements it brings in, and those change with the plan.

## 4. Simplicity

| part | gain in the median, pull request / main | advice |
|---|---|---|
| 1a, 1b, 1c | 9 % / 3 % | keep; 1b after point 4 |
| 1d for the self-tests | 0 / 17 points | keep, for main |
| 2 sharding | 10 / 12 points | keep, two shards |
| 2 merging the passes | none after part 3 | **drop for now.** It saves runner minutes, not time, and joins two instruments |
| 3 cutting two scripts | 12 / 13 points | keep, after points 1 to 3 |
| 4 `fast` and the arch pair | 1 / 4 points | **drop**, for GitHub. It also removes the last whole run |
| 5 pins | 6 points / 0 | keep last; the only part that helps slow pull requests |

- **Simplest cut near 30 %:** 1a, 1b, 1c, then `closures` and `coverage` in two shards each with the two scripts cut. The replay gives 31 % as published and 28 % with the harder assumptions.
- **To pass 30 % with a margin,** add part 5: 37 % and 34 %. The replay assumes that part 5 halves pin time; that is not measured.
- Without cutting any script, parts 1, 2 and 5 give 24 % and 20 %.

## 5. Order and collisions

The order is sound. Point 1 belongs before part 3, point 2 in part 1d.

| other group | files in common | parts |
|---|---|---|
| gate, step 1 (`handoff-wip/r13-gate-1a`) | `governance.yml`, `tools/ci/selftest_closures.json` | 1b, 1d |
| gate, step 2 | `ci.yml` | 1b |
| gate, step 4 | `ci.yml`, `tests.yml`, `tests/run.sh`; also `tests/harness.py`, where the end mark goes | 1b, 1c, 2, 4, 5 |
| loops (`handoff-wip/r13-loops-end`) | `governance.yml` (a new self-test step) | 1b, 1d |
| Home Assistant versions (`handoff-wip/r13-ha-deps-pr2`) | `tests/closure.py`, `tests/entities.py` (897 lines added) | 1a, 2, 3 |
| one closing date | none found | - |

- The note names only `ci.yml` as shared with the gate. Step 4 of that design also names `tests.yml` and `tests/run.sh`.
- A new or removed self-test step makes the self-test table stale, so whichever of 1d, gate step 1 and loops merges later records it again.

## Notes for the fixer

- The table reader must refuse NaN, text and values of zero or less, and then use the committed seconds, as 2.3 item 5 says.
  Carry: r13-ci-time
- The spike's receipt has no field for the tree, though 2.3 item 6 asks for one. Two commits with the same block names look alike to `once`.
  Carry: r13-ci-time
- 24 self-test steps are recorded as reading git's object store. A checkout without old contents changes what they read, so record that table again in 1b.
  Carry: r13-ci-time

## Not checked

- Cloud and stand-in figures (`cloud.py`) were not run again.
- Nothing ran on GitHub. The merged pass, part 5 and the times ref exist only as text or spike.
- The list of readers of old contents comes from a search and may be incomplete.
