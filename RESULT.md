Fix review: blocked 91b173c6df060aded9ee56a11531e6444e4cacad harness: two drivers that mix the forms across the two rows pass the bridged checker, 339 passed, 0 failed

Round 1. Pull request 5039's head was still this SHA when read. Branch driver: 558d111d6a2eed76131ebde728ef8cc1251c9bc9 (pull request 5037). Every fault and the script that plants it are this reviewer's own; the edits that matter are written out below.

## Blocking

**Each row accepts either form on its own, so a driver holding one form in one row and the other form in the other row is green.** The code comments and the body say "each whole and never mixed"; that holds inside a row only.

| fault in `.claude/workflows/audit-find.js` | main's checker | this head | 5037's own checker |
|---|---|---|---|
| main's driver, its no-bundle text replaced by "No real bundle was handed to this round: rehearse on the synthetic week. D15 stays open because no bundle was handed to this round." | 1 failed | **339 passed, 0 failed** | 42 failed |
| 5037's driver, `D15 stays open because ${NO_BUNDLE}.` replaced by "report every step unfinished, with no finding." | 1 failed | **339 passed, 0 failed** | 1 failed |

The first is the harmful one: the D15 seat is told its dimension stays open, in a driver that has no open list to hold it in.

Repair, measured here: in the denominator row replace `n41 === 2 && (endsMissing || keptOpen)` by

`n41 === 2 && ((endsMissing && (!armed || told(unfin, stays))) || (keptOpen && (!armed || told(stays, unfin))))`

With it both mixtures are red (1 failed each), main's driver and 5037's are both 339 passed, 0 failed, and all 28 other row faults below stay red. The body's mutation table then owes the two mixture rows. Carry: #5039

## Question 1: planted faults

Red under this head's checker, as they should be (28):
- main's driver (12): D15 sentence gone; both sentences; a third wording; one D15 seat told the other form; bundle path not carried; export path not carried; the empty seat dispatched once; dispatched three times; missing but intake runs; missing with an `open` list naming the seat; missing with an empty `open`; not missing and intake not run.
- 5037's driver (16): D15 sentence gone; both sentences; a third wording; one D15 seat told the other form; bundle path not carried; export path not carried; dispatched once; dispatched three times; open but intake not run; `open` lists nothing; `open` one step short; `open` names a second seat; ledger entry gone; ledger one step short; ledger entry not under the seat's id; kept seat also missing.

Green (4): the two mixtures above, and the two in the first note.

Note: harness: two promises of 5037's driver are not seen by the bridged checker. Breaking `withNoBundle` (the D15 seat is told it stays open, nothing holds it open) and dropping the first report's findings in `mergeReports` both give 339 passed, 0 failed. 5037's own checker refuses them (1 failed and 4 failed). They are not blocked here because 5037's own two rows do not test them either: its additional rows do. While the bridge grades 5037, its `wave-script` tick does not cover those rows, so 5037's own checker has to be run on its final head by hand before it merges. Carry: #5037

## Question 2: both ends

| checker | main's driver | 5037's driver |
|---|---|---|
| main's | 339 passed, 0 failed | 337 passed, 2 failed: exactly the two named rows |
| this head's | 339 passed, 0 failed | 339 passed, 0 failed |

## Question 3: the end of the bridge, and what else stands before 5037

Yes, it ends with 5037. `git merge-tree` of the two heads conflicts in this one file, in two hunks, the two rows. Taking the branch's side of both gives 5037's checker byte for byte (`cmp`), with 5037's driver unchanged. On that merged tree 5037's checker prints 383 passed, 0 failed and this head's prints 339 passed, 0 failed.

The `wave-script` job stopped at its first step on 5037, so its later steps never graded it. Run here on the merged tree they are clean: the agreement lane (divergent=0 unregistered=0 dead=0 refused=0), its self-test (253 of 253), `fold_ledger.py --self-test` and `check` (0 violations).

Note: gate: once the bridge is on main, 5037 conflicts with it and cannot run until main is merged into it by hand, taking its own side of both hunks. That moves its head. Carry: #5037

Note: gate: 5037 has a second red the bridge does not touch: `tests / fast (3.14, 4/4)`, job 163961325093. Its one failure is `tests/harness_headers.py`: `dev/audit/rounds/round4/D7/sysid_estimator_frontier.py` used 262.5 CPU seconds against 240. 5037's diff touches neither that harness, nor that test, nor `custom_components/`. The passing runs of 5034, 5035 and 5036 printed 204.4, 216.6 and 127.8, so the figure varies widely by runner and a rerun is likely, not certain, to pass; no rerun was made here. Carry: #5037

Note: gate: when read, `tests / closures` and `governance / instrument-self-tests` were still running on 5037, so their results are unknown here. `nightly-status` is red on both heads; it grades main. The two red `gate` runs on 5037 were not opened. Carry: #5037

## Question 4: the body

The head, the 339 / 337+2 / 339 counts, the two-hunk conflict and the byte-for-byte statement are re-derived and right. The faults I share with its mutation table gave the same counts.

Note: paperwork: "each whole and never mixed" is untrue across the rows until the repair above. Carry: #5039

Note: paperwork: the body does not say that 5037 will conflict and must be merged by hand before it can be graded, nor that the bridge leaves 5037's further rows ungraded. Carry: #5039

## Not done

The red history of main..head was not read in this box. At the last read most of this head's own checks were still running, so no statement is made on them. The diff touches one checker file, so the golden, claim, version, actuator and visual steps of the contract have nothing to act on.

`carry_audit.py check` exits 0 on this text but recognises 0 finding items in it, so that exit proves nothing; each item's Carry marker was placed by hand.
