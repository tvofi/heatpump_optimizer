#3885 L2 step 1 (design/r11-ci-3885-queue 43ff5ae6c1, design review approve at adbd80a468): a stale pin no longer dispatches a fresh full run while a code unit at the head is still running. `Sweep.code_red` read only completed jobs; it now reads every code unit's newest-started job at the head, and a unit whose job is queued or in progress is named `<unit> still running` and leaves the STALE-PIN red to that run's own completion. That completion sweeps (gate-sweep.yml skips no conclusion), and dispatches then unless the code ended red. A cancelled code unit is still left to the dispatch: nothing else re-grades a cancelled unit at a stale pin, and the existing `a code unit cancelled, not failed` null row keeps that.

The other levers are already on main at this base: L1 (ci.yml `concurrency`), L4 (prelude record-branch stand-down), L5 (`refresh` folded into `cancel-superseded`), L7 (`rerun-failed-jobs` in merge_train and cancel_superseded), and W1 and W2 (PR 3935). L6b and W3 are not built (design: L6b is a separate design-review item; W3's cap is carried in PR 3935's body). Leaves #3885 open. Carry: #3885

## Head

`d787d52b0442c54053d4600a59f0f4cb2a4fcb49`, cut from origin/main `3deb75ef5484b98c6538d51ecb619c0946935181` (also its merge base and origin/main's tip at 2026-12-07T06:09:51Z).

## Mutation proof

- Hand revert of the predicate (`if c == "failure" or st in NOT_COMPLETED` back to `if c == "failure"`): `sweep self-test: 152 checks, 4 failed`, the rows `stale pin, #3885 L2: a code unit in_progress at the head with no red is left to its run's completion`, the same for `queued`, `a running code unit is named, a running body unit is not`, and `a code unit red beside a newer attempt still running is left`.
- Base `tools/ci/sweep.py` (3deb75ef54) under this head's self-test: `152 checks, 3 failed` (the three L2 rows; the two L2 null rows pass at both ends).
- The RUNNING mark dropped (`n + RUNNING` to `n`): `152 checks, 3 failed`, the same three L2 rows.
- `python3 tools/audit/seat/mutant_run.py --probe --diff 3deb75ef54...HEAD --mutant '<m>' --cmd 'python3 tools/ci/sweep.py --self-test'`, every mutant its `--list` draws on sweep.py (it draws no LINE_REVERT, the edited lines being restructured):
  - `PROOF tools/ci/sweep.py:353 GUARD_OFF: killed by tools/ci/sweep.py, which the diff changed; green on the head and on an inert edit`
  - `PROOF tools/ci/sweep.py:114 STMT_DEL: killed by tools/ci/sweep.py, which the diff changed; green on the head and on an inert edit`
  - `PROOF tools/ci/sweep.py:313 STMT_DEL: killed by tools/ci/sweep.py, which the diff changed; green on the head and on an inert edit`
  - `PROOF tools/ci/sweep.py:314 STMT_DEL: killed by tools/ci/sweep.py, which the diff changed; green on the head and on an inert edit`
  - `PROOF tools/ci/sweep.py:356 STMT_DEL: killed by tools/ci/sweep.py, which the diff changed; green on the head and on an inert edit`
  - `PROOF tools/ci/sweep.py:357 STMT_DEL: killed by tools/ci/sweep.py, which the diff changed; green on the head and on an inert edit`
- Round-note probe: `python3 vacuous_probe.py --repo . --head HEAD --base 3deb75ef54 --body <body>` (proto/vacuous-probe): `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0`.

## Null control

- Self-test nulls beside each new row: `stale pin, #3885 L2 null: the same unit completed green (its run's completion sweep) takes one dispatch`, and `only a body unit running at the head still takes one dispatch`. The existing `a code unit cancelled, not failed still takes one dispatch` row is unchanged and green.
- The replay below reads the same at base and head on every day, and at dispatch time every duplicate's code units were green (states probe), so no row should move: flat at both ends is the expected reading for this input, not a missed defect.

## Figures

- `python3 tools/ci/sweep.py --self-test`: `sweep self-test: 152 checks, 0 failed` at the head (147 at the base).
- Finder harness `dev/audit/harnesses/ci3885_light.py stalepin DAY` could not attribute here: its `_log` passes `--allow-escape-sequences`, which this container's gh lacks, and job-log reads answer `BlobNotFound` (HTTP 404) from this container; on 2026-11-25 every one of 6 duplicates printed `unattributed`.
- Companion `$SCRATCH/probe/replay.py` (sha1 07af2823263f470805e2b9a9707258df67cb641e): the harness's own `stalepin` replay through each tree's `Sweep.code_red`, with STALE-PIN attribution assumed for every duplicate. `python3 replay.py <tree> 2026-12-02 2026-12-03 2026-12-04 2026-12-05`, base 3deb75ef54 and head identical: duplicates 1/4/2/0, left 0, still dispatched 1/4/2/0 (260, 1592, 422, 0 runner-min).
- Companion `$SCRATCH/probe/states.py` (sha1 4c8081532b221ea025b1f188d9806994a873716a), each code unit's newest-started job at the head as of the dispatch's creation: 47214394469, 47208283271 and 47195915828 read every code unit `success` (19 units each); 46966995181 reads no code unit at all. So the measured duplicates are the needed class (a stale pin over green code), which only verdict reuse could save.
- Measured saving of this lever on 2026-12-02..05: 0 runner-min. The design's 1,214 runner-min was 11-25's, before code_red read fast shards (#3902).
- Gate scope: `python3 tests/closure.py select --diff 3deb75ef54`: `MODE: FULL`, `tools/ci/sweep.py changes the gate itself`.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`.

## Red checks

none

## Forward-carry

- The remaining duplicate verified dispatches (7 on 2026-12-02..05, 2,274 runner-min) all re-grade a head whose code units were green at dispatch time; stopping them needs carry 1's second half, verdict reuse in `gate.py`, a decision-0014 design. dev/programme/carries/carry-3885.json carry 1 already holds that brief. Carry: #3885

## Friction

- harness-gh-flag: stale: `dev/audit/harnesses/ci3885_light.py` `_log` passes `gh api --allow-escape-sequences`, refused by this container's gh (`unknown flag`), so `stalepin` reads every duplicate unattributed. Carry: #3885
- prepr-closures: cost: prepr ran with `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` per the owner's ruling; closures-autofix covers the pull request. Carry: #3885

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
