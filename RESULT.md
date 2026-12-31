Fix done: 573e64a00804b0a5f207af6beaeb242bfeccdb5f

# fix-r13-finder-scope-4

Head 573e64a00804b0a5f207af6beaeb242bfeccdb5f on `handoff-wip/r13-finder-scope-4`, one commit on e35d7973eee35effbc4091704addd801722c95fb, 7 files. No pull request was opened and no finder was run.

## What changed

| item | now |
|---|---|
| Blocker 1, a report whose counts do not close | the seat runs once more, told why and what is kept; the driver merges both reports. What still does not close is in `open` and under `unfinished` in the ledger, and counts 0 |
| Blocker 1, closed and unfinished | not sent back; `open` lists the step |
| Blocker 1, universe 0 | open, except where `enumerate.py --seat-counts` (new, run by the prepare step) printed 0 for that seat. A universe smaller than the enumerator prints is open too |
| Blocker 2, relaunch | the driver reads the box branch before any seat runs (unread or cut off: no seat runs), merges by finding, hands the collector the whole file, then reads the branch back. A finding not there is collected once more, then named in `lost` and held open |
| Blocker 3, closing | `round_open` asks a closed row for every step the ledger lists, in every dimension of the ledger or the scopes that is not owner-only (read from `scopes.json`). No row, 0 of 0, short counts and no entry each refuse |
| D15 | owes every bundle the register lists; one not handed is `not_reached`. With none, each D15 step carries "no bundle was handed to this round", and `closeout.py` closes over it only with `--accept-open no-bundle` |
| Round 12 | stays outside the closing check |
| Note A | the removal is kept: open this after pull request 5035 has landed |
| Note B | a quiet window (or intake) that returns nothing leaves every box its evidence first |
| Note C | a missing seat is in `open`; a twin's survivor is listed under the twin; a survivor not gated starts no finder, since `from: "intake"` gates it |
| Note D | the prompt and the driver agree: a timeline replay with no export document is unfinished and is not refused |

Merge rule: the same id over another step or title is two findings. The earlier one keeps its id; the later one moves to a free id and carries `renumbered_from`. If a step's universe is smaller in the later run, the step stays open.

## Every report shape times every launch

`node harness/matrix.mjs <tree>`: fake seats over the committed driver. Each reply numbers its one finding 01 under its own title, the hardest case for a merge. "ok" means that nothing returned is absent from intake, and that uncovered ground is in `open` or `missing` (a whole seat is in neither).

### At the head

| report | launch | findings returned | absent from intake | the seat ends | intake | |
|---|---|---|---|---|---|---|
| whole | first launch | 1 | 0 | closed | ran | ok |
| whole | retry | 2 | 0 | closed | ran | ok |
| whole | deferred | 1 | 0 | closed | ran | ok |
| whole | relaunch | 2 | 0 | closed | ran | ok |
| whole | twin | 1 | 0 | closed | ran | ok |
| whole | twin, relaunch | 2 | 0 | closed | ran | ok |
| short | first launch | 1 | 0 | open | ran | ok |
| short | retry | 2 | 0 | open | ran | ok |
| short | deferred | 1 | 0 | open | ran | ok |
| short | relaunch | 2 | 0 | open | ran | ok |
| short | twin | 1 | 0 | open | ran | ok |
| short | twin, relaunch | 2 | 0 | open | ran | ok |
| closed and unfinished | first launch | 1 | 0 | open | ran | ok |
| closed and unfinished | retry | 2 | 0 | open | ran | ok |
| closed and unfinished | deferred | 1 | 0 | open | ran | ok |
| closed and unfinished | relaunch | 2 | 0 | open | ran | ok |
| closed and unfinished | twin | 1 | 0 | open | ran | ok |
| closed and unfinished | twin, relaunch | 2 | 0 | open | ran | ok |
| universe 0 | first launch | 1 | 0 | open | ran | ok |
| universe 0 | retry | 2 | 0 | open | ran | ok |
| universe 0 | deferred | 1 | 0 | open | ran | ok |
| universe 0 | relaunch | 2 | 0 | open | ran | ok |
| universe 0 | twin | 1 | 0 | open | ran | ok |
| universe 0 | twin, relaunch | 2 | 0 | open | ran | ok |
| counts do not close | first launch | 1 | 0 | open | ran | ok |
| counts do not close | retry | 2 | 0 | open | ran | ok |
| counts do not close | deferred | 1 | 0 | open | ran | ok |
| counts do not close | relaunch | 3 | 0 | open | ran | ok |
| counts do not close | twin | 1 | 0 | open | ran | ok |
| counts do not close | twin, relaunch | 3 | 0 | open | ran | ok |
| none | first launch | 0 | 0 | open, missing | refused | ok |
| none | retry | 1 | 0 | open | ran | ok |
| none | deferred | 0 | 0 | open | ran | ok |
| none | relaunch | 1 | 0 | open | ran | ok |
| none | twin | 0 | 0 | open, missing | refused | ok |
| none | twin, relaunch | 1 | 0 | open | ran | ok |
| universe 0, the enumerator prints 0 (D5-s3.M1) | first launch | 1 | 0 | closed | ran | ok |
| universe 0, the enumerator prints 0 (D5-s3.M1) | deferred | 1 | 0 | closed | ran | ok |

38 cells, 0 bad

### Control, at e35d7973ee

| report | launch | findings returned | absent from intake | the seat ends | intake | |
|---|---|---|---|---|---|---|
| whole | first launch | 1 | 0 | closed | ran | ok |
| whole | retry | 2 | 1 | closed | ran | BAD |
| whole | deferred | 1 | 0 | closed | ran | ok |
| whole | relaunch | 2 | 1 | closed | ran | BAD |
| whole | twin | 1 | 0 | closed | ran | ok |
| whole | twin, relaunch | 2 | 1 | closed | ran | BAD |
| short | first launch | 1 | 0 | open | ran | ok |
| short | retry | 2 | 1 | open | ran | BAD |
| short | deferred | 1 | 0 | open | ran | ok |
| short | relaunch | 2 | 1 | open | ran | BAD |
| short | twin | 1 | 0 | open | ran | ok |
| short | twin, relaunch | 2 | 1 | open | ran | BAD |
| closed and unfinished | first launch | 1 | 1 | missing | refused | BAD |
| closed and unfinished | retry | 2 | 2 | missing | refused | BAD |
| closed and unfinished | deferred | 1 | 1 | open | ran | BAD |
| closed and unfinished | relaunch | 3 | 3 | missing | refused | BAD |
| closed and unfinished | twin | 1 | 1 | missing | refused | BAD |
| closed and unfinished | twin, relaunch | 3 | 3 | missing | refused | BAD |
| universe 0 | first launch | 1 | 1 | missing | refused | BAD |
| universe 0 | retry | 2 | 2 | missing | refused | BAD |
| universe 0 | deferred | 1 | 1 | open | ran | BAD |
| universe 0 | relaunch | 3 | 3 | missing | refused | BAD |
| universe 0 | twin | 1 | 1 | missing | refused | BAD |
| universe 0 | twin, relaunch | 3 | 3 | missing | refused | BAD |
| counts do not close | first launch | 1 | 1 | missing | refused | BAD |
| counts do not close | retry | 2 | 2 | missing | refused | BAD |
| counts do not close | deferred | 1 | 1 | open | ran | BAD |
| counts do not close | relaunch | 3 | 3 | missing | refused | BAD |
| counts do not close | twin | 1 | 1 | missing | refused | BAD |
| counts do not close | twin, relaunch | 3 | 3 | missing | refused | BAD |
| none | first launch | 0 | 0 | missing | refused | ok |
| none | retry | 1 | 1 | missing | refused | BAD |
| none | deferred | 0 | 0 | open | ran | ok |
| none | relaunch | 1 | 0 | open | ran | ok |
| none | twin | 0 | 0 | missing | refused | ok |
| none | twin, relaunch | 1 | 0 | open | ran | ok |
| universe 0, the enumerator prints 0 (D5-s3.M1) | first launch | 1 | 1 | missing | refused | BAD |
| universe 0, the enumerator prints 0 (D5-s3.M1) | deferred | 1 | 1 | open | ran | BAD |

38 cells, 27 bad

## The closing check, on planted round-13 ledgers

`python3 harness/close.py <tree>`, after the reviewer's, with `scopes.json` as committed.

At the head:

```
null control, whole record: []
positive control, one step short: ['D3.M3: examined 2 of 2, 1 not reached']
D3 has no round-13 entry: ['D3: no round 13 entry']
only D5 recorded, 17 dimensions absent: ['D0: no round 13 entry', 'D1: no round 13 entry', 'D10: no round 13 entry', 'D11: no round 13 entry', 'D12: no round 13 entry', 'D13: no round 13 entry', 'D14: no round 13 entry', 'D15: no round 13 entry', 'D16: no round 13 entry', 'D17: no round 13 entry', 'D2: no round 13 entry', 'D3: no round 13 entry', 'D4: no round 13 entry', 'D6: no round 13 entry', 'D7: no round 13 entry', 'D8: no round 13 entry', 'D9: no round 13 entry']
D3.M3 absent from coverage: ['D3.M3: no row']
D3 coverage empty: ['D3.M1: no row', 'D3.M2: no row', 'D3.M3: no row', 'D3.M4: no row', 'D3.M5: no row']
D3.M3 universe 0: ['D3.M3: 0 of 0']
D3.M3 1 of 9, not_reached empty: ['D3.M3: examined 1 of 9, 0 not reached']
D15 handed no bundle: ['D15.M1: 0 of 0', 'D15.M2: 0 of 0', 'D15.M3: 0 of 0', 'D15.M4: 0 of 0', 'D15.M5: 0 of 0', 'D15.M6: 0 of 0', 'D15.M7: 0 of 0', 'D15.M8: 0 of 0', 'D15.M9: 0 of 0']
no bundle, reason recorded: ['D15.M1: no bundle was handed to this round (--accept-open no-bundle)', 'D15.M2: no bundle was handed to this round (--accept-open no-bundle)', 'D15.M3: no bundle was handed to this round (--accept-open no-bundle)', 'D15.M4: no bundle was handed to this round (--accept-open no-bundle)', 'D15.M5: no bundle was handed to this round (--accept-open no-bundle)', 'D15.M6: no bundle was handed to this round (--accept-open no-bundle)', 'D15.M7: no bundle was handed to this round (--accept-open no-bundle)', 'D15.M8: no bundle was handed to this round (--accept-open no-bundle)', 'D15.M9: no bundle was handed to this round (--accept-open no-bundle)']
... accepted by name: []
```

Control, at e35d7973ee (`[]` closes the round):

```
null control, whole record: []
positive control, one step short: ['D3.M3']
D3 has no round-13 entry: []
only D5 recorded, 17 dimensions absent: []
D3.M3 absent from coverage: []
D3 coverage empty: []
D3.M3 universe 0: []
D3.M3 1 of 9, not_reached empty: []
D15 handed no bundle: []
no bundle, reason recorded: ['D15.M1', 'D15.M2', 'D15.M3', 'D15.M4', 'D15.M5', 'D15.M6', 'D15.M7', 'D15.M8', 'D15.M9']
... accepted by name: ['D15.M1', 'D15.M2', 'D15.M3', 'D15.M4', 'D15.M5', 'D15.M6', 'D15.M7', 'D15.M8', 'D15.M9']
```

## Mutation proof

`bash harness/mut.sh <tree>`: one repaired predicate reverted at a time, each in its own clone. The unchanged tree (`null`) passes and all 18 reverts go red.

```
null: rc=0 | 
relaunch-merge: rc=1 |   FAIL a relaunch that returns counts that do not close, twice leaves the earlier finding on the box branch, the seat open {"in":["later"],"open":{"D3
zero-open: rc=1 |   FAIL a universe of 0 is not sent back, and holds the seat open where no enumerator run, or one printing lines, says otherwise [[],[]]
retry-merge: rc=1 |   FAIL a report with counts that do not close keeps its finding, and its seat is open, in the ledger too {"got":[],"open":{"D3-s1":["the whole seat: n
unread-branch: rc=1 |   FAIL a relaunch whose branch reads as null runs no seat {"error":"Cannot convert undefined or null to object","labels":["prepare","gather"]}
shrank: rc=1 |   FAIL a relaunch that returns a smaller universe leaves the earlier finding on the box branch, the seat open {"in":["first","later"],"open":{},"error
readback: rc=1 |   FAIL a relaunch reads the branch back: a finding the push did not carry is collected again, then named and held open {"labels":["prepare","gather","
renumber: rc=1 |   FAIL a retry that numbers another finding 01 adds it, and the first keeps its id; closed, the seat is not open {"got":["first"],"open":{}}
no-bundle: rc=1 |   FAIL a round with no bundle leaves every D15 seat open with that reason, in the ledger too {}
quiet-evidence: rc=1 |   FAIL a quiet window that returns nothing still leaves every box its evidence ["D3-s2","D3-s3","D3-s4","quiet"]
twin-survivor: rc=1 |   FAIL ...and a twin's survivor is open on the twin {"D3-s1":["D3.M3: survivor not gated: mut-x (D3-s1-71)"]}
missing-open: rc=1 |   FAIL a missing seat is open too, and its box evidence is written {}
close-norow: rc=1 |   FAIL  round_open: a step of the ledger with no row keeps it open
close-zero: rc=1 |   FAIL  round_open: 0 of 0, no counts and a depth word keep it open
gate-only: rc=1 |   FAIL a survivor the window did not gate relaunches no finder a finder ran
ledger-gap: rc=1 |   FAIL a seat whose report carries no denominator is dispatched twice, then kept: it is open on every step, in the ledger too, and intake runs {"n":2,
close-short: rc=1 |   FAIL  round_open: short counts with nothing listed keep it open
close-dim: rc=1 |   FAIL  round_open: a dimension the scopes hold and the ledger lost keeps it open
close-accept: rc=1 |   FAIL  round_open: D15 with no bundle is open with that reason
```

## Checks on the head merged with `handoff-wip/r12-m4-ready` (64d42d0142ffeef6452381b25372636d72e0adf8)

All rc 0:

- `check-wave-script.mjs`
- self-tests of `closeout.py` (92 checks), `enumerate.py` (184 arms), `text_ledger.py`, `fold_ledger.py` and `round_metrics.py`
- `tests/entities.py` (3498 checks)
- `policy_lint.mjs`, and with `--budgets`; no cap was raised
- `rules_sync.mjs --check`, `brief_lint.mjs`, `agreement.mjs`

On the head alone, `check-wave-script.mjs` gives 383 passed, 0 failed. `prepr.sh` gives rc 0, run scoped: its log says the code steps and closures were skipped, no body was passed and the red history was not read. `ci_predict.py` predicts no red. `git merge-tree` is clean with `origin/main` (b0e2612e2af30d10962f216ec100ce16753864aa) and with `r12-m4-ready`.

`check_scopes.py --round 13` gives rc 1 at the head merged with `r12-m4-ready` and at e35d7973ee alike: `EVALUATION.json` of round 13 is not in the tree, because the start evaluation has not run. `scopes.json` was not edited: step 3f10 did not refuse.

## For the reviewer

1. **More pinned cases changed than the two the brief names.** Also changed: an empty `coverage` (was missing with intake refused, now kept and open), the D15 prompt text, and the collector's "keep every entry" text. The round-11 fixture now hands a bundle, because a round without one is no longer whole.
2. **Universe 0 is counted per seat for D5.M1 to M4, D6.M1 and all D15 steps**, the steps whose brief names an enumerator that can run for one seat. A 0 at any other step stays open, with no way to close over it. In the committed round 10 and 11 reports every universe of 0 was in D5.M1 to M3.
3. **A bundle in the register that nobody can hand over any more keeps D15 open**, and `--accept-open` does not cover that: it covers only a round with no bundle at all. This follows from decision (1); the register holds one bundle today, from round 10.
4. **A report cut off mid-text is still "not reported"**, as an existing case pins. It is now in `missing` even where the seat was deferred, so intake does not run past it.
5. The prepare step takes about 30 s longer for the counts. Its output is copied by an agent: a lost line leaves a step open, but a wrongly copied 0 would let one pass.
6. The driver was exercised only with fake seats. The collector and gatherer are agents in a real run, and the read-back is what checks them.
