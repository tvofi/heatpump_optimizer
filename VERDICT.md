Fix review: merge 76746dc12f2a1d9b114e79d6491fced9455dad2e

bus-nonce: b8feaaf85ccd5ac84510d6428bd40728

## Review scope

A later review round over the reviewed head 2b5e6275251debe0177140d413fe558453eec59e, with scope `delta` from the review packet. Across that delta the PR adds four commits of its own: a25ac2e5bf (pins the ten survivors), 536c3d1b03 (comment split), 169727c00e (routes 37 rows) and 1d4875c50a (routes 47 rows). The rest of the delta is merges of origin/main. Nothing under `custom_components/**` or `www/**` changes, so the review is not widened. No D12 combination matrix is owed, and no kernel run applies.

## Findings

- Residual: none. Each of the ten survivors in the previous verdict is now killed by the check the block named. Carry: dismissed: previous block resolved at this head, nothing left to hand on

## Evidence

- RESULT previous block: I re-ran all 31 hand mutants from the earlier verdict (`ev/spec1.json`, `ev/spec2.json`) at this head with `tools/audit/seat/mutant_run.py --spec ... --cmd "python3 ev/driver.py"`. 31 are KILLED and NULL SURVIVED (`ev/spec1.log`, `ev/spec2.log`).
- RESULT kill reasons (`ev/reasons.log`): each of the ten previous survivors fails the intended check.
  - `group_anchor_off`, `issue_anchor_off`, `debt_anchor_off`, `nonstr_owner_off` and `triage_nondict_off` fail "every accepted gap and survivor row is owned and dated ...". This is the new trailing-text grammar rows, the non-string owner row and the non-dict triage row.
  - `fetch_fail_off` fails "the nightly routing step's live roster list ...". This is the new failing-fetch arm.
  - `routing_cli_off`, `cli_today_invalid_off`, `report_overdue` and `suggest_live_off` fail the new check "the --routing board read prints the summary, proposals and expiries, and exits 1 on a refusal and 2 on a bad date".
- RESULT driver at the head: 7 checks ok, `DRIVER: 0 red`.
- RESULT routing rows (`ev/rows-check.txt`):
  - At the head, `tests/mutation_survivors.json` holds 262 rows, the same key set as main 11409a606b. No main row differs in any field other than `owner`.
  - Against fdf34dff, 16 rows are gone (sysid.py 9, snapshots.py 4, thermal_model.py 3), as main deleted them. This matches the body.
  - All 47 rows that were unowned at fcb2c22169 now carry exactly `mutation_table.suggest_owner(anchor, None)`: `debt:D3-s3` 22, `debt:D3-s1` 16, `debt:D3-s2` 9.
  - No other row changed from fcb2c22169 to the head.
- RESULT figures:
  - Null control at fcb2c22169: `--routing --today 2026-12-09` prints `262 open, 215 routed, 47 unrouted (47 past 3 d), 68 gap, 0 gap unowned, 0 gap past due` (`ev/routing-nullctl-fcb2c22169.txt`). This matches the body.
  - At the head it prints `262 open, 262 routed, 0 unrouted (0 past 3 d), 68 gap, 0 gap unowned, 0 gap past due`, rc 0 (`ev/routing-head.txt`). This matches the body.
  - The `231 open` figures sit in the body's preserved previous-head section, so they were not re-derived at this head.
- RESULT merge: `git merge-tree --write-tree origin/main(436c55a491) 76746dc1` exits rc 0 with `LEDGER-MERGE: resolved tests/closures.json` (`ev/merge-tree.txt`). On the merged tree, `--routing --today 2026-12-09` prints the same 262/262/0 line, rc 0 (`ev/routing-merged.txt`), so main's newer commits add no unrouted row.
- RESULT vacuous probe: `vacuous_probe.py --head 76746dc1 --base 11409a606b --body BODY` prints `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0` (`ev/vacuous.txt`).
- RESULT CI: `merge_train.py classify 76746dc1 --pr 4130` prints `GREEN 76746dc12f2a1d9b114e79d6491fced9455dad2e pending: none red: none`, rc 0, read at the start and again before the verdict (`ev/classify.txt`). The live PR head over REST is 76746dc1. `tests / nightly-status` is red in the packet digest but is not in the `owed-reds` set, so it owes no `## Red checks` answer.
- RESULT packet: `review_packet.py` refused `head-ready` because classify could not be read over GraphQL (403). Classify over REST reads GREEN, as above.
- RESULT untouched: no change to VERSION, the manifest, RELEASE_NOTES, any golden fixture, any claim file or any `*_budgets.json` in this delta.
