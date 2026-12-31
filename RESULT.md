# design-r13-ci-time: CI time down by 30 to 50 %

Base: main `dfbf802919`. Measured 2026-12-30/31. Nothing here is built or merged. Harnesses and data: `harness/`.

## In short

- **Today** the median pull-request head waits **90.7 min** from push to the end of `gate` (80th percentile 145.8). A push to main waits **91.0** (116.6).
- **It is work, not queueing.** On the path that decides the end, the medians are 3.7 min waiting for a runner, 7.1 set-up and 64.2 work.
- **Two causes carry most of it.** `closures` and `coverage` each run the scripts once more, on one machine, for about 55 min. And the longest scripts cannot be divided today.
- **After part 3** the replay gives **62.3 min on pull requests (31 % less)** and **50.0 on main (45 %)**, counting only the two scripts whose division was tried and held. 50 % on pull requests needs part 5 and more scripts divided.
- **The first two parts alone** give 19 % on pull requests and 32 % on main. That misses the goal on pull requests.

## 1. Baseline

To check the goal at the round's end, run this in a folder of its own with that day's date (`gh` access needed):

```
python3 fetch_runs.py ci.yml 2026-12-30 && python3 fetch_jobs.py && python3 analyse.py --repo <checkout>
```

Counted: attempt 1 of every run whose `gate` ended in success or failure, 2026-12-10 to 12-30. Minutes from GitHub receiving the event to the end of `gate`.

| heads | n | median | 80th pct | deciding path: queue / set-up / work (medians) |
|---|---|---|---|---|
| pull request, all | 579 | 90.7 | 145.8 | 3.7 / 7.1 / 64.2 |
| full | 139 | 97.5 | 154.9 | 1.3 / 7.1 / 70.9 |
| scoped | 264 | 98.7 | 162.1 | 8.6 / 7.3 / 70.0 |
| light | 160 | 58.4 | 110.4 | 2.4 / 6.7 / 36.6 |
| push to main, all | 87 | 91.0 | 116.6 | 0.7 / 4.2 / 83.8 |
| full | 55 | 93.0 | 116.6 | 0.7 / 4.3 / 85.5 |
| light | 32 | 87.0 | 115.0 | 0.7 / 4.0 / 83.3 |

- The scope is worked out from each head's diff with today's `closure.select`, because job logs could not be read here. 16 pull-request heads could not be classed.
- Waiting for another job has no column: the path runs through the job waited for, so that time is counted there.
- The first look's 115 min for main matches the 80th percentile here, not the median.
- **Reruns, apart:** 600 pull-request code runs had a later attempt. From push to the end of the last attempt: 129.7 min median, 251.2 at the 80th percentile.
- **Cancelled, apart:** 666 first attempts of code runs, after 7.3 min in the median and 102.9 at the 80th percentile.

**The last job before the closing jobs**, by share of heads:

| job | pull request | main |
|---|---|---|
| `graders-head-copy` (waits for `coverage`) | 30 % | |
| `closures` | 26 % | |
| `mutation-autofix`, `mutation` | 16 % | |
| `lane-proofs`, `coverage-ratchet` (wait for `coverage`) | 13 % | |
| `instrument-self-tests` | 7 % | 55 % |
| `ci-ratchet` (waits for `closures`, `coverage`) | | 43 % |

**The long scripts**, run side by side here on 4 processors: `tests/features_plan.py` 1996 s, `tests/entities.py` 1888 s (one section, `#558 D6`, is 1341 s of it), `tests/features.py` 1728 s.

**The committed seconds are a poor basis for planning.** `tests/closures_recorded/` says 4065 s for entities and 3183 s for features. `fast` is divided by such numbers, and its longest shard runs 10.1 min longer than the mean of its shards (median; 15.0 at the 80th percentile).

**Work repeated at the same inputs.** A selected script runs in `fast`, in `closures` and in `coverage` at one head. The last two cost 106 of a pull-request run's 305 runner minutes (medians).

**What found something**, as red runs of 579 / runs where it was the only red lane: `fast` 113 / 11, `replay` 107 / 7, `closures` 84 / 13, `mutation` 72 / 8, `coverage-ratchet` 43 / 1, `instrument-self-tests` 33 / 6, `nightly-ha` 31 / 0, `env-matrix` 9 / 0, `typing` 6 / 0, `arch-instrument` 3 / 0, `browser` 1 / 0. The same **per script is not measured**: logs and artifacts are on a host this box may not reach.

### Cloud and stand-in CI

From 2227 claims and 1117 `ciproxy/*` results (`cloud.py`).

| minutes | median | 80th pct |
|---|---|---|
| order to machine, all jobs | 6.0 | 27.8 |
| order to machine, test jobs (69 matched) | about 1 | 2 to 8 |
| claim to last push: gate | 55 | 123 |
| claim to last push: pins | 35 | 88 |
| claim to last push: suite | 29 | 53 |
| claim to last push: stress | 19 | 33 |
| outside any test step (set-up, publishing) | 4.4 | 8.7 |

- **Idle processors.** In 130 of the 132 boxes that report step times, the steps ran one after the other. Boxes that name their size have 4 processors. Whether a step used several by itself was not measured.
- **Lost runs.** 199 of 1117 results (18 %) end INCOMPLETE. 32 repeat a head and part that already ran.

## 2. The design

**A block is the unit of everything.** A block is one test script, or one top-level section of a long script. It has measured inputs and a measured time. GitHub, cloud and stand-in CI list, divide, run and check blocks with the same program.

### 2.1 Which blocks run

`closure.select` stays, fail-closed, with one change. `tools/ci/selftest_closures.json` is data for the self-test job, but it forces every script because it lies under `tools/ci/`. That alone made 40 of the 139 full heads full. Without it, 28 of those 40 select no script. It should be handled as `tests/closures.json` is: a changed entry runs the self-test it belongs to.

### 2.2 Cutting the long scripts

Today's section runner (`tests/case_select.py`) links whole sections. By its table, `features.py` cannot be divided: four lanes would still take 778 of 841 s. Linked **statement by statement**, most of the bond disappears. The trial ran real slices and compared every check line with the whole run (`slicerun.py`):

| script | whole | 4 lanes, longest | check lines | result |
|---|---|---|---|---|
| `tests/entities.py` | 1888 s | 948 s (its one long section) | 3645 | all found, same outcome |
| `tests/features_plan.py` | 1996 s | 425 s | 702 | all found, same outcome |
| `tests/features.py` | 1728 s | - | - | **failed**: lanes stopped or went red |

- `entities.py` failed at first: a module filled by a loader call was not seen as a need. The lane went red, and one more rule repaired it.
- `features.py` patches shared objects and restores them under other names. Reading the source does not show that. It needs the links recorded at run time, statement by statement; until its slices reproduce the whole run, it stays one block.
- That is the general rule: **a script is divided only after its slices have reproduced every check line of the whole run.** A script without that proof runs whole.
- The long section of `entities.py` gets more section titles. That moves no check. By static reading, 8 lanes then take about 246 s.

### 2.3 Dividing by time, by itself

As the owner clarified on 31 December. `divide.py` is a working spike; its 10 self-tests pass.

1. **Every run records each block's seconds**, divided by its machine's speed (`tests/host_probe.py` already runs in these lanes).
2. **One step before the shards** prices each block at the median of its last 5 runs on main. The longest block goes to the least full shard, ties by name. Same input, same plan. A script that grows moves blocks by itself, and nobody edits a table.
3. **A new block** without a time gets the upper quartile of its own script's blocks, and runs.
4. **Noise.** The machine's speed cancels out, and the median ignores a single slow run.
5. **Where the times live.** One file on a ref outside the branches (`refs/ci/block-times`), written by one small job after a main run, using main's own program. No commit on main, no new run. Artifacts will not do, because a cloud box could not read them here. If the ref is missing or malformed, the committed seconds serve.
6. **Exactly once.** Each shard leaves a receipt: shard, count, tree, blocks run. The closing job lists the blocks from the tree itself. It refuses a missing, doubled or unknown block, and a missing shard. The spike names a planted missing block.
7. **The number of shards** follows the total, about one per 15 min of work: 1 to 3 for the measured pass, 2 to 4 for `fast` as today.

**Backtest:** the self-test job's steps over 67 main runs, each divided using only earlier runs. Longest shard against the best possible:

| | 3 shards, median / 90th pct | 4 shards, median / 90th pct |
|---|---|---|
| by the last 5 runs | +5 % / +13 % | +6 % / +18 % |
| a table fixed on the first day | +12 % / +27 % | +19 % / +34 % |

**Cloud and stand-in** call the same step with their own machine count and run blocks side by side on each machine's processors. Nothing is coordinated while running. Because a receipt names finished blocks, a stopped box loses only the unfinished ones.

### 2.4 One measured pass in place of two

Recording and tracing in one run cost 8 % and 3 % over the bare run (`features_inputs.py` 74.5 to 80.1 s, `config_flow_steps.py` 43.6 to 45.1 s). So one sharded pass does both, and two closing jobs named `closures` and `coverage` grade it as now. `stress.py` and the scripts the two lanes call with different arguments (`golden.py`, `env_drift.py`, the arch pair) stay recorded alone.

### 2.5 Waiting

- **Checkout.** `prelude`, `pr-contract` and `gate` run one after another, and each fetches the whole history: 68 s each in the median. Without old file contents the same commit took 14 s here, against 123 s.
- **`graders-head-copy`** waits for all of `coverage`, for a file it reads only when `tests/coverage_ratchet.py` changed. That step moves to `coverage-ratchet`; the rest starts at once.
- **The self-tests** are one serial job, 83 min on main and 32 on a pull request. It already picks its steps from a list of ids, so a shard is a shorter list.
- **Pins.** Only a block that runs the mutated line, or reads the file as text, can kill a mutant. The median production line is reached by blocks holding 0.1 % of the time of `features.py` and 0.3 % of `features_model.py` (means 0.8 % and 2.0 %; `blockcov.py`). The measured pass delivers this map. A line that is not in the map runs every block.

## 3. The parts, in order

Replay over the same heads with 3 shards (`replay.py`); queues are held as they were. Median minutes:

| after part | pull request | main |
|---|---|---|
| today | 90.7 | 91.0 |
| 1 | 83.0 (9 %) | 72.5 (20 %) |
| 2 | 73.7 (19 %) | 62.3 (32 %) |
| 3, the two proven scripts cut | **62.3 (31 %)** | **50.0 (45 %)** |
| 3, `features.py` too | 58.6 (35 %) | 48.9 (46 %) |
| 4, proven scripts only | 61.8 (32 %) | 46.7 (49 %) |
| 4, every script above 3 min cut | 50.7 (44 %) | 34.0 (63 %) |
| 5, proven scripts only | 56.1 (38 %) | 46.7 (49 %) |
| 5, every script above 3 min cut | 41.6 (54 %) | 34.0 (63 %) |

80th percentile, proven scripts only: pull requests 127.6 after part 3 and 112.6 after part 5; main 64.0 after part 3.

| pull request | size | main files | waits for | first day |
|---|---|---|---|---|
| 1a the self-test table forces nothing | S | `tests/closure.py`, `tools/ci/selftest_scope.py` | - | yes |
| 1b checkout without old contents | S | `ci.yml`, `pr-contract.yml`, `governance.yml`, `tests.yml` | - | yes |
| 1c `graders-head-copy` does not wait | S | `tests.yml` | - | yes |
| 1d divide step, receipts, times ref; first user: the self-tests | M | `tools/ci/shards.py`, `governance.yml`, `tools/ci/selftest_scope.py` | - | yes |
| 2 one measured pass, sharded, whole scripts | L | `tests.yml`, `tests/derive_closures.sh`, `tools/coverage/coverage_tree.sh`, `tests/closure.py`, `tests/ci_ratchet.py` | 1d | its comparison of the two passes |
| 3 links by statement; blocks in the measured pass | L | `tests/case_select.py`, `tests/case_closures.json`, `tests/entities.py` (titles only), `tools/ci/shards.py` | 2 | its recorder |
| 4 `fast` and the arch pair on the same division; cloud and stand-in call it | M | `tests/run.sh`, `tests.yml`, `tests/arch_score.py` | 3 | no |
| 5 pins and mutation by reached blocks | L | `tests/mutation_table.py`, `tests.yml` | 3 | no |

The new gate also changes `gate.py`, `prelude.py` and `ci.yml`. Of these parts only 1b touches one of them (`ci.yml`); whichever merges second rebases.

### Risk and proof

| part | what could go wrong | what proves it |
|---|---|---|
| 1a | a table change hides a self-test | a planted wrong entry: its self-test runs, no other script does |
| 1b | a program needs an old file and cannot fetch it | one draft run of all touched jobs, same verdicts at a green and a red head |
| 1c | the head's own ratchet copy no longer runs | a head that breaks `coverage_ratchet.py` still goes red |
| 1d | a step never runs | planted missing block, doubled block, lost shard; the joined read-set check equals the one-job result |
| 2 | tracing changes what is recorded, or the reverse | at one tree, for every script: same files and same covered lines as the two lanes |
| 3 | a block passes alone but not in order, or the reverse | every check line of the whole run found with the same outcome, on 3 trees |
| 3, 4 | a scoped run misses what the full run finds | faults planted across the tree: the scoped run finds all the full run finds; null control without faults |
| 5 | a mutant is wrongly called a survivor | the ledger's pins measured both ways; a survivor is confirmed by every block before it is reported |

Nothing is dropped: same scripts, same checks, same thresholds. The section sample `fast` uses on pull requests stays as it is. Non-light pushes to main and releases keep the full set. `gate` keeps its name.

**Fit to the new gate.** Its record has one row per script and uses GitHub's check names. The closing jobs keep the names `closures` and `coverage`. Its present design does not say how rows from several machines are joined. If a stand-in run is to be divided over machines, that must be added there; the receipt of 2.3 is made for it.

**Texts that would change:** `CLAUDE.md` rule 1 (what forces a full run); `dev/governance/rules/gate-scoping.md` and `ci-autofix.md` with their generated copies; `tests/README.md` (the `closures` job); `dev/programme/HANDOVER.md` (CI section). `script_runs_per_push` in `tests/ci_budgets.json` goes down. This list comes from a search for job names and may miss a text that describes them in other words.

## 4. How sure this is

- **30 % on pull requests: reachable with part 3, with one point to spare.** Cutting `features.py` as well adds four. The replay holds queues fixed, so the real figure can be lower.
- **50 % on pull requests: possible, not promised.** It needs part 5 and every long script divided. The replay **assumes** that part 5 halves pin and mutation time; the reach figures suggest more, but come from two scripts.
- **50 % on main: close after part 4** (49 %) with the proven scripts, beyond it with more.
- **The slowest fifth of pull requests gains 12 % after part 3**, because pins decide it. Part 5 brings 23 %.
- **Runners.** In the runs read here 9 slots were busy in the median, 27 at the 95th percentile and 40 at the peak. That is a lower bound. The merged pass should free up to about 50 runner minutes a run; each added shard costs about 2 to 3 min of set-up.

## 5. Advised against

- **Carrying results from the last head of the same pull request, per script.** Over 276 pairs of heads, 91 % of the work would run again.
- **Sharding whole scripts only.** 14 % on pull requests, however many shards.
- **More than three shards for the measured pass.** The fourth gains under a minute in the median.
- **Dividing by today's section table.** More machines, and almost nothing saved on `features.py`.
- **Splitting the long scripts into many files now.** Pins name scripts and open branches edit them; blocks give the same without the move.
- **A list that machines draw from while running.** Ruled out by the owner's clarification.
- **A smaller sample in `fast`.** That changes what is checked.

## 6. Not measured

- Red results per script, and per-script times on GitHub.
- The planted-fault trial: it needs part 3.
- The measured pass on the lanes' Python 3.13 and pinned coverage version (measured here on 3.14, coverage 7.18.1).
- `carry_replay.py` needs `rows.json` from a fresh `analyse.py`; the published copy leaves out branch names and commit messages.
