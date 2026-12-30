# R13-PLAN-one-date, version 2: one closing range from one tool

Read at `origin/main` dfbf802919299ce411797f86236c64797bddbb83. Version 1: ed4b7e498a. Its review: e5ee314163a4 (`revise`). Predecessor: the derived-done
group (`handoff-wip/r13-derived-done` fef53619c5), which moves `tools/audit/seat/roster_lib.py` and `tools/audit/seat/roster_edit.py`; this group starts after it
merges. No finder harness: the harness is `one_date.py` beside this note. Nothing merges before v12.0.0 is tagged.

**Owning seam.** `tools/plan/replan.py`. It alone computes the range. `tools/audit/seat/plan_page.py` and `tools/release/stamp.py` call it and hold no arithmetic.

## The rule

Two roster states are read: now, and 72 h ago. How often the roster was written in between changes nothing.

- **O**: open batches, neither post-closure nor discharged. **M**: batches open 72 h ago that left the list without being finished (moved behind the closing stamp,
  deferred, absorbed, refused). **X**: batches finished now and not finished 72 h ago.
- **Fall** = O 72 h ago - O now - M. A move out shortens the list and adds nothing to the rate.
- **E**, the simple rule: O / (X / 72).
- **D1** = the longer of O / (fall / 72) and the longest open chain x median hours from first commit to merge x merges per finished batch x (1 + repair rate); plus 3 h
  (`closure_lead_minutes` + `stamp_lead_minutes`). Not shown. It gives D2 and the cause of a change.
- **D2** = now + 1.65 x the hours to D1.

**Shown, always**: "Closes between E and D2, the later date N days later than yesterday because of <cause>. O batches open: <names>." Never one date. A day name; a clock time
only inside the next 24 h. The range is shown all round because nothing in the roster tells the end from the middle (table E): each of the five facts tried has middle points
inside the last days' values in both rounds, and the closeout batch was already started at 35 of 90 and 15 of 87 middle points.

**No date**, with the reason and the next 6 h point:

| reason | when | lifts |
|---|---|---|
| inflow | fall <= 0, a tie included | when the list falls |
| stale | the roster is older than 6 h | at the next write |
| carry | a closed batch has an unmarked carry that was not there 72 h ago; the text gives the count and names the batches | by itself after 72 h, or at once when the carry is marked, `[moved: ...]` to the next round included |
| not checked | an open batch has no `resume.checked` (main SHA and time), or one older than 72 h | when `roster_edit.py` writes it; it clears the mark when it edits the batch's `files` |
| closure audit | top-level `closure_audit` is `open` | when it is `done` |

"Fewer than five batches", "passed twice" and the run term of main's success are gone, and with the last the new key in `tools/plan/durations.json`.

## The interfaces

- `closing_facts(repo, ref, n, at) -> dict`: git only, no network. `closing(facts) -> {range: (E, D2) | None, likely, why, next_attempt}`. `closing_text(now, yesterday)`: the only
  formatter. `plan["closing"]`, and `--closing-date` prints it. Yesterday is the same function on an older commit; no state is stored.
- `stamp.py --round-close N` prints the last range and whether the close fell in it; it refuses nothing on it. `summary.closure` stays the end of the schedule.
- `CLOSING_RULES` holds old and new under a name; both are shown while they differ by more than 12 h, until `CLOSING_REVIEWED` names the new one with its verdict SHA.

**Invariants.** One producer. No end without the other. E is never after D2 (true at every point of three rounds). Same commits, same bytes.

## What the back-test says (`tables.txt`; two rounds are two)

As designed, carry reading as rounds 10 and 11 were written. "Forward" fits the factor on round 10 (1.20) and holds it on round 11: the only test forward in time.

| round | part | points | dated | miss of D1, h | range held, 1.65 (**in sample**) | range held, other round's factor | range width, days |
|---|---|---|---|---|---|---|---|
| 10 | middle | 90 | 15 | 106 | 0.93 | 0.93 (1.62, backward) | 22 |
| 10 | last 5 d | 20 | 3 | 940 | 1.00 | 1.00 (backward) | 68 |
| 11 | middle | 87 | 52 | 119 | 0.75 | **0.56 (forward)** | 12 |
| 11 | last 5 d | 20 | 17 | 21 | 0.88 | 0.88 (forward) | 5 |

- **The forward test fails** in round 11's middle: 0.56 against the 0.70 needed. So the text claims no percentage. Round 12 is the first round no constant has seen: when v12.0.0
  is tagged, run `one_date.py --test` on its points; the text may say "80 %" only if the range held at 0.70 or more there.
- The simple rule alone was too early at every middle point (miss 282 h and 322 h). A date that reads no roster misses by 140 h and 168 h there (table F).
- Round 10's 15 middle points lie on six days (26, 28 to 31 October, 4 November). Its three points in the last five days have a fall near zero, so D2 is weeks too late; only E is of use there.
- Both misses in round 11's last five days closed before E.

**Carry refusal, dates given and range held at 1.65** (table B):

| refuses | r10 middle | r10 last 5 d | r11 middle | r11 last 5 d |
|---|---|---|---|---|
| any unmarked carry (version 1) | 15, 0.93 | 0 | 27, 0.89 | 17, 0.88 |
| not there at the round's first point | 15, 0.93 | 0 | 52, 0.75 | 17, 0.88 |
| **not there 72 h ago (chosen)** | 15, 0.93 | 3, 1.00 | 52, 0.75 | 17, 0.88 |
| not there 24 h ago (the review's) | 21, 0.95 | 9, 0.78 | 52, 0.75 | 17, 0.88 |
| never | 49, 0.80 | 12, 0.75 | 52, 0.75 | 17, 0.88 |

"The start of the count" is read as the start of the 72 h: the round's own start gives the same table but never lifts in round 10's last five days. 24 h gives more dates and was chosen by the
review with all rounds in view; 72 h adds no constant.

**Ablation** (table A, round 11 middle, range held 0.75, miss 119 h): without the chain 0.58, 135 h; without the repair rate 0.69, 126 h; without the 3 h 0.69, 119 h. Moves counted in the
rate: round 10 middle 0.80 and 121 h instead of 0.93 and 106 h, round 11 unchanged. In round 10 the chain and the repair rate change nothing.

**Round 13 reads done differently.** Derived-done makes a merged batch with an unmarked carry read open. In round 11 none was written done, so its tables do not move (table D). In round 10
that reading holds 0.42 in the middle. Under it the carry refusal can fire only for absorbed, refused and deferred batches. Also, a `done` with no commit recorded would stay open for ever: 11 of
round 11's 336, 46 of round 10's 497. Owed by derived-done: `done` refuses without a commit.

**Not tested**: "not checked" and "closure audit" have no record in any round. An end tied to main's changes was measured and rejected (`checked.txt`): main had changed a file of 0.86 of the open
batches within 24 h in round 11 and 0.83 in round 12, and all batches were free of a change on 2 of 40 days. With 72 h, every open batch owes one check in three days.

## Alternatives

- **One date (version 1).** D1 misses by about four to five days in the middle, E by twelve or more. **The later of two parts.** No better in any cell of the review's tables.
- **Switch to the simple rule at the end.** Needs a marker; table E has none. **A simulation of slots and batches.** The measured fall already holds the slots' effect.

## Sibling sites (`git grep -nE 'summary.*closure|expected_arrivals|inflow_groups_per_hour' tools`)

| site | fate |
|---|---|
| `plan_page.py:1470`, tile "projected programme close" | prints `closing_text`; the tile "close without pauses" goes with it |
| `plan_page.py:1406`, closure with pauses | stays on `summary.closure`, reworded "the schedule ends" |
| `plan_page.py:1719`, slots note, parsed by `round_metrics.py:145` | the note gains the range; the parser reads E once decision 0018 is changed (below), `summary.closure` until then |
| `plan_page.py:557`, `:933`, `:1256`; `replan.py:2049`; `sweep_gantt.py`, `gantt_drift.py`, `plan_audit.py` | chart axis, next round's start, schedule comparisons: stay |
| `replan.py:4943` | prints "schedule ends"; the range is a line of its own |
| `replan.py:4964`, `:1750`, `:1971`, `durations.json` `inflow_groups_per_hour` (0.4, set by hand) | go: the measured fall replaces them |

No D12 setup is touched.

## Proposal for decision 0018 (policy: the owner approves it; nothing is changed here)

Row `closure_slip` of the term table, replaced by:

> | `closure_slip` | 2 | days the early end of the shown closing range moved later per day of plan history after the register, read once a day from the days that have a range | days per day; beside it the days with no range and their reasons, round start to closure in days, and the groups deferred out | `thresholds.closure_slip_ceiling`; down | `tools/audit/seat/round_metrics.py report --round`, from `plan["closing"]` |

Row `closure_slip` of the gaming table, replaced by:

> | `closure_slip` | pad the first forecast; defer scope; leave a refusal standing on a bad day | beside: round start to closure, the deferred count, and the days with no range |

Why the early end: over round 11 it slips 0.81 days per day, D1 4.08 and D2 6.52 (table G); the schedule's figure slipped 1.20 on record. The new series is not comparable with rounds 10 to 12, and all exceed the 0.2 ceiling.

## Evidence plan

1. Failing test first, in `replan.py`'s own `--self-test` (run by `.github/workflows/governance.yml`): the 18 cases of `one_date.py --self-test`, the tie, the check's end and the null controls included.
2. The fact reader: the same self-test's fixture, a small roster history in a temporary repository (a move, a finished batch, an old and a new carry, one fix merge; the roster read often and seldom).
3. Harness at both ends: `extract.py` with the production function must give `points.json`, and the rule table A.
4. Null control: without `--closing-date` a plan is byte-identical but for `plan["closing"]` and the removed `expected_arrivals`.
5. Mutation: the ten changes in `mutants.py`, all refused by the self-test. No golden moves; no claim file. `stamp.py` self-test: a plan that cannot be read does not stop the stamp.

**Hot files, serial position.** `replan.py`, `plan_page.py`, `stamp.py`, `roster_lib.py`, `roster_edit.py`: after derived-done, alone in its lane. Part 1: the two markers. Part 2: the range.
Part 3, after the owner's answer: `round_metrics.py` and decision 0018. Owed before the first range: `resume.checked` on every open batch.
