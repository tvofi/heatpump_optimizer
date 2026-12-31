Fix review: merge 657b24be6af789fb7dcdd6a3321e53b352c921dd

# review-records-v12-3

Third round, the delta only: `657c3e0265..657b24be6a`, less main. Nothing blocks: the delta holds records only, and by the contract a wrong figure is a note. **O1 is a wrong figure in the closing record and should be corrected before the merge.** Pull request 5035 stands at this head (read at the end). The checks here are mine; the finder has no harness for records.

## Notes

**Note: record: O1. `OBJECTIVE.json`, `first_pass` says 1.0 and 1.0; the enumerators say 0.878 and 0.8705.** I ran both recorded commands at `34e557d261`, with the same window and roster and with the heads `review/*`, `verdict/*` and the tags `archive/review/*`, `archive/verdict/*` fetched:

| | in the record | with the bus refs |
|---|---|---|
| `flow_metrics.py` | 16/16, no bus verdict 144 | `first-pass yield 108/123 (0.88); merged with no bus verdict 37` |
| `review_strength.py` | 16 PRs, 16/16 | `all r12 PRs 139 verdicts 195 real 13 (0.09/PR) book 10 (0.07/PR) incidence 11/139 (0.08) first-pass 121/139` |

The record at the previous head had 108/123 and 121/139 too, so the jump is not the round's. The likely cause is that the closing script's clone lacked those refs (inferred; its log is not on a ref I found). `objective_r12.py` asks for "every origin head and tag" and does not check it. Replace the values by `0.878` and `0.8705`, and the two `counts` by the lines above.
Carry: #3394

**Note: record: O2. `OBJECTIVE.json`, `injected` says the ledger prints `nothing`.** At the recorded roster `1f1cea284f` it prints `bugs injected 7 of 370 (confirmed 7, proposed-unconfirmed 0; original 0, external 0, unread 363)`. Put that line in place of `nothing`. The term stays without a value. The cause is probably the same as O1's (not traced).
Carry: #3394

**Note: record: O3. `FLOW-BOARD.md`, "first-pass fix-review yield 1/1" and "blocked-class mix none"** read the same bus refs and may be short for the same reason. Not re-run: write the state documents again from a clone that has those refs.
Carry: #3394

**Note: record: R1. The roster names 51 archive tags that do not exist yet.** None of the 51 new `archive/handoff/...` names is a tag on origin; all 51 branches are still there as heads. The citations hold only once the closeout has made the tags, so make and read back the tags soon after this merge.
Carry: #3394

**Note: body: P1. `tests / nightly-status` was red at `db46806189` and has no answer.** Its log: `setup-outcomes` cancelled and `slow` failed in the scheduled run 52873220992, at main `dfbf802`. It is not a required check. The log asks for the cause, or a proving run on main, by number.
Carry: #3394

## 1. The last review's notes

| note | in |
|---|---|
| H1, H2 | word for word |
| R1 | yes, reflowed; "yes to all three" stands once |
| C1, C2, C3, C4 | yes; C4 keeps the half sentence on hotfixes named otherwise |

## 2. What the closing script added

- **Delivery rows.** 5031, 5033 and 5034 name the right merges (`3e0d92e` twice, `34e557d`) and titles.
- **Roster.** Commit `0b81e24678` changes only branch names. Four retargeted citations read back against the branches: `r12-evaluation 15632f0f71`, `r12-fix-actuation-feedback-p1 d3cb080479f2` and `r12-fix-m2-p2 274e7467c4` are the tips; `r12-batch-b ae0c5f19` is in its branch's history.
- **`updated-for:`** is `34e557d261`, the merge of 5034, main's last product merge. Main has since taken 5032, delivery rows only.
- **OBJECTIVE.json.** Read back by running the commands again:

| figure | result |
|---|---|
| merges, window 178: 69 production, 92 machinery, 17 record | same |
| population: 240 levels, 28425 pairs | same |
| causes by hand: 167, 178, 16, 9; 265.2 per 100; 57 and 54 | same |
| first pass | wrong, O1 |
| the `injected` line | wrong, O2 |

  Regret, operation, product green and lead time were not run again. `operation.tsv` moves line numbers only.
- **Nothing of main goes back.** Every file of the delta outside this pull request's own diff equals main at `34e557d261`. The head merges into `b0e2612e2a` without a conflict; there the delivery changes are three added rows (5031, 5034, 5035).

## 3. The body

It names this head, and "touches nothing under `custom_components/`, `tests/`, `tools/` or `.github/`" is true. Its answers to run 52912209828, against the job logs:

| answer | log |
|---|---|
| fast 4/4: 352 s against 240 s; 204 and 213 s elsewhere | 352.1 s; 204.4 s (5034), 212.9 s (main at `3e0d92eee2`) |
| the harness is not in this diff; the cause is on the roster | true; the roster names it under R12-ONE-ENGINE |
| coverage: the probe read 38.1 s, over 35 s | 38.100 s |
| coverage-ratchet and `gate` follow from the others | true: no coverage artifact; `gate` names fast 4/4 and pr-contract |
| pr-contract asked for the two coverage answers | true, those two and no other |

"On a slow hosted machine" is an inference: that job's log has no speed probe.

## 4. Privacy

No path of a machine, no name but tvofi, no gendered pronoun and no opinion of a person in the delta's added lines. This was a search by pattern, not a reading of all 10,664 lines.

## 5. For the merge

**The full run of main at `34e557d261` (52924270128) was cancelled** when 5032 merged. Its replacement is run 52924545343 at `b0e2612e2a`; its log says `light: false`, and it was still running when I read it. That is the one to wait for. This pull request's own runs at this head were running too.

Not read here: the red history of the commits, beyond what the pr-contract log lists.
