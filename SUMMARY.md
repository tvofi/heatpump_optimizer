# Judge, round 12: the late D5 findings, share c

67 findings, every late D5 row of `gaps.tsv` except D5-s4-07: 42 verified, 20 weakened, 4 duplicates of open issues, 1 void, 0 refuted. 60 go to the register. Two of the verified ones, D5-s5-04 and D5-s5-10, are already fixed at main and get no row.

Every harness gave the claimed number at the baseline. All moved as stated under their own perturbation except the one of D5-s4-19, which is void.

Baseline `3b7bae2f984dbdc4b29666e326816db30af4c2ce`, main `6f5190171170a8d1baa83fdc7af25b21aa07b300`.

## The three medium findings

| id | ruling | harness | what I measured | goes to |
|---|---|---|---|---|
| D5-s5-01 | verified | 2 -> 0 | 10 of 11 units, and the tool fault behind them: a fix whose new line has the same length as the old draws no LINE_REVERT, so a run prints nothing and exits 0. My end-to-end run at main: 5 of 5 same-length cases draw none, 2 of 2 other cases draw it. | R12-GOV-selftest-seat (the plan draft lists mutant_run.py in no group; this one owns blind self-checks) |
| D5-s6-01 | verified | 1 -> 0 | Re-run as a real git merge at the baseline and at main: with the driver the merge exits 1 with two conflict markers, exactly as without it; with a final newline it exits 0 and keeps both entries. | R12-GOV-record-contracts (the plan draft lists ledger_merge.py in no group; this one already changes fold_ledger.py, which writes the file) |
| D5-s8-10 | verified | 334 -> 0 | text_ledger.py lists none of 334 of the 3122 comments in card.mjs, because a quote inside a regex literal opens a string that is not there. By position the verifier counts 354. A 60-word comment planted at a skipped line of card.mjs, and of the shipped card, passes comment_ratchet at main; at a read line it is refused. Near #4551 (same function, wrong line numbers) but not a duplicate: with that defect repaired the count stays 334. | R12-GOV-ci-hazards (holds #4551, in the same function) |

These are tool faults, not text, so I propose behaviour groups instead of the text group in `gaps.tsv`.

## Low findings that stand

All 57 are low, as claimed. `weakened` means that fewer statements hold, or that few of them are new. `already filed` counts statements an open issue holds already, so the fix is not planned twice.

| id | ruling | claimed | upheld | already filed | new | harness | filed in |
|---|---|---|---|---|---|---|---|
| D5-s4-01 | verified | 1 | 1 | 0 | 1 | 1 -> 0 | - |
| D5-s4-03 | verified | 3 | 3 | 0 | 3 | 3 -> 2 | - |
| D5-s4-04 | weakened | 35 | 30 | 1 | 29 | 35 -> 34 | #4387 |
| D5-s4-05 | verified | 7 | 7 | 2 | 5 | 7 -> 6 | #4387 |
| D5-s4-06 | verified | 4 | 4 | 1 | 3 | 4 -> 3 | #4387 |
| D5-s4-09 | verified | 2 | 2 | 0 | 2 | 2 -> 1 | - |
| D5-s4-10 | verified | 1 | 1 | 0 | 1 | 1 -> 0 | - |
| D5-s4-11 | verified | 9 | 9 | 2 | 7 | 9 -> 8 | #4387 |
| D5-s4-12 | weakened | 3 | 2 | 0 | 2 | 3 -> 2 | - |
| D5-s4-13 | verified | 6 | 6 | 1 | 5 | 6 -> 5 | #4387 |
| D5-s4-14 | weakened | 26 | 25 | 3 | 22 | 26 -> 25 | #4387 |
| D5-s4-15 | weakened | 25 | 24 | 1 | 23 | 25 -> 24 | #4387 |
| D5-s4-16 | verified | 9 | 9 | 0 | 9 | 9 -> 8 | - |
| D5-s4-17 | verified | 3 | 3 | 0 | 3 | 3 -> 2 | - |
| D5-s4-18 | weakened | 82 | 75 | 13 | 62 | 82 -> 81 | #4387 |
| D5-s4-20 | weakened | 347 | 341 | 184 | 157 | 347 -> 311 | #4387, #4389 |
| D5-s5-02 | weakened | 2 | 16 | 2 | 14 | 2 -> 0 | #4390 |
| D5-s5-03 | verified | 1 | 4 | 0 | 4 | 1 -> 0 | - |
| D5-s5-05 | weakened | 1 | 2 | 0 | 2 | 1 -> 0 | - |
| D5-s5-06 | verified | 1 | 2 | 0 | 2 | 1 -> 0 | - |
| D5-s5-07 | verified | 3 | 1 | 0 | 1 | 3 -> 0 | - |
| D5-s5-08 | verified | 1 | 2 | 0 | 2 | 1 -> 0 | - |
| D5-s5-09 | verified | 1 | 1 | 0 | 1 | 1 -> 0 | - |
| D5-s5-11 | verified | 3 | 1 | 0 | 1 | 3 -> 2 | - |
| D5-s5-12 | weakened | 1 | 2 | 0 | 2 | 1 -> 0 | - |
| D5-s5-13 | verified | 1 | 2 | 0 | 2 | 1 -> 0 | - |
| D5-s5-14 | verified | 2 | 1 | 0 | 1 | 2 -> 0 | - |
| D5-s5-15 | weakened | 38 | 38 | 32 | 6 | 38 -> 10 | #4397 |
| D5-s6-02 | verified | 6 | 6 | 0 | 6 | 6 -> 1 | - |
| D5-s6-03 | verified | 11 | 11 | 0 | 11 | 11 -> 10 | - |
| D5-s6-04 | verified | 5 | 5 | 0 | 5 | 5 -> 4 | - |
| D5-s6-05 | verified | 8 | 8 | 0 | 8 | 8 -> 7 | - |
| D5-s6-06 | verified | 4 | 4 | 0 | 4 | 4 -> 3 | - |
| D5-s6-07 | weakened | 17 | 15 | 4 | 11 | 17 -> 16 | #4390 |
| D5-s6-08 | weakened | 2 | 1 | 0 | 1 | 2 -> 1 | - |
| D5-s6-09 | verified | 6 | 6 | 0 | 6 | 6 -> 5 | - |
| D5-s7-01 | weakened | 20 | 18 | 5 | 13 | 20 -> 19 | #4393 |
| D5-s8-01 | weakened | 27 | 24 | 0 | 24 | 27 -> 26 | - |
| D5-s8-02 | verified | 18 | 18 | 3 | 15 | 18 -> 17 | #4393 |
| D5-s8-03 | verified | 13 | 13 | 7 | 6 | 13 -> 12 | #4393 |
| D5-s8-04 | verified | 8 | 8 | 1 | 7 | 8 -> 7 | #4393 |
| D5-s8-05 | weakened | 8 | 7 | 3 | 4 | 8 -> 7 | #4394 |
| D5-s8-06 | weakened | 6 | 5 | 2 | 3 | 6 -> 5 | #4394 |
| D5-s8-07 | verified | 3 | 3 | 0 | 3 | 3 -> 2 | - |
| D5-s8-08 | verified | 3 | 3 | 0 | 3 | 3 -> 2 | - |
| D5-s8-09 | verified | 2 | 2 | 0 | 2 | 2 -> 1 | - |
| D5-s9-01 | weakened | 143 | 132 | 30 | 102 | 143 -> 142 | #4394 |
| D5-s9-02 | verified | 4 | 4 | 1 | 3 | 4 -> 2 | #4394 |
| D5-s9-03 | weakened | 2 | 2 | 1 | 1 | 2 -> 1 | #4394 |
| D5-s10-01 | verified | 14 | 14 | 5 | 9 | 14 -> 9 | #4385 |
| D5-s10-02 | weakened | 5 | 5 | 4 | 1 | 5 -> 1 | #4396 |
| D5-s10-03 | verified | 4 | 4 | 1 | 3 | 4 -> 2 | #4386 |
| D5-s10-04 | verified | 13 | 1 | 0 | 1 | 13 -> 0 | - |
| D5-s10-05 | weakened | 8 | 8 | 7 | 1 | 8 -> 1 | #4393 |
| D5-s10-06 | verified | 1 | 1 | 0 | 1 | 1 -> 0 | - |
| D5-s10-07 | verified | 2 | 2 | 0 | 2 | 2 -> 0 | - |
| D5-s10-08 | verified | 240 | 240 | 31 | 209 | 240 -> 243 | #4397 |

D5-s4 rows go to R12-TEXT-comments-production, the others to R12-TEXT-comments-tooling. For the D5-s5 tool findings the harness counts the behaviour the comment gets wrong, not the comments, so `claimed` can differ from `upheld`. D5-s7-01 claims facts. D5-s10-04 claims words that pass a check.

`text_describes` in `JUDGE.json` and `REGISTER-ROWS.json` names, for each standing finding, the behaviour and files the text describes, for placing it after the groups that change them.

## Duplicates

| id | issue | why |
|---|---|---|
| D5-s4-02 | #4387 | Same comment unit as D5-k1-17 in #4387. |
| D5-s4-08 | #4387 | Same comment unit as D5-k1-27 in #4387. |
| D5-s7-02 | #4393 | #4393 already counts 448 such units over the whole file, with the same 40-word bound. |
| D5-s8-11 | #4394, #4397 | All six files are already listed for the same 40-word bound. |

## Void

D5-s4-19. Its own perturbation leaves the count at 8, not the stated 7. The flag also splits sentences at semicolons and capitalises 'tests/card.mjs', which adds a dead name as it repairs one. With only the name repaired I read 8 -> 7. Of the eight units, five (DESIGN.md) and payload.py line 876 are in #4387, payload.py line 592 is in D5-s4-05, and store.py line 618 (DhwLegionella.async_load) is unfiled. That last comment is a lead for the production text group.

## Against the verifier

The verifier set aside some statements as pedantic. I read each one against the tree and restored those the code contradicts, or that an open issue already upholds. The reasons are per finding in `JUDGE.json`.

## Limits

- D5-s9: the harness counts hand-ruled ledger rows, so any edit to a counted comment moves it. Those three rulings rest on the verifier's executed checks and on my reading.
- D5-s9 harnesses are valid at the baseline only: their line anchors shift at main. There I checked that the counted comments still stand unchanged.
- The behaviour candidates of the verifier (`leads`) were not judged.
- Destinations are proposals; the plan owns the groups.
- Statements that both the finder and the verifier found false were not re-read one by one. I read 20 of D5-s9-01, drawn at random, against both seats' recorded checks; all 20 agree.

`leads` in `JUDGE.json` holds 33 behaviour candidates the verifier recorded beside these findings, for the planner to place. No security or privacy matter came up.

`runs/` holds my output: `b_` is a tree at the baseline, `m_` at main, `x_` a check of my own; `_p` is the perturbed run. `harness/` holds the two changed files used for D5-s4-19 and for the #4551 comparison.
