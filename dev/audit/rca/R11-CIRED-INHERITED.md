# R11-CIRED-INHERITED: reviewers dispatched onto heads whose CI merged a red main

Root-cause seat (`dev/governance/roles/root-cause.md`), round 11. Measured at
`origin/main` `1059c04a8b` on 2026-11-29 between 01:40Z and 02:45Z. Nothing
under `tools/`, `tests/`, `.github/` or the policy set is edited. The one
added file besides this record is the detector, `dev/audit/rca/inherited_red.py`.
Its evidence (the census, the
replay driver, their inputs and outputs) is under `dev/audit/rca/r11-cired-inherited/`.
No issue was written to.

Trigger: `tools/audit/seat/bottleneck_check.py --checkout .` printed
`BOTTLENECK: block-class ci-red 35% (7/20 blocks, 24 h) vs 30%`. Its window is
`merge_throughput.flow_default_until` minus 24 h, and it ends 2026-11-29T01:39:39Z.

Sources. Verdicts come from `merge_throughput._bus_verdicts` over
`review/*` and `archive/review/*`. Dispatch times are the committer times of
the `dispatch/reviewer-rev-<pr>` commits whose `PROMPT.md` names the head and
nonce. Check runs come from
`gh api repos/.../commits/<sha>/check-runs`, and run attempts and their
triggering actors from `actions/runs/<id>/attempts/<n>/jobs`. The commit a run
merged is the job log's `HEAD is now at <m> Merge <head> into <base>` line.

## 1. The seven ci-red blocks

The `dispatched` column is the dispatch whose reviewer returned the verdict.
The `fast 1/4 at dispatch` column is that unit's state at the head when the
reviewer was dispatched.

| PR | head | run merged main | fast 1/4 at dispatch | dispatched | verdict | own or inherited |
|---|---|---|---|---|---|---|
| #3940 | `b9a499e4` | `cb2026c3` (green) | red 08:53:12Z | 09:08:48Z | 09:52:26Z | own: the PR's freeze section on the merge |
| #3945 | `92e3712a` | `a59a1b0d` (red) | red 18:30:26Z | 18:42:15Z | 19:14:08Z | inherited |
| #3949 | `78d4d9d0` | `b0a4ae22` (red) | in flight (20:00:09-20:12:46Z) | 20:03:12Z | 20:57:28Z | inherited |
| #3950 | `02f40172` | `b0a4ae22` (red) | in flight (20:03:57-20:14:29Z) | 20:13:26Z | 20:57:53Z | inherited |
| #3946 | `8cf09735` | `b0a4ae22` | green (21:50:13Z) | 22:13:19Z | 23:08:49Z | not this class: `tests / fast` green, `tests / nightly-status` red; not analysed here |
| #3941 | `bae54350` | `b0a4ae22` (red) | in flight, attempt 2 (01:01:56-01:11:48Z) | 01:10:36Z | 01:25:35Z | inherited |
| #3944 | `df3dbd86` | `a59a1b0d` (red) | in flight, attempt 3 (01:02:02-01:12:18Z) | 01:10:52Z | 01:26:36Z | inherited |

Five of the seven are inherited. Two more turns on the same heads returned a
`merge` verdict that `bus.sh confirm` refused at card C8 once the head
concluded red, so no verdict landed:

- #3941 nonce `2031fd06`, dispatched at 20:05:10Z. Its
  `probe/rev-3941-2031fd06:ev/classify-poll.log` reads
  `WAIT ... pending: gate red: none` for 30 polls, through 20:40:43. Its
  `verdict.md` is `Fix review: merge bae54350...`, committed at 20:41:58Z.
- #3944 nonce `7db88b85`, dispatched at 17:04:18Z. Its `verdict.md` is
  `Fix review: merge df3dbd86...`, committed at 17:39:29Z.

That makes **7 reviewer turns on inherited reds** across one main red
episode.

**The red.** At `bae54350`, job 141178939891 checked out
`e170ac4843 Merge bae54350... into b0a4ae22...`. Its failure is
`FAIL tests/features.py keeps the freeze ... tests/features.py has 105273 lines, above the 104695 tests/features_frozen_budgets.json records`,
in `FAILED python3 tests/entities.py`. The second reviewer's
`probe/rev-3941-267d10e5:ev/merge_and_main.txt` reads `105273` lines against
manifest `104695` at `b0a4ae22`, and `105273` against `105273` at
`origin/main`. So the head alone is clean, and so is its merge with today's
main.

**Main's red episode.** `tests / fast` read as follows on main's push runs:

- `a59a1b0d`: red, fast 1/4 concluded 17:01:31Z.
- `fa284cd4`: red, 19:01:44Z.
- `2749f548`: cancelled.
- `b0a4ae22`: red.
- `66464081`: green, fast 2/2 concluded 22:00:35Z.

The episode lasted 4 h 55 m, from 17:01:31Z to the 21:56:34Z green.

## 2. Candidates tested

- **The C8 gate in `bus.sh dispatch` does not separate inherited reds from
  own reds.** *Holds, and it is wider than that.* The reviewable-head read
  is `merge_train.py classify` (`bus.sh`, "THE REVIEWABLE HEAD (K15 (d)"). It
  judges the head's own check runs, so at every dispatch above it read
  `WAIT ... pending: gate`. Both reviewers' probe logs show that line.
  Nothing in it reads which main the run merged, so an inherited red is
  invisible until it concludes. The only inherited/own split in the tree is
  `merge_train.introduced_at`, which covers `governance / instrument-self-tests`
  alone (`SELFTESTS`).
- **`merge_train owed-reds`.** *Refuted as a cause.* It names which reds a
  body answers, and `tests / fast (3.14)` is in the set. It plays no part in
  dispatch.
- **Prior stale-base work.** `base_fresh` and `P-R11-74` have no occurrence
  in the tree (`git grep -n -e base_fresh -e P-R11-74` prints nothing). The
  stale-base mechanism is already measured in
  `dev/audit/rca/r10-rca-restore-base-skew.md` section 1: "a re-run keeps
  both `GITHUB_SHA` and the payload, so it reproduced the red, and only a
  new event at a moved head refreshes `base.sha`". This record found the same
  shape, below.
- **`P-R11-DISPATCH-UNIT-REDS`** (`dev/audit/rca/r11-tests-red-at-review.md`).
  It is still a proposal and was not landed under the instrument freeze.
  Replayed as stated (a unit concluded red at dispatch), it covers 2 of the 9
  inherited dispatches: #3945, whose unit was red 12 min before dispatch, and
  #3949's 01:15:04Z re-dispatch, whose unit was red 19 s before. The other 7
  had the unit in flight.

## 3. Named cause

**The pull-request run tests the head merged into main as main stood when
the run was created. A re-run keeps that merge commit.** Neither the dispatch
read nor the re-run instrument reads which main the run merged. Two arms
follow from that.

**Arm 1: dispatch during main's red** (#3944 17:04Z, #3945, #3949, #3941
20:05Z, #3950). Each head's run merged `a59a1b0d` or `b0a4ae22` while main was
red on the freeze. Each head's scoped gate selects `tests/entities.py`, so the
red was predictable at dispatch. `classify` read WAIT, and the C8 cheap checks
had concluded.

**Arm 2: re-run of a stale merge after main was fixed** (#3941, #3944,
#3949, #3950 at 01:10-01:15Z). #3946 landed at 01:01:03Z. Between 01:01:51Z
and 01:02:19Z, failed jobs of each head's runs were re-run as new attempts,
with triggering actor `tvofi`:

- run 46181210167 attempt 2
- run 46167927208 attempt 3
- run 46180854614 attempt 3
- run 46181408506 attempt 2

Each re-run checked out the same `Merge <head> into b0a4ae22` (or
`a59a1b0d`) commit. Main had been green on `tests / fast` since 21:56:34Z, but
the re-runs re-tested the red main. The four reviewers dispatched at
01:10-01:15Z found the re-run in flight (WAIT), and it concluded red one to
four minutes later. Two of these reviewers blocked `ci-red`. The other two
(#3949, #3950) blocked on judgement classes, so their turns are not counted
as cost.

Two in-tree instruments POST `rerun-failed-jobs`:

- `tools/audit/seat/ci_rerun.py` (RERUN). Its own scope reads "a runner loss,
  a flake".
- `tools/audit/seat/ci_pause.py`'s resume, which runs "on every train exit".

Neither reads the merged main. The train log that would say which of them
posted these four is not readable from this seat.

The repair that worked moved the head. #3944's `a86080e7` merges
`1059c04a` into `df3dbd86`, and it took `Fix review: merge` at 02:36:02Z,
69 min after the block.

## 4. Process state: (c)

The process existed and was followed. `bus.sh dispatch` ran `classify` at
every dispatch, and the re-run instrument re-ran only required failed jobs.
It did not produce the intended result: no reviewer on an unreviewable head,
and a re-run that clears what it can.

Both units read the head's own check runs, never the main the run merged.
The re-run blind spot was already known when `ci_rerun.py` was written:

- `r10-rca-restore-base-skew.md` measured that a re-run keeps `GITHUB_SHA` on
  2026-11-11.
- `ci_rerun.py` landed on 2026-11-22 (`f20b2af5d1`).

So this is not (d). It is not (b), because no seat skipped a step. A firmer
instruction would change nothing, since every seat obeyed.

## 5. Class reach

**Rule 1: subject census.** `r11-cired-inherited/inh_census.py .` takes every blocked
`(pr, head)` pair on the bus and keeps those whose verdict subject matches
`inherit|main's |from main|main <sha> carries|carries itself|on main too|main is red|red on main`.
It prints 28 of 1046 pairs since 2026-10-07. Dispositioned by reading each
subject:

- **Inherited from a red main:** 8 pairs. #2018 (10-07), #3551 and #3481
  (11-14), and the five in section 1.
- **Ambiguous:** #3882 (11-23). It names "main's #3812" fixtures failing on
  the head.
- **Not inherited:** the other 19. They are conflicts, the head's own checks,
  or main's rules applied to the diff.

The rule sees only landed verdicts whose subject attributes the red, so it is
a lower bound. In the measured episode it missed 2 of the 7 turns, the two
refused merges.

**Rule 2: families.** Every inherited red in section 1 is `tests / fast`. No
other family was red on main's push runs in the episode window except
`gate`. `ac9045c2`'s `gate` was red with `tests / fast` green at 4 of 4, and
a head that merged it took a merge verdict (#3941 `a1fa3889`).

## 6. The detector, shown to detect

`python3 -I dev/audit/rca/inherited_red.py <checkout> <head> [--at ISO]`. It
reads as follows:

1. For each `pull_request` ci.yml run at the head created by `--at`, it takes
   B, the first-parent main commit current at the run's creation.
2. It takes F's state at B as concluded by `--at`, walking ancestors past
   cancelled or unconcluded reads.
3. A red counts only if it is **reproduced**: F is red on a second main commit
   within 10 first-parent commits.
4. For `tests / fast`, the red must also be **reached**. A script red in B's
   logs (`FAILED python3 tests/<x>.py`) must be in the head's scope:
   `tests/closure.py select --files` over the head's diff against its merge
   base with B, plus `tests/run.sh`'s `run_always` scripts.
5. The head's family must not be green at `--at`.

It prints one of:

- `INHERITED <family> base= red-at= tip=<green|red>`, rc 1.
- `CLEAR`, rc 0.
- `UNREAD`, rc 2, never CLEAR.

`tip=green` means a fresh run against today's main repairs the head, and a
re-run does not.

**Fails on the defect.** The replay is
`bash r11-cired-inherited/replay.sh <checkout> r11-cired-inherited/blocked.in`, over
each dispatch above, `--at` the dispatch time (output `blocked.out`).

- #3941 `bae54350` at 20:05:10Z: `INHERITED tests / fast base=b0a4ae22de red-at=b0a4ae22de tip=red`.
- #3941 `bae54350` at 01:10:36Z: the same with `tip=green`.
- #3949 at 20:03:12Z and #3950 at 20:13:26Z: INHERITED `tip=red`.
- #3944, #3949 and #3950 at 01:10-01:15Z: INHERITED `tip=green`.

That is 7 of the 9 inherited dispatches. The 2 missed were made before
main's red had reproduced: #3944 at 17:04:18Z and #3945 at 18:42:15Z. At those
times only `a59a1b0d` was red, and `fa284cd4`'s red concluded at 19:01:44Z.
`P-R11-DISPATCH-UNIT-REDS` catches #3945, so the two proposals together cover
8 of 9.

**Own red and out-of-class reds are not called inherited.** #3940
`b9a499e4` (own red, merged main `cb2026c3` green) and #3946 `8cf09735` both
read CLEAR.

**Passes once fixed.** #3944's repaired head `a86080e7` reads CLEAR at its
02:10:04Z dispatch and again at 02:45Z.

**Null control.** `replay.sh` over `null20.in` (output `null20.out`): the last 20 merge-verdict heads with a readable dispatch,
replayed at their dispatch times from 2026-11-26T12:18Z to 2026-11-28T23:59Z,
read 20 of 20 CLEAR. Six of them were dispatched while main was red.

Each narrowing was shown necessary against that set:

- **Without the scope read**, 6 of 20 fired. #3952 `0f46a254` merged
  `b0a4ae22`, but its scope is `MODE: SCOPED -- 0 script(s) run`.
- **Without reproduction**, 2 of 20 fired: #3845 `3da16553` and #3835
  `724cef08`. Both merged `dbdc71fa`, whose `tests / fast` red was
  `FAILED python3 tests/stress.py`, and its two first-parent neighbours
  `8f22a3b2` and `e91329c2` read success. Both heads were `MODE: FULL`, ran
  `stress.py`, and went green.

**Not green by skipping.** A run older than the history read, an unread
scope, or an unread log never reads CLEAR. Each prints `UNREAD` with rc 2,
or `scope=unread` on an INHERITED line.

**Self-test.** `--self-test` runs 13 checks. Six mutants of the predicate
lines each make it fail with rc 1:

- `reproduced` returns True.
- The scope miss is ignored.
- Main reads ignore `--at`.
- In-flight head units are not counted.
- `family` keeps the matrix suffix.
- An unreadable base is skipped.

## 7. Cost test

The unit is wall-clock per release cycle. A cycle is 1.13 d: 13 `v*` tags
from v10.0.0 (2026-11-15T05:22Z) to v10.1.8 (2026-11-28T19:00Z), 12
intervals.

**Defect.** One reviewer turn on an inherited red averages 33.3 min, the mean
of the 7 dispatch-to-verdict times in section 1:

| PR | dispatch | outcome | minutes |
|---|---|---|---|
| #3945 | 1st | blocked | 31.9 |
| #3949 | 1st | blocked | 54.3 |
| #3950 | 1st | blocked | 44.5 |
| #3941 | 2nd | blocked | 15.0 |
| #3944 | 2nd | blocked | 15.7 |
| #3941 | 1st | merge refused | 36.8 |
| #3944 | 1st | merge refused | 35.2 |

Each turn is also one opus session. The repair starts only at the verdict:
#3944 went from block to merge verdict in 69 min.

**P(recurrence).** Two measurements:

- **Episode rate:** 7 turns in 24 h, about 7.9 per cycle, or 263 min of
  review per cycle.
- **Long-run lower bound:** census rule 1 found 8 inherited blocks in 53 d.
  That is 0.17 per cycle, or 5.7 min per cycle.

**Standing cost.** The overlay took 3.8 s on a CLEAR read and 6.4 s on an
INHERITED read (`time python3 -I dev/audit/rca/inherited_red.py`).

- The dispatch refs carry 84 commits in the 24 h window, two per dispatch,
  so 42 dispatches a day, or 47 per cycle.
- That gives at most 47 × 6.4 s = **5.0 min per cycle**.
- Folded into `bus.sh`'s existing `pending_checks` read of the same
  check-runs endpoint, the overlay's added reads are only the run listing.
  The log and scope reads happen only when the merged main is red on a
  not-green family.
- In the 20-head shadow run it held 0 heads, so measured false-hold latency
  is 0.

**Verdict.**

- **Arm 2 (re-run): build.** The check runs only at a re-run decision.
  Seconds of standing cost against 2 refused turns (30.7 min) and 4 runner
  re-runs that could not pass.
- **Arm 1 (dispatch): build.** 5.0 min per cycle against 263 min at the
  episode rate. At the long-run lower bound it is roughly break-even (5.0
  against 5.7 min per cycle). That lower bound excludes the refused merges
  the census cannot see.

## 8. Countermeasure: proposal P-R11-CIRED-INHERITED

Instruments are frozen, so this is a proposal for round-end instrument
triage, with the overlay above as its executable form.

The rungs, in order:

- **Delete: not possible.** A re-run is the right repair for a runner loss
  or a flake, and the dispatch read is the barrier.
- **Self-repair, for arm 2 (`tip=green`).** Where `ci_rerun.py` or
  `ci_pause.py`'s resume would POST `rerun-failed-jobs` on a run that
  `inherited_red` reads `INHERITED ... tip=green`, they POST nothing and
  print the existing repair: a merge of `origin/main` into the head
  (`tools/audit/seat/remerge_main.sh`, the route #3944's `a86080e7` took).
  `ci_rerun.py --dispatch` is not that repair. A `workflow_dispatch` run
  checks out the branch ref (`ci.yml`, "Restore the programs from the
  base"), not a merge with main.
- **Narrow, for arm 1.** The existing K15 (d) reviewable-head read gains the
  overlay's reading. On `INHERITED ... tip=red`, `bus.sh dispatch` holds the
  dispatch exactly as C8 holds it for a cheap check still running, until the
  predicted unit concludes:
  - green: dispatch;
  - red: the existing `REPAIR-OWED` (rc 5) back to the fixer, naming main's
    red commit.

  On `tip=green` it returns `REPAIR-OWED` with the merge-of-main repair. No
  new refusal is added. An existing hold reads one more input, and the
  merge decision (`required`) is unchanged.

**Brief text (dispatch, relay and merge seats), until it lands:**

> Before `bus.sh dispatch` on a head whose `classify` reads WAIT, and before
> any `rerun-failed-jobs` of a PR run, run
> `python3 -I dev/audit/rca/inherited_red.py . <head>`. On rc 1 with
> `tip=red`, do not dispatch: the head waits for main's fix. On rc 1 with
> `tip=green`, do not re-run: merge `origin/main` into the head
> (`remerge_main.sh`), then dispatch on the new head. On rc 2, read the line,
> because an unread head is never CLEAR.

## 9. Not done

- No instrument, workflow, test or policy file was changed, and no issue was
  filed.
- #3946's `nightly-status`-driven `gate` red is outside this class and not
  analysed.
- The brief's report of a later main red (`governance / policy-docs`, hotfix
  #3957) is not reproduced at `1059c04a`. The latest `governance / policy-docs`
  check run there concluded success at 02:18:32Z.
