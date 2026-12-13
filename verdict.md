Fix review: merge a7a566c4ebbff11c139cc8dc15d5e85da292334b

bus-nonce: b65df40a37e805e295808af803ea0001
pending-ci: gate

## Scope

Delta re-review (fix-review.md step 12; packet `## Review scope: delta` over 1ace291d7b). At least the third round: earlier verdicts at 81b547365806 and 1ace291d7b. The delta is a merge of origin/main 2c6ade6f (#4252, #4179). Once main's own changes are taken out, the resolution differs from git's automatic merge in exactly one file: `git merge-tree --write-tree 2c6ade6f 1ace291d` (ledger driver: `LEDGER-MERGE: resolved` for structure_budgets.json and closures.json) differs from a7a566c4's tree only in `tests/structure_budgets.json`, with `class_excess_loc` 16815 -> 16812 and `recorded_at` changed (`ev/resolution_vs_automerge.txt`). The delta changes no production code of the PR's own, so the review is not widened.

Raise: no-payment-exists -- measured at this head against origin/main 2c6ade6f (`python3 tests/structure.py` at both, `ev/structure.txt`, `ev/structure_main.txt`): `class_excess_loc` 16811 -> 16812 (+1; main's recorded budget is 16814, so the recorded row falls by 2 against main) and `module_excess_loc` 21530 -> 21565 (+35). These are the +1 and +35 that the previous verdict justified at 1ace291d7b (16825 -> 16826, 21533 -> 21568), and main's merge leaves both deltas unchanged. `max_class_loc` is 7529 at both main and the head, so it is not raised. The previous verdict's payments (1)-(12) and its hunt for a missed payment stand: the delta adds no code.

## Evidence

- RESULT structure at head (`python3 tests/structure.py`, rc 0): `class_excess_loc=16812`, `max_class_loc=7529`, `module_excess_loc=21565`, each `ok` against its recorded budget. Every recorded budget equals the value measured at the head.
- RESULT budgets vs origin/main (`ev/main_budgets.json`): the only rows that differ are `class_excess_loc` 16814 -> 16812 and `module_excess_loc` 21530 -> 21565, plus `recorded_at`. No row other than the justified +35 rises above main's value. Main's tree measures 16811 / 7529 / 21530, and structure.py on main reports `1 STRUCTURE BUDGET(S) IMPROVED AND NOT YET RECORDED` (its 3-line class headroom). That headroom is why the driver's sum of 16815 overshot and 559c4ba6 records the measured 16812. Earned by the tree, not by the instrument.
- RESULT claim files: `git diff 1ace291d a7a566c4 -- tests/golden/claimed_drift.txt tests/golden/card_claimed_drift.txt tests/golden/config_flow.json` is empty. The branch's `config_flow` claim is unchanged and main's merge did not touch the file. `env_drift.py --claims-only origin/main`: `claims hygiene: origin/main ok`.
- RESULT VERSION, manifest and RELEASE_NOTES: no diff against origin/main.
- RESULT `git merge-tree --write-tree origin/main a7a566c4`: rc 0, no conflict. merge-base = origin/main = 2c6ade6f.
- RESULT vacuous_probe (proto/vacuous-probe) at a7a566c4 against base 2c6ade6f with the live body: `FAIL -- rule A 0, B 0, C 9`. Each of the 9 C lines is a coordinator.py site the body already records as KILLED, but at the old line numbers. Main's #4179 added 13 lines above them, so every site moved by exactly 13: 1232->1245, 3349->3362, 5311->5324, 5346->5359, 5348->5361, 5366->5379, 5367->5380, 5374->5387, 5392->5405. Against its prior base f5c94d305a, the same probe at 1ace291d with the same body prints `PASS ... C 0` (`ev/vacuous_probe_prior.txt`). I re-ran all 9 reverts at this head, each applied alone to the probe's spec text (`ev/vacuous_spec.json`) and then restored. Each is KILLED by `PYTHONPATH=tests/hastub python3 tests/features_inputs.py` (1 to 8 of 96 checks failed; `ev/mut_shifted.txt`). The unmutated head passes: `ALL 96 FEATURE CHECKS (inputs) PASSED`. Not mutation-vacuous.
- RESULT owed reds (`merge_train.py owed-reds`, `ev/owed_reds.txt`) and live check-runs at the head (`ev/checks.txt`): the one completed red is `budget-raise-gate / budget-raise-gate`. It is the raise's approval, which comes after this verdict and is answered by the Raise line above, as at 1ace291d7b.
- RESULT CI wait: `merge_train.py classify a7a566c4ebbff11c139cc8dc15d5e85da292334b --pr 4175` polled 07:39Z-08:10Z, at least 60 s apart; every read was `WAIT a7a566c4ebbff11c139cc8dc15d5e85da292334b pending: gate red: none` (rc 3), so the verdict carries `pending-ci: gate`. Still in progress at 08:09Z: tests / fast (3.14, 3/4), tests / coverage, tests / closures, tests / mutation. PR head re-read at 08:10Z: still a7a566c4.
- RESULT prior findings: none of them is broken by this delta. The resolution touches only the ratchet record.

## Findings

- Note: stale-figure: after the merge of main 2c6ade6f, the body's LINE_REVERT records cite coordinator.py line numbers that are 13 lines short (`coordinator.py:1232` ... `:5392`). As a result, vacuous_probe rule C cannot match them and prints 9 UNMEASURED lines. I re-measured all 9 at a7a566c4 and each is KILLED by tests/features_inputs.py. Only the body figures are wrong, so this is paperwork, not a code defect. Carry: dismissed: a body line-number shift caused by main's merge; every mutant re-measured KILLED at this head (ev/mut_shifted.txt)
