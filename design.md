# design-r13-ci-time: CI time down (design 22f390a43c with review 0cb3ee28a0, notes 1 to 9)

Base: main `dfbf802919`. First version `e106dec9ee`, review `ced45b7b4f`. Nothing is built or merged. Programs and logs: `harness/`.

## In short

- **30 % on pull requests is reached, but with no safe margin.** The replayed median falls from 90.7 to **62.1 min (31 %)** after all parts. 28 to 33 % when heads are resampled, 25 to 34 % when whole days are. Measure the median again two weeks after parts 2, 3 and 5 are in use. Without the pin part it is **28 %**, below the goal.
- **On main the median falls 40 %**, from 91.0 to 55.1 min.
- **Slow pull requests gain little:** 6 % at the 80th percentile. One pull-request head saves 22 % in the median, and 9 % of heads end later than today.
- **All four gaps go red now**, each shown by a program that uses the review's own cases.
- **Pins by reached blocks are replaced by something simpler:** stop the script at its first new failure. Reached blocks would save about 4 % of the mutation job today, stopping saves about 29 %.
- **A clear margin needs one more step:** cutting `tests/features.py` as well gives 36 %. Its lanes still fail (loudly), so it is not counted.

## 1. The review's points

| point | rule | shown red by |
|---|---|---|
| 1 lost link | links are recorded while the script runs, joined with those the text shows; see section 2 | `lostlink.sh` |
| 2 early end, rc 0 | each block's receipt carries an end mark and its number of check lines | `shards.py --self-test`, `lostlink.sh` |
| 3 equal titles | a block's name carries its position among equal titles; the closing job compares counts | `shards.py --self-test` |
| 4 old contents not read | a job is red if git failed to fetch any old file, whichever program asked | `oldread.sh` |
| 5 the table | section 4 | `replay2.py` |

- **Point 2, a count that fell.** A missing end mark is red. A lower count in a block the head did not edit can be honest when production changed. So the script then runs whole at that head, and that run decides. Gate step 4 adds the end mark in `tests/harness.py`; this uses the same one.
- **Point 4 is wider than one function.** A search found about 17 places that read a failed `git show` as "no such file". Git's own trace records every failed fetch, so one last step covers them all. With the host silent, the review's raised cap is still not named, but the job is red. With the host answering it is named, and the job is green. `_show` in `tools/policy/budget_raise_gate.py` should also raise when the tree lists the path.
- **The review's notes.** Receipts name the tree. Times that are NaN, text, zero or negative fall back to the committed seconds. The self-test table is recorded again in 1b.

## 2. When a script may be cut

1. **Main records.** On each non-light push, a job outside `gate`'s needs runs each cut script whole. It notes which statement changed which object. Links, times and check counts go to a ref outside the branches. If the ref is missing or malformed, the script runs whole. The same job compares the files each whole script read with those its joined lanes read. A file missing from the lanes is red, and the script runs whole until it is admitted again. `blocks.py` takes over the link rules of `tests/case_select.py`, or that file reads its links from `blocks.py`. Two recorders of the same links do not stay.
2. **A script is admitted** when its blocks give every check line of the whole run, and planted faults turn the same runs red. Admission also plants edits: a table write, a dropped restore, an environment variable, a registration. Whole and lanes must be red on the same checks.
3. **`fast` is never cut by these blocks, on any event.** On pull requests it keeps today's whole scripts and today's section sample; on non-light pushes to main it runs whole scripts. No test verdict is taken from a lane. If it disagrees with the blocks of the same tree, main is red and that script runs whole until it is admitted again.
4. **A head that edits a cut script is still cut.** Unedited statements keep their recorded links. An edited statement, and any statement that writes through an imported module, is linked to every later reader of that module.

Rule 4 carries the goal: 243 of 579 pull-request heads edit one of the two scripts. If those had to run whole, the saving would be 20 % after part 3 and 25 % after part 5.

**Tried, comparing every check line:**

| script | check lines | lanes | longest lane, share of the script | result |
|---|---|---|---|---|
| `tests/entities.py` | 3645 | 4 | 68 % (its one long section) | all found |
| `tests/features_plan.py` | 702 | 4 | 26 % | all found |
| `tests/features_model.py` (failed in the review) | 1204 | 2 | 56 % | all found |
| `tests/features_actuation.py` | 737 | 2 | 57 % | all found |
| `tests/features_surface.py` | 1460 | 2 | 58 % | all found |
| `tests/features_inputs.py` | 405 | 2 | 62 % | all found |
| `tests/features.py` | 6602 | 4 | 26 % planned | **failed, loudly**: 2665 lines missing |

- `entities.py`: eight lines differ only in a measured number. Two checks are red in the whole run and in the lanes alike, because of my runner: it calls `isinstance` while a check counts such calls, and it switches bytecode off.
- `features_plan.py` ran before the last linking rules were added. They only add links, and its longest lane stayed the same.
- **Edited heads:** `features_surface.py` with 75 changed statements and `features_inputs.py` with 29, cut by today's recording. Every check line was found.
- **Planted faults:** 12 on two scripts. Whole and lanes were red on the same 9 and green on the same 3. In one of the nine the whole run crashed before its first check, while the lanes went on and showed five red checks. The two long scripts still owe this step.
- **What can still slip through:** a link through an alias held by a function or by an object with slots, a registry filled by an import, and a link that only a production change creates. `fast` still judges the test.
- **Recording costs** 25 % on `entities.py`, 3 % on `features_plan.py` and double on `features.py`.

## 3. Pins, measured

38 pinned mutants of seven scripts, drawn at random (`harness/logs/pins.txt`):

| way | pins killed | cost of a mutant, share of the script |
|---|---|---|
| only the blocks that reach the line | 27 of 27 (five scripts) | 4 to 38 % |
| script undivided, stopped at its first new FAIL | 37 of 38 (seven scripts) | 5 to 67 % |

- **The one not killed is a stale pin** (`draw_range.py:330`). An ordinary run of `tests/features.py` with that mutant passes all its checks at this base.
- **"New" matters.** `entities.py` prints 73 planted FAIL lines in a clean run. Without that rule, one of its five kills was false.
- **Why not blocks.** `features.py` cannot be cut yet, and the long section of `entities.py` reads production files as text, so it counts as reaching nearly every line. Those two scripts carry most of the time.
- **The rule.** The first new FAIL only ends the run early. It counts as a kill when the failure was counted by the counter that sets the script's exit status, not when a line of text looks new. A script without such a counter runs to its end. A run that ends without a stop is judged by today's `killed()`, unchanged. Proof, besides the 38 pins: a mutant that only moves a number in a planted FAIL line lives, a driver that only refuses (exit 2) lives, and a stale pin is reported.
- **For the whole job** the saving is 29 %, not more, because the job first runs each script clean. This is modelled: 290 heads, with pins drawn from the files each head changed, since job logs could not be read. New mutants without a pin gain less. At half the saving, the pull-request median is 30 % lower.
- **Later:** if the job took its clean run from the measured lanes of the same head, the job would save 81 % and the pull-request median 33 %.

## 4. What it saves

Same heads and data as the first version. Included: two separate passes with two shards each, a closing job for each, the queue of the later shard, and the long section left as it is.

| after part | pull request, median | 80th pct | one head, median | heads later than today | main, median | 80th pct |
|---|---|---|---|---|---|---|
| today | 90.7 | 145.8 | | | 91.0 | 116.6 |
| 1b and 1c (1a removed; it adds nothing) | 83.0 (9 %) | 139.2 (5 %) | 4 % | 0 % | 88.7 (3 %) | 114.2 (2 %) |
| 1d self-tests sharded | 83.0 (9 %) | 139.2 (5 %) | 4 % | 0 % | 72.5 (20 %) | 91.3 (22 %) |
| 2 two shards, whole scripts | 76.4 (16 %) | 146.0 (0 %) | 6 % | 17 % | 64.0 (30 %) | 78.3 (33 %) |
| 3 two scripts cut | 65.2 (28 %) | 139.4 (4 %) | 16 % | 9 % | 55.1 (40 %) | 69.8 (40 %) |
| 5 pins stop at the first FAIL | **62.1 (31 %)** | 137.7 (6 %) | 22 % | 9 % | **55.1 (40 %)** | 69.8 (40 %) |
| not counted: `features.py` cut too | 58.4 (36 %) | 134.5 (8 %) | 28 % | 7 % | 52.4 (42 %) | 66.8 (43 %) |

- **Margin on pull requests:** 28 to 33 % when heads are resampled, 25 to 34 % when whole days are. Measure the median again two weeks after parts 2, 3 and 5 are in use.
- **Part 2 alone makes some heads slower.** Merge it together with part 3.
- **This is a replay, not a CI run.** Queues, closing-job time and 0.8 min saved per checkout are estimates.

## 5. The parts and their order

| part | files | first day after the baseline? |
|---|---|---|
| 5 stop at the first new FAIL | `tests/mutation_table.py` | **yes**, no shared file |
| 1c `graders-head-copy` does not wait | `tests.yml` | **yes**, a few lines; gate step 4 rebases over it or the reverse |
| 1b for `pr-contract.yml`, with the trace check | `pr-contract.yml`, `tools/policy/budget_raise_gate.py`, new `tools/ci/oldread.py` | **yes** |
| 1d program: names, plan, receipts, closing check | `tools/ci/shards.py` | **yes** |
| 3 program: recorder, lanes, admission | new `tools/ci/blocks.py` | **yes**, with the planted faults still owed |
| 1b for the other workflows | `ci.yml`; `governance.yml`; `tests.yml` | no: after gate step 2; gate step 1 and the loops group; gate step 4 |
| 1d in use | `governance.yml`, `tools/ci/selftest_closures.json` | no: after gate step 1 and the loops group |
| 2 and 3 in use, one pull request | `tests.yml`, `tests/derive_closures.sh`, `tools/coverage/coverage_tree.sh`, `tests/closure.py`, `tests/ci_ratchet.py` | no: after gate step 4 (end mark) and the Home Assistant group |
| 3b `tests/features.py` cut. Condition: four lanes give every check line of the whole run, planted faults and planted edits turn the same checks red, and the longest lane is at most 30 % of the script. Until it is merged the goal on pull requests is reached without a margin. | `tools/ci/blocks.py` | no: when its lanes reproduce the whole run |

One fixer should start with 5 and 1c, then the two programs.

**What proves each part**

| part | proof |
|---|---|
| 5 | the 38 pins again, by the job's own program; a clean run of every driver kills nothing |
| 1b | `oldread.sh` red with the host silent, green with it answering; equal verdicts on one green and one red head |
| 1c | a head that breaks `tests/coverage_ratchet.py` still goes red |
| 1d | the review's attacks (`shards.py --self-test`); joined results equal the one-job result |
| 2 and 3 | section 2, rule 2, for both scripts on Linux with the lanes' Python; two shards join to the same files and covered lines as one |

## 6. Dropped

- **Merging the two passes, and dividing `fast` and the arch pair:** as the review advised.
- **Running an edited script whole:** costs 8 points after part 3.
- **Pins by reached blocks:** see section 3. Worth another look once `features.py` is cut.
- **Linking by the text alone, or by the recording alone:** each missed links that the other shows.

## 7. Not measured

- Nothing ran on GitHub. Runs here used Python 3.14 on 4 processors, often under load, so seconds are rough and shares are better.
- The real mix of pinned and new mutants in the mutation job.
- The later pins job (`mutation-pins`) is counted as unchanged.
- Cloud and stand-in CI: no new figures. They can call the same two programs.
- The list of readers of old contents comes from a search and may be incomplete; the trace check does not depend on it.
