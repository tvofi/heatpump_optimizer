# R11-FRICTION-RED-AT-REVIEW: reviewers return a red check as a block (#3922, #3656, #3637)

Round-11 round-end friction analysis (loop card L8: machinery friction is analysed
once per family at round end). Root-cause seat (`dev/governance/roles/root-cause.md`),
measured at `origin/main` `82fd691f54` on 2026-12-19. It changes no file under
`tools/`, `tests/`, `.github/` or the policy set. The instrument freeze is in force,
so each countermeasure below is a proposal for the round-end triage. Nothing is built.

Family: the three verdict keys `tests-red` (#3922), `ci-red` (#3656) and
`introduced-red` (#3637), plus nine rarer spellings of the same block (section 1).
In each, a fix reviewer returns `blocked` because a check at the head is red.

## 0. Method and windows (shared by the six R11-FRICTION records)

- **Instrument.** `node tools/policy/policy_lint.mjs --stats --since <tag>`, with
  `--window-cache`. The cache's per-PR reads come from `fetch_cache.py`, which calls
  the same three endpoints as `fetchWindow`, in parallel.
- **Window A** is `v10.0.0..3a8d14d2e8` (`v10.4.10^1`): 565 merged PRs, 42 release
  cycles, 29.7 days. A window that contains the `v10.4.10` stamp commit cannot be
  measured at `82fd691f54`. The stamp's subject names `#4291`, the enumeration
  refuses with `merge commit 62a4f29 names #4291 ... differs`, and every
  `--since` before `v10.4.10` prints no histogram (`stats-v10.4.5`). Window A was
  therefore measured in a clone whose `origin/main` was set to `v10.4.10^1`.
- **Window B** is `v10.4.10..82fd691f54`: 54 merged PRs, 12 release cycles, 4.5 days.
- **Release cycle.** Round 11 spans 54 cycles from `v10.0.0` to `v10.4.22`, with a
  mean of 15.2 h. "Per cycle" below is the round total divided by 54.
- **Evidence** is under `dev/audit/rca/r11-friction-families/`:
  - `stats-A.txt` and `stats-B.txt`: the instrument's outputs.
  - `perpr-A.tsv` and `perpr-B.tsv` (from `analyze.mjs`): each merged PR's parsable
    verdicts with time, word and head, and its friction keys as `statsHistogram`
    keys them.
  - `agg.txt` (from `aggregate.py`): per-word counts split at 2026-12-03.
  - `red-timing.txt` (from `red_timing.py`): dispatch time against check runs.
  - `head-kind.txt` (from `head_kind.py`): what made each blocked head.
- **Kill criterion (L7).** At `82fd691f54`,
  `python3 tools/audit/seat/loop_ledger.py --dir dev/programme/rosters` reads round
  11 as `loop unread (4 of 4 owing groups unrecorded ...)` and
  `hotfix share 9 of 109 merged (8%)`, with weeks `unread`. An unread week counts
  for neither arm, so the criterion is not met and countermeasures may be proposed
  (`loop_ledger_dir.txt`). The `--roster-ref` read prints `loop_ledger unread (no
  wave-r<N>-groups.json roster)`.

## 1. The count

Window A, `stats-A.txt` (PRs / entries): `ci-red` 41 / 56, `introduced-red` 17 / 21,
`tests-red` 13 / 14, `test-red` 6 / 6. Two-entry spellings: `red-check`, `red-head`,
`ci-red-inherited`, `code-red` and `required-red`. One-entry spellings:
`inherited-red`, `self-test-red` and `ci-unread`. Window B holds none of them.

The family totals **114 blocked verdicts** (`red_timing.py`, `ITEMS 114`), which is
**2.11 per release cycle**.

Split at 2026-12-03, the day `P-R11-CIRED-INHERITED` landed (`78bd021648`), per 100
`merge` verdicts (`agg.txt` word rows, by verdict time):

- `ci-red`: 9.3 before, 7.5 after.
- `introduced-red`: 3.8 before, 2.4 after.
- `tests-red`: 2.5 before, 1.7 after.

The bot's below-threshold comments on the three issues since 2026-12-14 read
`no pull request at all` for each tag window (`gh issue view <n> --json comments`).

## 2. Cause

**When each red concluded, against the reviewer's dispatch.** For every one of the
114 blocks, the verdict's `bus-nonce:` line was matched to its row in the bus
dispatch ledger (out of tree; columns: pr, head, seat, nonce, time). The head's
failing check runs were then read with
`gh api repos/.../commits/<head>/check-runs`. Three reds a dispatch is not meant to
hold on were excluded: `tests / nightly-status` (it grades `main`),
`budget-raise-gate` (a raise waiting for the owner) and the `gate` umbrella.

| class | blocks | what it means |
|---|---|---|
| in-flight | 65 | the first owed failure concluded after the dispatch, median 22.8 min after it (p75 33.1) |
| known-red, `tests / mutation` | 17 | a mutation red had concluded before the dispatch |
| known-red, another unit | 18 | `tests / fast` 9, `governance / instrument-self-tests` 3, `tests / replay` 2, `tests / nightly-ha` 2, `tests / closures` 1, `pr-contract` 1 |
| no failed run | 14 | no failing check run at the head (11 of them `ci-red`) |

From dispatch to verdict, a reviewer spent a median of **51.0 min** (mean 77.3,
n 114) on a head that CI had shown red, or was about to show red.

**Null control on the main-merge hypothesis.** Two mid-round records found the reds
on heads made by a merge of `main`: 4 of 5 in `r11-tests-red-at-review.md` and 5 of 7
in `R11-CIRED-INHERITED.md`. Over the round that does not separate the family:

- 65% of red-family blocked heads are merges of `main`.
- 63% of the 660 heads that received a `merge` verdict are merges of `main`
  (`head-kind.txt`).

The pipeline merges `main` into most heads before review, so a main-merge head is
the base rate, not the cause.

The cause has two parts:

1. **Dispatch runs in parallel with CI by design.** 57% of the blocks are reviews
   dispatched while the failing unit was still running. Nothing in the reviewer's
   session watches for the unit's conclusion, so the review runs its full length
   (median 51 min) to report what CI reported a median 22.8 min after dispatch.
2. **The dispatch gate's unit omits some concluded reds.** The 18 known-red,
   non-mutation blocks reached a reviewer after their red had concluded.
   `r11-tests-red-at-review.md` section 7 found the reviewability read passing
   `required` where it should pass `gating_names(required)`. Its proposal,
   `P-R11-DISPATCH-UNIT-REDS`, is not in the tree: `git grep -n unit_reds` prints
   nothing at `82fd691f54`.

The 17 known-red mutation blocks are not a gate defect. A `tests / mutation` red can
be answered at review by a `mutation-autofix` pin, and holding the dispatch on it
fired on 1 of 20 healthy heads (`r11-tests-red-at-review.md` section 6, the
`--mutation-arm` variant).

## 3. Process state

- **Part 1: (c).** The process is the review dispatch with the C8 hold on cheap
  checks. It exists and it was followed: every one of the 65 dispatches has a
  ledger row and a nonce. It did not produce the intended result: a review is spent
  on a red head because the review's unit is "read the head", not "read the head
  until an owed unit concludes".
- **Part 2: (c).** The K15 (d) reviewability read existed and ran. Its unit is the
  wrong set of checks (`required`, not `gating_names(required)`).
  `P-R11-CIRED-INHERITED` repaired the inherited half on 2026-12-03, and the
  known-red, non-mutation count fell from 12 before that date to 6 after it
  (`red-timing.txt` by dispatch date).
- **Not (b).** No block shows a dispatch that skipped the gate.

## 4. How far the class reaches

- **Untaught spellings.** The nine rare spellings and two of the three keys
  (`tests-red`, `introduced-red`) are not in `VERDICT_CLASSES`. `bus.sh`'s
  three-round rule therefore counts them as judgement rounds. That routing effect is
  analysed in `R11-FRICTION-UNTAUGHT.md`.
- **Rework.** 16 of the 29 blocks that followed a `main`-only head move are reds of
  this family (`R11-FRICTION-HEAD-MOVED.md`). The re-review after a main merge acts
  as a detector for the registered class `N-postreview-merge-red`.
- **Registered class.** `introduced-red` blocks are `R10-SELFTEST-RED-INTRODUCED`'s
  barrier working (`merge_train.introduced_at` through `review_packet.py`). They are
  friction at the barrier, not instances of the class, which is a merge of such a
  red.

## 5. Cost test

`cost(countermeasure, recurring) < cost(defect) x P(recurrence)`, in wall-clock per
release cycle. The defect is 2.11 blocks per cycle × 51.0 min, which is
**108 min per cycle**.

- **CM-1: the review returns early when an owed unit concludes red (part 1).** The
  reviewer seat polls the head's check runs and, once an owed unit concludes red,
  posts the mechanical `ci-red` block with that unit named. It then stops.
  - Benefit: 65 in-flight blocks / 54 cycles × (51.0 − 22.8) min = **34 min per
    cycle**.
  - Standing cost: the poll runs beside the review and adds no latency. Its price is
    API reads: about 10 per review at a 5-min interval, 287 per cycle at 28.7
    dispatches per cycle (1552 dispatches in the round, from the ledger). One
    check-runs read took 1.08 s in `r11-tests-red-at-review.md` and 8.1 s on this
    host today.
  - Verdict: passes on latency. The API budget needs the shadow run first.
- **CM-2: `P-R11-DISPATCH-UNIT-REDS`, the dispatch read judging
  `gating_names(required)` (part 2).**
  - Benefit: 18 blocks / 54 cycles × 51.0 min = **17 min per cycle**.
  - Standing cost: 1.08 s per dispatch (measured in that record), 31 s per cycle.
  - Verdict: passes.
- **Refused: hold every dispatch until the owed units conclude.** It would add up
  to the median 22.8 min to each of 28.7 dispatches per cycle, which is up to
  654 min per cycle of lead time against a 108-min defect.

## 6. Countermeasure (proposals for the round-end triage)

- **P-R11-FRICTION-REVIEW-EARLY-RED** (CM-1), on the self-repair rung.
  - Delete is not possible: the parallel dispatch is what keeps review off the
    critical path.
  - The existing route is reused: a block of the taught mechanical class `ci-red`,
    which `bus.sh` dispatches without a re-cut.
  - It is a watcher in the reviewer seat's harness, not a new refusal.
  - Shadow first: log what the poll would have posted on 20 dispatches, then show
    it fires on an in-flight red head from this record (`red-timing.txt` lists 65)
    and stays silent on a head that goes green.
- **P-R11-DISPATCH-UNIT-REDS** (CM-2) is carried as already proposed, with this
  round's count (18).
- **Neither changes the merge decision.** `required` still gates the merge.

## 7. Not established

- The 14 `no failed run` blocks: whether those reviewers read a cancelled or absent
  run, or a local run.
- The seat time of the fixer round after each block. Only the reviewer's
  dispatch-to-verdict time is priced, which favours building nothing.
