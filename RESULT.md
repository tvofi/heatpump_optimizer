Fix review: merge 543b8fb35306b2bbf4ba6464828ad977d69daca9

Round 2, the delta since 91b173c6df060aded9ee56a11531e6444e4cacad. Main's driver is 718a1296a75310becb712074a1a93a5ffbb8ff2e, the branch driver 558d111d6a2eed76131ebde728ef8cc1251c9bc9 (pull request 5037, still its head). The plants are this reviewer's own, rebuilt from the list in the first round's verdict (d853ba685b); that verdict committed no script.

## 1. The delta

`git diff 91b173c6df 543b8fb353` is one line replaced in `tools/policy/check-wave-script.mjs`, the condition of the denominator row, and it is the repair the first round wrote out. Nothing else changed.

## 2. The faults

| driver | fault | checker at 91b173c6df | checker at this head |
|---|---|---|---|
| main's | none | 339 passed, 0 failed | 339 passed, 0 failed |
| 5037's | none | 339 passed, 0 failed | 339 passed, 0 failed |
| main's | mixture: the stays-open wording, the seat ends missing | 339 passed, 0 failed | 338 passed, 1 failed: the denominator row |
| 5037's | mixture: the unfinished wording, the seat kept open | 339 passed, 0 failed | 338 passed, 1 failed: the denominator row |

The blocking finding of round 1 is resolved. The 28 other faults (12 on main's driver, 16 on 5037's) are all red at this head, each on the row it aims at.

One plant was corrected on the way. "Ledger one step short", first planted as `.slice(1)` on the seat's held entries, gave 339 passed, 0 failed. That was the plant: the seat's items carried from the round before name M1 a second time, so the ledger was not a step short. With every entry of that step dropped the denominator row is red (338 passed, 1 failed).

The merge with 5037 still conflicts in this one file, in two hunks, and taking the branch's side of both still gives 5037's checker byte for byte. The merge with main is clean.

## 3. The body

The pull request's head and the body's Head section both name this SHA. The two new rows are there and right: 338 passed, 1 failed each, on the denominator row.

Note: paperwork: the four "D15 bundle" rows of the body's mutation table carry the counts of the earlier head. The repair ties the denominator row to the D15 wording, so each of those faults now fails both rows: 337 passed, 2 failed, where the table says 338 passed, 1 failed. Re-derived at both heads. Carry: #5039

Note: paperwork: the row "the open seat also listed `missing`" (319 passed, 20 failed) is not re-derived: the body does not spell the plant, and two spellings here gave 336 passed, 3 failed and 338 passed, 1 failed. The row is red in each. Carry: #5039

Note: harness: the first round's notes on 5037 stand unchanged, since the delta does not touch them: the bridge does not grade 5037's further rows, so 5037's own checker has to be run by hand on its final head, and 5037 needs main merged into it by hand, taking its own side of both hunks. Carry: #5037

## Not done

- When last read, `governance / wave-script` was green on this head and `tests / nightly-status` red; that one grades main. Checks still running then: `arch-score / arch-score`, `budget-raise-gate / budget-raise-gate`, `governance / env-matrix`, `governance / instrument-self-tests`, `governance / policy-docs`, `tests / arch-instrument`, `tests / briefs`, `tests / browser`, `tests / closures`, `tests / coverage`, `tests / fast (3.14, 1/4)`, `tests / fast (3.14, 2/4)`, `tests / fast (3.14, 3/4)`, `tests / fast (3.14, 4/4)`, `tests / typing`. No statement is made on those.
- The red history of main..head was not read in this box.
- The brief named no review packet and no bus nonce, so there is no `bus-nonce:` line.
- The diff touches one checker file, so the golden, claim, version, actuator and visual steps have nothing to act on.
