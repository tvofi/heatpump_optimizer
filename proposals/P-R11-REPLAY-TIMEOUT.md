# P-R11-REPLAY-TIMEOUT: the PR `tests / replay` job outgrew its 30-minute timeout; size it from the lane's own cost budget and make the lane check its own headroom

Root-cause seat, 2026-11-26. Tooling freeze: tests.yml and tests/replay.py are tracked tooling, so this is a proposal for round-end triage. Nothing is built.

## Defect

The `tests / replay` job (tests.yml, `replay:`, `timeout-minutes: 30`, set by d6459b640d on 2026-10-24) ends `##[error]The operation was canceled.` at 30m15s. Examples: #3863 run 45768881776 (job 139737182303), #3805 run 45769436416 (job 139739429731), #3874 run 45761407168.

## Cause, by measurement

- **PR arm.** All CI `pull_request` runs from 2026-11-22T20:22Z to 2026-11-26T07:07Z: 500 runs, 200 replay jobs.
  - 91 jobs ran to a verdict or to the cap. 35 succeeded (17.3 min min, 24.8 min p50, 29.8 min max), 1 failed, and **55 timed out at 30.1-30.3 min. That is 60%**, across 50 distinct runs.
  - The successes are censored at 30 min, so the true p50 is about 30 min.
- **Nightly `slow` job.** It runs the same command under a 150-min job cap, so it is uncensored. Replay step minutes per night:
  - 10-23..11-02: 0.8-1.3
  - 11-03..11-16: 8.0-18.1 (the owner fixture `owner-2026-10-30-away.json` arrived)
  - 11-17: 34.2, 11-18: 31.8 (both red on cost)
  - 11-19..11-26: 25.3, 16.8, 24.2, 29.7, 24.9, 24.6, 30.0, 29.2
- **What grew is one fixture.** The owner fixture's own replay, as printed by the lane ("16 cycles over 82 entities in N s"):
  - 11-09: 696.8 s; 11-16: 773.1 s
  - 11-19: 1459.0 s; 11-24: 1426.5 s; 11-25: 1738.5 s; 11-26: 1691.5 s
  - Lane wall time on 11-24/25/26: 1476.4, 1798.0 and 1751.8 s. The PR job leaves about 1780 s for its step, because setup takes about 20 s.
- **Not the cause.**
  - The synthetic fixture holds steady at 9-15 s.
  - The set of selected scripts did not change: the lane is one script.
  - No runner-contention signal: `ref_ms` stays at 30-31 ms on every night read.
- **The step that doubled.** #3602 (2c84a85c8c) made the owner install's solve engaged, adding the commit stage to every space solve. Hotfix 4b2cda61ef (2026-11-18) re-derived `COST_BUDGETS` owner `cpu_ratio` 332.8 -> 589.7 for that change, but left `timeout-minutes: 30` unchanged.
  - `COST_ARMS_SKIPPED` still sizes the replay at "about 12 CPU-minutes a replay". It now measures 24-29 min.
- **Log comparison.** The cancelled #3863 log prints its last line at 06:34:59, "the synthetic fixture is what synthesize.py + export.py write". It is then silent until the cancel at 07:04:47, which is the owner fixture's replay; output is buffered to the pipe. A passing nightly prints the owner line, the synthetic line and `replay lane wall time` about 29 min after the same point.

## Effect on the required gate: measured, and narrower than reported

Of the 50 runs with a timed-out replay:

- 13 have `gate` success with replay the only non-success.
- 33 have `gate` failure or cancelled with another product job red.
- 1 has `gate` failure where the only red named is `codeql / Analyze (actions)` (45649176782).
- 3 have no `gate` conclusion yet.

**No gate in the sample went red because of replay.** `tests / replay` is in no `REQUIRED` set (tools/ci/gate.py; prelude.UNITS). What the timeout costs is:
- a red, cancelled check and a `failure` run conclusion, which seats rerun;
- 30 runner-minutes with no verdict;
- while it runs, `judging()` reads the run as busy, because the job's unit prefix `tests` is in UNITS. Other gates at the head defer.

## Process state: (d)

The 30-minute cap was sound on 2026-10-24, when the lane took 1.3 min. The owner fixture's arrival was sized against it: COST_ARMS_SKIPPED skips the doubled arms because "four would overrun the replay job". #3602 then doubled the fixture's per-cycle cost.

The hotfix process for a cost shift did run, and re-derived the cost budget. Neither it nor any check reads the lane's wall time against the job's `timeout-minutes`. The lane prints `replay lane wall time` every night, and nothing compares it with the cap. This is not (b), because no rule required re-sizing the timeout. It is not (c), because the cost-budget re-derivation did what it is for.

## Class reach

The same 80 recent PR runs, each job's max duration against its tests.yml cap:

| job | max | cap | note |
|---|---|---|---|
| replay | 30.3 | 30 | 60% timed out |
| mutation | 160.3 | 160 | 1 of 32 cancelled at the cap |
| arch-instrument | 41.3 | 60 | 69% of cap |
| closures | 59.0 | 100 | |
| fast | 51.4 | 100 | |
| coverage | 43.8 | 90 | |

No tracked check compares any job's measured duration with its cap. merge_train.py:729 uses one named constant in place of the caps.

## Cost test (wall-clock, per occurrence, over a release cycle)

- **Cycle and frequency.** Release cycle: about 2 days (v10.1.1 11-19 .. v10.1.4 11-25: 3 cycles in 6 days). Measured frequency: 55 timeouts in 3.4 days, about 16 a day, so **about 32 per cycle**.
- **cost(defect) per occurrence.** 30 runner-min with no verdict, plus a rerun when a seat reruns. That is another 30 min of wall-clock on the PR, still with a 60% timeout chance, plus about 5 min of seat triage. That makes 30-65 min.
- **Per cycle.** 32 x 30 = 960 runner-min at least, up to 32 x 65 = about 2080 min.
- **cost(countermeasure 1).** 0 s on every run that passes today. A run that would have timed out finishes in 30-38 min and returns a verdict, instead of burning 30 min for none. Nothing is added to the gate's path, because replay is unrequired.
- **cost(countermeasure 2).** Under 1 s on each nightly run: one file read and one comparison.
- **Verdict.** 0-1 s standing is less than 960-2080 min x P = 1.0 (measured: it recurs today). Build it.

## Countermeasure (the rungs in order)

- **Delete** (refused). Dropping the owner fixture from the PR arm removes the only real-install day from the lane the owner scoped "only when relevant" (R10-REPLAY-SCOPED). That is a loss of coverage, and it is the owner's call.
- **Shard** (not proposed). One fixture is about 97% of the time, and its 16 cycles feed one per-fixture cost mean. Splitting them changes the instrument.
- **1. Narrow: raise `replay.timeout-minutes` 30 -> 45 in tests.yml, sized from the lane's own cost budget.**
  - The owner `cpu_ratio` budget is 589.7. The worst observed seconds per unit `cpu_ratio` is 1738.5 / 454.26 = 3.83 s (11-25).
  - So a run still inside its cost budget can take 589.7 x 3.83 = 2258 s (37.6 min), plus about 1 min of setup and the synthetic fixture: 38.6 min.
  - The uncensored observed max is 34.2 min (11-17).
  - 45 min leaves about 16% over the budget-implied max. Correct the "about 12 CPU-minutes" text in COST_ARMS_SKIPPED in the same change.
- **2. (d) self-notice: a check in tests/replay.py `main()`, `lane wall time within the PR job's headroom`.**
  - It reads `replay.timeout-minutes` from tests.yml and goes red when the wall time exceeds 0.8 x that cap minus setup.
  - It runs nightly, where the job cap is 150, so it fires there before the PR arm starts timing out, and it prints the measured seconds and the cap to raise.
  - Shadow figures:
    - At 30 min it fires on every night from 11-17: 1459-1798 s against 0.8 x 1780 = 1424 s.
    - At 45 min it fires on none of the measured nights.
    - Null control: on 11-16 (836 s) it is silent at either cap.
  - The fixer demonstrates it failing at cap 30 and passing at cap 45, both runs in the report.
- **Optional, the mutation job's 160.3/160 hit.** The fixer's call: the same comparison as a tests.yml job-cap entry.

Neither change touches production code, a gate member or a `*_budgets.json`.

## Local workaround, until triage (touches no production code, gate or budget)

Do not rerun a PR whose only non-success apart from known non-required reds is a `tests / replay` cancelled at about 30 min. It is unrequired, and the gate judges without it. Check before a rerun:

```bash
bash -c 'pr=$1; h=$(gh pr view $pr -R tvofi/heatpump_optimizer --json headRefOid -q .headRefOid);
gh api "repos/tvofi/heatpump_optimizer/commits/$h/check-runs?per_page=100" --jq ".check_runs[]|select(.name==\"gate\" or .name==\"tests / replay\")|\"\(.name) \(.conclusion) \(.started_at) \(.completed_at)\""' _ <PR>
```

If `gate` is success and replay is `cancelled` at about 30 min, the replay leaves nothing owed. If the PR's own change needs a replay verdict, run the lane locally in the PR worktree, without a timeout: `PYTHONPATH=tests/hastub python3 tests/replay.py`. The owner fixture's `cpu_ratio` budget is keyed per runner class: off CI it prints its fallback notice, and its cost figure is not CI's. Local wall time on a macOS host was not measured here.

Evidence: /private/tmp/claude-501/-Users-<user>-heatpump-optimizer--claude-worktrees-issue-3885-programme-recovery-b4183d/d79a914f-18cf-4b0f-aaa8-09217682c233/scratchpad/seat-rca-replay/ (dur.txt, nightly_replay.txt, gate_on_to.txt, cancel_3863.log, nightly_*.log).
