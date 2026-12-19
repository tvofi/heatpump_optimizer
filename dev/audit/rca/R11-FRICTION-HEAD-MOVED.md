# R11-FRICTION-HEAD-MOVED: re-verifications after a `merge` verdict (#3961)

This is the round-11 round-end friction analysis (card L8), written by the root-cause seat and
measured at `origin/main` `82fd691f54` on 2026-12-19. Method, windows, cycles and the
kill-criterion read are in `R11-FRICTION-RED-AT-REVIEW.md` section 0. Evidence is in
`dev/audit/rca/r11-friction-families/`. Instruments are frozen.

The family is the `--stats` rework arm, `head-moved (rework)`: a parsable verdict
after a `merge` verdict, at a different head. #3961 carries the owner's
2026-11-29 disposition, "deferred to the round-11 round-end proposal triage ...
Re-measured there". This record is that re-measurement. It follows
`R10-RCA-HEADMOVED.md`.

## 1. The count

Window A: `87 / 147 head-moved (rework)` (`stats-A.txt`). Window B: none (`STATS
ROUNDS ... 0 re-verified a head that moved after a merge`). That is 147
re-verifications over the round, 2.72 per release cycle. From the `merge` verdict to
the re-verification the median gap is 686 min (n 147, `agg.txt`). The gap is not the
cost; it is the time the head waited.

The verdict word of the re-verification: 104 `merge` and 43 blocked
(`rework.txt`).

## 2. What moved the head

`rework_delta.py` classified each first-parent commit between the two heads:

- a merge whose second parent is on `origin/main`;
- another merge;
- a `ci:` or bot commit;
- a `record:` commit;
- anything else.

All 147 heads are in the local object store.

| commits in the delta | pairs | re-verification `merge` | blocked |
|---|---|---|---|
| merges of `main` only | 107 | 78 | 29 |
| merges of `main` and bot commits | 25 | 15 | 10 |
| an own commit or record with the above | 10 | 6 | 4 |
| bot commits only | 2 | 2 | 0 |
| not a descendant (history rewritten) | 3 | 3 | 0 |

142 of the 147 deltas contain a merge of `main`. The 29 blocks after a main-only
move break down as:

- 16 reds: `introduced-red` 4, `ci-red` 4, `tests-red` 2, and one each of
  `test-red`, `required-red`, `inherited-red`, `golden-stale`, `tests-frozen` and
  `test-freeze`;
- 6 conflicts or resolutions: `main-conflict` 2, `merge-resolution` 2,
  `merge-conflict` 1 and `conflict` 1;
- 6 judgement blocks: `mutation-vacuous` 3, `class-open`, `harness` and
  `carry-missing`;
- 1 `head-moved`.

## 3. Cause

**The re-review after a main merge is a detector, and most of what it detects is
red CI.** 27% of main-only moves (29 / 107) were blocked by their re-review. 16 of
those blocks are reds that the merge brought in, which is the registered class
`N-postreview-merge-red` (open, no barrier). The other 78 re-verifications returned
`merge` after a reviewer turn.

**The carry exists and its answer at dispatch time is unknown.**
`orchestrator.md` sections 7 and 11 provide a carry with no reviewer turn
(`app_approve.sh --carry`, `review_carry.py`). Its predicate is a commit range, and
it carries a merge that is git's own automatic merge of its parents, or a branch
patch equal at both heads (L6). Two replays failed:

- **Replayed today** (`carry_replay.sh`): today's `origin/main` contains every
  merged PR, so each range is empty. That replay reads `CARRY` for 141 of 147,
  which is the trap.
- **Replayed with `--main` at the time of each re-verification:** all 147 read
  `FRESH-REVIEW`. The reason is `... on a head that is no branch tip of origin`
  (`carry-replay.txt`, and #3622 `7b687a4819..b0f13c832f` run by hand). The
  predicate requires a live branch tip, and the merged branches are deleted.

Neither replay is evidence. Why the 78 main-only, `merge`-returning moves went to
a reviewer and not to a carry is **not established**.

**File-disjointness, measured (orchestrator.md section 11's clause,
`R10-RCA-HEADMOVED.md` CM-3).** For each main-only move, `rework_overlap.py`
compares the files that each main merge's branch side and main side touched since
their merge base (`rework-overlap.txt`):

- 90 of 107 overlap: 67 `merge`, 23 blocked.
- 17 are disjoint: 11 `merge`, 6 blocked.

The blocks among the disjoint moves are `ci-red` 2, `introduced-red` 2,
`golden-stale` and `mutation-vacuous`.

## 4. Process state

- **(c)**, as in `R9-RCA-1990` and `R10-RCA-HEADMOVED.md`. The rework arm counts
  sanctioned re-verifications. On every active window it reaches far over its
  threshold of 3, and that rule is the owner's open decision (R9-RCA-1990 CM-3).
- **The detection half is not a defect.** The re-review catches
  `N-postreview-merge-red` instances that no local instrument grades. That class
  has no barrier, so the reviewer turn is currently its detector.

## 5. Cost test

The reviewer turn's median is 51.0 min, measured on the round's red-family
dispatches (`R11-FRICTION-RED-AT-REVIEW.md` section 2). That is the basis used,
since rework turns were not timed separately. All rework turns cost 147 × 51.0 min
= 125 h over the round, **139 min per release cycle**.

- **Refused: a carry on file-disjointness.**
  - It reaches 17 of 107 main-only moves.
  - It would skip 11 turns, 9.4 h over the round, or 10 min per cycle.
  - It would pass 6 heads that the review blocked. 4 of them are reds, and 2 of
    those are `introduced-red`, which is a non-required job, so the merge gate
    would not stop them.
- **Proposed: record the carry's answer at every reviewer dispatch, shadow only.**
  - What it does: `bus.sh dispatch` would run `review_carry.py --verdict-only
    <last merge-verdict head> <head>` and append the answer to the dispatch ledger.
    It changes no routing.
  - Benefit: it establishes what section 3 could not. Upper bound: the 78
    main-only turns that returned `merge`, 74 min per cycle, if all would have
    carried.
  - Standing cost: 147 replays took 77 s wall at 6 in parallel, about 3 s each.
    At 28.7 dispatches per cycle that is about 86 s per cycle.
  - Verdict: passes as a measurement. Whether a CARRY answer should then route the
    head to the mechanical turn is triage's question after one week of shadow
    rows.
- **Not proposed: a barrier for `N-postreview-merge-red`.** It is out of this
  family's scope. The 16 reds are priced in `R11-FRICTION-RED-AT-REVIEW.md`
  (CM-1 reaches the in-flight half).

## 6. Countermeasure

- **P-R11-FRICTION-CARRY-SHADOW.** Log `review_carry.py`'s answer per reviewer
  dispatch, on the narrow rung: an existing predicate is read at an existing step.
  It adds no new refusal and makes no routing change.
- **Refusal recorded:** the file-disjointness carry fails the cost test (section 5).

## 7. Not established

- Why the 78 main-only, `merge`-returning re-verifications were dispatched to a
  reviewer. A post-hoc replay cannot answer it (section 3).
- The reviewer time of a delta re-review against a full review. One median
  (51.0 min) is used for both.
