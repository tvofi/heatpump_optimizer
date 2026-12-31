Fix review: merge 0edfebe9de8dd5ea08636970ed8f422d0fd0b600

Round 1. Base 9fdad610b6; joined with main 112bd310b5 and with deps/r13-ha-types-3 bafd9cb66c. No blocking point.
Harness: `review_harness.py` and `mutants.py` here are the reviewer's own; the builder's was not used. The CPU and probe figures are read by the reviewer from the job logs of `tests / fast (3.14)`.

## 1. What the limit catches, before and after
13 logged runs since the n-zone engine (`review_harness.txt`). "Refused from" is the growth factor at which the check goes red; growth is applied to the logged CPU figure.

| class | runs | main refuses from | head refuses from |
|---|---|---|---|
| EPYC 9V45 | 1 | 1.88 | 1.88 |
| Xeon 6973P-C, 6975P-C | 2 | 1.50 to 1.55 | 1.73 to 1.76 |
| Xeon 8573C ("not logged" in the body) | 3 | 1.11 to 1.13 | 1.84 to 1.87 |
| EPYC 9V74 | 3 | 0.90 to 1.18 | 1.54 to 1.59 |
| EPYC 7763 | 4 | 0.67 to 0.70 | 1.23 to 1.28 |

| growth | main: not passing | of these already red unchanged | head: not passing | already red unchanged |
|---|---|---|---|---|
| 1 | 6 of 13 | 6 | 0 | 0 |
| 1.25 | 10 | 6 | 2 | 0 |
| 1.5 | 10 | 6 | 4 | 0 |
| 2 | 13 | 6 | 13 | 0 |

- Doubling is still caught on every class.
- Something is lost: at 1.25 and 1.5 times, main went red on the 8573C and on the fast 9V74 run, where the unchanged tree passes. The head passes there.
- At 1.5 times, the runs whose red really tells growth from no growth are 4 on main and 4 on the head, on other classes. At 1.25 times they are 4 and 2. On main six of thirteen runs were red with no growth at all, so a red carried little information.
- The limit's written purpose is about 2.48 times the frontier's cost. The head is tighter than that on every class.
- No other test holds this growth. tests/stress.py counts solver calls and simulation steps of optimizer scenarios and never runs sysid. Its kernel check would see a dearer `simulate_step` (limit 1.80 times), not more fits or more calls in sysid.

## 2. Can the probe be fooled
- Fails, missing, empty, zero, negative, nan, inf, not a number, very small, over 2.5 times the reference, or an interpreter with no reference: the limit stays 240 s. A failing probe also fails its own CI step.
- High but possible (up to 56.0 s): capped at 456 s, under the kernel's 480 s.
- **Busy machine: this one does not fail safe.** The probe reads wall time. On this 4-core box it read 23.357 s quiet and 41.752 s beside six busy loops, so the limit rises from 250 s to 447 s. The frontier costs 186 s here: twice that, 372 s, would pass. The kill at 480 s still holds. Not blocking: in CI the probe is a step of its own before the tests, HPO_PROBE_S is exported only through GITHUB_ENV, and in the logs the probe and the CPU cost move together (the two slow 9V74 runs: 39.0 s with 262.5 s, 38.2 s with 265.7 s).
- Set by a pull request: tests.yml, host_probe.py and ci_ratchet.py are code-owned. Code that an earlier step runs could write GITHUB_ENV, and the most it gains is 456 s. tests/harness_headers.py itself has no owner line, on main as here, so a pull request can already edit the limit directly; this diff opens nothing new.

## 3. The red logs of today
All three are EPYC 7763, and the frontier's cost was the only failing harness-header check in each.

| job | probe s | CPU s | limit at this head | this head says |
|---|---|---|---|---|
| 164010894723 (52971666786, attempt 1) | 41.295 | 350.8 | 442 | pass |
| 164051108675 (52971666786, attempt 2) | 40.899 | 357.5 | 438 | pass |
| 164017963821 (52973856367, attempt 1) | 41.025 | 343.4 | 440 | pass |

The margin on the 7763 is 1.23 to 1.28 times, so a modest real growth brings the red back there first.

## 4. Join, wiring, budgets
- `git merge-tree --write-tree` exits 0 with main 112bd310b5 and with deps/r13-ha-types-3 bafd9cb66c. On the second, the ledger driver merges the tests/harness_headers.py row of tests/closures.json as a set, and both new entries are there.
- Joined with main: entities.py 3498 checks pass (it holds the wiring and closure tables), and structure, class_ratchet, doc_claims, the host_probe self-test and the shard plan's self-test exit 0.
- Joined with deps/r13-ha-types-3: entities.py 3527 checks pass, structure, class_ratchet, doc_claims and the host_probe self-test exit 0, and tests/harness_headers.py passes all 123 checks (frontier 223.9 CPU s beside the other suites, probe 23.357 s). harness_headers.py was not run on the join with main, which leaves the script and its harnesses unchanged.
- Both branches moved while the suites ran. The merge is still clean with main 3080188d92 and with deps/r13-ha-types-3 52fc2a7f85, but the suites were not re-run on those two.
- No budget, claim, golden, version or production file is in the diff. The two closure entries are the two files the script now imports.

## Mutation proof
`mutants.txt`: 10 mutants of the new lines, 9 killed by a named check. The survivor sets the cap to 1.95 instead of 1.9; it stays under the kill bound and is a choice of figure, not a fault. `run_harness` was also driven end to end with a child that really burns CPU: at a slow probe 4.0 s against a 3 s reference limit passes, 5.85 s is refused; at a fast, missing or absurd probe both are refused.

## Notes
Note: robustness: a probe taken on a busy machine widens the limit (section 2). Timing the probe in CPU seconds as well would close it, but changes a unit other tools are recorded in.
Carry: dismissed: not reachable in CI, where the probe runs alone in its own step, and capped under the kill bound.

Note: coverage: no machine-independent count holds the cost of sysid, so growth of 1.25 to 1.5 times is seen by chance of the runner, before and after this change. A count of simulate_step calls in the frontier would see it on every runner.
Carry: dismissed: the gap is on main already and this change does not make it; the count is offered to the orchestrator as a proposal.

Note: figure: the body's row for run 52964032212 (9V45, 22.634 s, 137.4 s, ok) does not match that run's first attempt, which drew an EPYC 9V74 (38.243 s, 265.7 s) and was red on main. So "main refuses 5 of 24" leaves out at least that red. The head passes it. The reviewer did not re-read the 12 older runs.
Carry: dismissed: a figure in the body, which understates the case for the change.

Note: text: the body says "(tests/ is owned)", but tests/harness_headers.py has no CODEOWNERS line, so no owner review is requested by that file.
Carry: dismissed: a sentence of the body, for whoever opens the pull request to correct.

Note: scope: the mutation lane runs no probe step, so it keeps 240 s and a 7763 can still refuse there.
Carry: dismissed: unchanged from main, and the lane was not among the reds this fixes.

Not run here: the whole gate and the mutation table (CI's). The red history of the range was not read in this box.
