Fix review: blocked 573e64a00804b0a5f207af6beaeb242bfeccdb5f closing-check: `--accept-open no-bundle` also closes over other open work of a D15 step

# review-r13-finder-scope-5

Head 573e64a00804b0a5f207af6beaeb242bfeccdb5f on `handoff-wip/r13-finder-scope-4`; the delta from e35d7973eee35effbc4091704addd801722c95fb, 7 files. Fifth review round: a re-cut is owed from the fourth. One thing blocks, in one condition of `closeout.py`; a tried repair is in `harness/trial-repair.patch`. No finder was run: fake seats drive the committed driver.

| question | answer |
|---|---|
| 1. the three blockers | repaired, with the last review's harness |
| 2. the merge | no finding was lost in the cases driven, except the older text in case S1. One finding can become several that all reach intake, and an id can move in one odd case (notes A, B) |
| 3. `--seat-counts` | right for D5, D6.M1 and D15 at main; a failed count leaves a 0 open |
| 4. `--accept-open no-bundle` | **no: it also accepts other reasons on the same D15 step** |
| 5. size | note C |
| 6. joined with main | clean; `prepr.sh` scoped rc 0 |

## Blocker: the exception closes over more than the missing bundle (`closeout.py`, `round_open`)

The test is `any(w.endswith(NO_BUNDLE) for w in whats)`. One such line on a D15 step accepts the whole step, whatever else is recorded there. The dry plan also shows only the no-bundle line, so the caller cannot see what else is accepted.

The first three rows use the ledger the driver itself wrote (`e2e.mjs`, then `close_e2e.py`); the others are planted (`close2.py`). All are D15.M1, called with `--accept-open no-bundle`.

| recorded for the step | head | trial repair |
|---|---|---|
| only the missing bundle (control) | closes | closes |
| and D15-s1 left "the synthetic rehearsal crashed" | **closes** | open, names it |
| D15-s1 relaunched with three bundles, examined 1 of 3; its twin was not relaunched | **closes** | open, 1 of 3 |
| and an overdue carried item not examined | **closes** | open, names it |
| short, without the no-bundle line (control) | open | open |
| D3.M3 short, or carrying the same sentence (control) | open | open |

The third row is the serious one: a bundle was handed over and two installs were not examined, but the twin's old line closes the step.

Repair, tried: accept only where the seat's own no-bundle line is there and every other line is that sentence or a twin's not-reached item; otherwise print the other reason. The self-tests pass with it; they need a case for each bold row.

One consequence to settle with it: round 12 left D15 items behind. If one is overdue in a round with no bundle, the repaired check keeps that round open. Whether the exception should cover that is for tvofi.
Carry: R12-OWNER-FINDER-PAIRS

## 1. The three blockers of the last review

| case (`run.mjs`, `d5c.mjs`, `close.py`) | e35d7973ee | head |
|---|---|---|
| closed and unfinished | D3-s1 missing | finding in, seat open |
| universe 0, not confirmed | D3-s1 missing | finding in, seat open |
| D5-s3 to s10 with universe 0 for M1 to M3 | 0 of 8 findings in | 8 of 8 in, those seats closed |
| relaunch returns nothing | 01 lost under one reading | 01 kept, both readings |
| relaunch's counts do not close, twice | seat missing | 01 and 02 in, seat open |
| relaunch drops 01 | 01 gone, silent | 01 and 03 in |
| the partial ledgers of blocker 3 | close | each refused |

- Null control: a whole round has no D3 or D5 seat open. D15 is open, correctly, because the harness hands over no bundle.
- `close.py` answers every read with the ledger, `scopes.json` included, so at this head it also lists DX0. That is the harness, not the change; `close2.py` serves both files and its null closes.
- The D5 row needed the counts fed in, since the old harness has none: `d5c.mjs` with `drive_c.mjs` is mine.
- Mutation proof: the builder's `mut.sh`, re-run here. The unchanged tree passes and all 18 reverts go red.

## 3. `--seat-counts`

- 60 lines, rc 0, on the join with main. Every step that D5, D6 and D15 seats own has a line, except D6.M2 and M3, whose 0 therefore stays open.
- For all 21 D5 and D6 seats the files counted are those `check_scopes.py --seat` lists. D5-s3 to s10 hold no document and print 0 for M1 to M3.
- Run from an export stripped for round 13, as the driver does, the output is identical. No counted file is absent there.
- An unreadable repository or an unknown ref gives rc 1 and no output. The driver then leaves every universe of 0 open. One seat's lines lost leaves that seat open and the others closed.
- D5.M1's universe is reader paths times documents, and the count is documents only. It is right about 0, but it is a lower bound: a seat stating 10 instead of the product passes.

## 6. Joined with main d04c3bef186f3f4df0bc8d4eead12773a32b869c

`git merge-tree` is clean. `prepr.sh` ran once, scoped: rc 0. Its log says the code steps and closures were skipped. No body was passed, so there was no body lint and the red history was not read. On the join: `check-wave-script` 383 passed, `closeout.py` 92 checks, `enumerate.py` 184 arms, 0 failed. The ruling is in `RULINGS.md` once, so the last review's note A is settled.

## Notes, none of them blocking

**Note: merge: A. One finding can become several.** Identity is id, step and title together (`probe.mjs`).

| what the relaunch returns | reaches intake |
|---|---|
| the same finding, unchanged (null) | once |
| the same finding, title reworded | twice; four times after three relaunches |
| a finding already renumbered from 01 to 50, again as 01 | once more per relaunch: 50, 49, 48, 47 |
| another finding under the same id, step and title (S1) | once, with the later text; the older text is dropped |

Nothing is lost in the first three; the judge gets duplicates to remove. The retry's prompt lists the kept ids and titles, but the relaunch's does not. The trial repair adds that list and matches on `renumbered_from`: the third row then stays at one. A reworded title still doubles if the seat ignores the list.
Carry: R12-OWNER-FINDER-PAIRS

**Note: merge: B. An id can move.** If one report uses 01 for two findings A and C, and a relaunch repeats only A, then C holds 01 and A becomes 50. Before the relaunch, intake had taken A as 01. This needs a report that breaks its own numbering; in every other case driven, the earlier finding kept its id. The trial repair keeps A at 01, and C is then refused as a duplicate, as at a first intake.
Carry: R12-OWNER-FINDER-PAIRS

**Note: size: C. What could go.** The delta adds 478 lines and removes 143.
- The counts for D5.M4 and D6.M1: neither is 0 for any seat today. Without them, only the check that such a seat understates its universe is lost.
- `gateOnly`: without it, an ungated survivor costs one needless finder run, and no evidence.
- Not the read-back, the merge or the `standing` check: each holds a guarantee the mutation proof shows.
Carry: R12-OWNER-FINDER-PAIRS
