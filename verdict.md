Fix review: merge cef803483c87fc496c55b28583b65e78b37eca28

bus-nonce: 8be245faeabc2f4f4a687a3c3ae9e711
pending-ci: tests / closures, tests / coverage, tests / mutation

## Scope

Round: a later round over the reviewed head c9c2ead7ee7421dc4ba15ed8860350117b99c1b6 (merge verdict), scoped to the delta (fix-review.md step 12; packet `## Review scope: delta`). `review_carry.py` reads FRESH-REVIEW because 505c2227 is a hand-resolved merge of origin/main 5c7dbfa9 (v10.4.5 stamp). The delta is 505c2227 (resolution), 6f6b93e7 (structure re-record) and cef80348 (update_pr merge; its tree equals 6f6b93e7's, abb9f060). The branch's own diff, compared file by file on +/- lines between `git diff 2c6ade6f...c9c2ead7` and `git diff 5c7dbfa9...cef80348`, differs in exactly three files: tests/golden/claimed_drift.txt, tests/golden/config_flow.json, tests/structure_budgets.json (ev/branch_diff_compare.txt). The file set is unchanged (32 files) and no production (custom_components/) line of the branch's diff moved, so nothing widens. The previous verdict's one finding (a dismissed proof-line note) needs no resolution.

## Raise (restated for the orchestrator, mandate 6893738184)

- class_excess_loc: main 5c7dbfa9 recorded and measured 16804, head measured and recorded 16805 (+1). The +1 is ThermalParameters 947 -> 953 LOC (the branch's `buffer_room_temp` property, 39 -> 40 methods) net of HeatPumpOptimizerCoordinator 7522 -> 7517 (ev/structure_main_5c7dbfa9.txt vs ev/structure_head.txt).
- module_excess_loc: main 21524, head 21539 (+15), the same +15 the prior rounds reviewed.
- max_class_loc: main 7522, head 7517 (-5, a lowering).
- Every other row equals main's record; `python3 tests/structure.py` at the head prints `ok` on all three rows at equality, rc=0. The ledger driver's sum (16802) was below the merged-tree measurement; 6f6b93e7 re-recorded to the measurement, not past it.
- `python3 tools/audit/archscore/score.py --diff 5c7dbfa97ddc23cdb91d9c6f0ade8e4ba96013e3` at the head: `Architecture score: dS +0.0012 IMPROVES` (coord_footprint 2488 -> 2486), matching the body's line (ev/archscore.txt).

## Evidence

- Conflict resolution 505c2227 (ev/remerge_505c2227.diff): the claim driver printed `MERGE-CLAIM: refused tests/golden/claimed_drift.txt` (main's stamp deleted its config_flow line, the branch rewrote it); the resolution is main's file plus one line. `diff <(git show 5c7dbfa97d:tests/golden/claimed_drift.txt) tests/golden/claimed_drift.txt` at the head prints only the added config_flow line; `claims-for: 10.4.5` equals VERSION 10.4.5. structure_budgets.json and closures.json: `LEDGER-MERGE: resolved` by the driver.
- Golden: `PYTHONPATH=tests/hastub python3 tests/golden.py --only config_flow` at the head: `ALL 1 GOLDEN SCENARIOS UNCHANGED`, exit=0 (ev/golden_config_flow.txt). Null control: with main 5c7dbfa9's config_flow.json in place, `DIFF config_flow`, `1 of 1 GOLDEN SCENARIOS CHANGED`, exit=1 (ev/golden_null_control.txt); restored.
- Option counts re-derived (ev/find_setting_options.txt), parsing both fixtures' find_setting `setting` select: plain 214 -> 215, seeded 241 -> 242; added only `building/buffer_room_temp_entity` in each, nothing removed, existing order kept. Equals the claim's restated figures.
- `python3 tests/env_drift.py --all` at the head: `CLAIMED config_flow: 5 leaves moved`, `NO UNCLAIMED DRIFT: 56 scenario(s)`, `NO STALE FIXTURE: 56 committed fixture(s)`, exit=0 (ev/env_drift_all.txt).
- vacuous_probe (round note R11-RCA-MUTATION-VACUOUS), base 5c7dbfa9, live body: `VACUOUS-PROBE: PASS -- 9 changed production file(s); rule A 0, B 0, C 0 (15 line revert(s), 0 hand-owed)` (ev/vacuous_probe.txt).
- Targeted mutant (reviewer-built): thermal_model.py:814 `ThermalParameters.buffer_room_temp` reduced to `return self.tank_room_temp` (probe ignored): tests/features_model.py 9 of 197 FAILED, including the 144-row D12 matrix check; baseline 197 PASSED (ev/mutant_baseline.txt, ev/mutant_buffer_room_temp.txt); restored.
- VERSION, manifest version, RELEASE_NOTES.md: `git diff 5c7dbfa97d...cef80348` over those paths is empty (ev/version_check.txt).
- Merge with main: `git merge-tree --write-tree origin/main cef80348` exit=0 at origin/main 31acef60 (ev/merge_tree.txt).
- PR head read back by REST: cef803483c87fc496c55b28583b65e78b37eca28.
- CI: `merge_train.py classify cef80348 --pr 4154` polled from 10:53 to 11:26 UTC, every read `WAIT cef803483c87fc496c55b28583b65e78b37eca28 pending: gate red: none` (ev/classify.txt). Live check runs at 11:26 UTC (ev/check_runs.txt): tests / closures, tests / coverage, tests / mutation in progress; tests / fast (3.14) shards, tests / typing, tests / browser, tests / closure-scope, arch-score, governance / env-matrix, policy-docs, validate-hacs, hassfest and the rest success; budget-raise-gate red (the raise approval, which follows this verdict); tests / replay red, outside the `merge_train.py owed-reds` set (ev/owed_reds.txt), so neither answered nor a block. Heavy runs (gate, mutation table) cited from CI, not re-run.

## Findings

- Note: figure-stale: the body's `## Raise justification` says main's recorded max_class_loc is 7517 and "every other row equals main's"; main 5c7dbfa9 records and measures 7522, so the branch lowers it by 5. Body paperwork; the budget file itself equals the merged-tree measurement. Carry: dismissed: body figure only; the recorded budget is correct and lower than main's
