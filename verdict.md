Fix review: merge 3aa5b90e179823deefffdde8253a921d80c270fe

bus-nonce: 87250cb2ca51597a04e4d3384fb6faa4
pending-ci: gate

Round: fifth review of #4154, a later round over the reviewed head a2453ea7bdbba914d4f27fb772c869ece7d13eaa (delta scope, fix-review.md step 12). Earlier verdicts: merge at d1863a2e, merge at 663a1805, blocked head-moved at e2dbc43c, blocked red-head at db756d99, blocked red-head at a2453ea7. The PR's own diff is unchanged since d1863a2e apart from structure-budget baselines that moved with main, so no re-cut is owed for the code.

## Evidence

- RESULT head: the live REST head `pulls/4154 .head.sha` is 3aa5b90e179823deefffdde8253a921d80c270fe, the dispatched head (ev/HEAD.txt). `review_carry.py a2453ea7 3aa5b90e` prints FRESH-REVIEW, because the range holds hand merges (0ddfe466 by hpo-fixer, a48e5ef7 and 3aa5b90e by tvofi). So I reviewed the delta. `git diff $(merge-base)...origin/main -- dev/governance/roles/` is empty.
- RESULT delta: the own three-dot diff at a2453ea7 (base 30fe9f94) and at 3aa5b90e (base 3fe682eb) have identical added and removed lines, except the tests/structure_budgets.json baselines, which moved with main (ev/own-diff-delta.txt). class_excess_loc 16928->16929 became 16983->16984, and module_excess_loc 21478->21493 became 21557->21572, so the raise stays +1 and +15. max_class_loc 7587->7582 became 7582->7577, so it stays -5.
- RESULT merge resolution: `git merge-tree --write-tree a2453ea7 3fe682eb` exits 0 with the drivers' `resolved` markers for structure_budgets.json, claimed_drift.txt and closures.json. Its tree differs from the head's tree in one line only: max_class_loc 7582 (the driver's) against 7577 (the hand merge's). 7577 is main's 7582 minus the PR's own -5, and `python3 tests/structure.py` passes at the head (ev/merge_tree.txt, ev/checks_head.txt).
- RESULT widening (step 12): main's production delta 30fe9f94..3fe682eb touches 22 files under custom_components/, including optimizer.py, thermal_model.py, sysid.py, valve_store.py and coordinator.py, which this PR also changes. None of its changed lines names `tank_room`, `buffer_room`, `room_temp`, `_buffer_charge_ceiling` or `ua_tank`. The set of `tank_room|buffer_room` reader lines under custom_components/ is identical at a2453ea7 and at 3aa5b90e (same md5 over the line texts, same per-file counts), so main added no reader that bypasses the buffer room. No widening is owed.
- RESULT checks at head (ev/checks_head.txt): tests/features_model.py `ALL 165 FEATURE CHECKS (MODEL SEAM) PASSED`; tests/features_inputs.py `ALL 52 FEATURE CHECKS (inputs) PASSED`; tests/structure.py `STRUCTURE RATCHET PASSED`. `cloud-setup.sh --kernels env PYTHONPATH=tests/hastub python3 tests/features_model.py`: `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none`.
- RESULT mutation (step 1, ev/mutants.txt): at this head, each of optimizer.py:1376, :3815 and :6234 with `buffer_room_temp` changed to `tank_room_temp` is killed. 2, 2 and 3 of 165 checks fail: the live buffer-room probe census, the AST follow-set check, and at :6234 also the 60 °C charge-ceiling check. Each fails for the reason the fix states. The line numbers match the body's `## Head` PROOF lines. The rest of the mutation proof stands from d1863a2e and 663a1805 over the same own diff.
- RESULT vacuous probe (round note): `VACUOUS-PROBE: PASS -- 8 changed production file(s); rule A 0, B 0, C 0 (12 line revert(s), 0 hand-owed)` (ev/vacuous_probe.txt).
- RESULT goldens (step 4): `GOLDEN_MODE=drift python3 tests/env_drift.py --all 3fe682eb` prints `NO UNCLAIMED DRIFT: 56 scenario(s)` and `NO STALE FIXTURE: 56 committed fixture(s)`, rc 0 (ev/env_drift.txt).
- RESULT version (step 5): VERSION, manifest.json and RELEASE_NOTES.md have no change in the three-dot diff (ev/version.txt).
- RESULT merge (step 13): `git merge-tree --write-tree origin/main 3aa5b90e` exits 0 against origin/main 3fe682eb, which is the head's own main parent (ev/merge_tree.txt).
- RESULT body head (step 7): the body's `## Head` names 3aa5b90e as the merge of code head 0ddfe466 with origin/main 3fe682eb. It measures at 0ddfe466, and this delta adds only the main merge.
- RESULT D12 matrix and budget-raise payments: judged at d1863a2e over the same own diff, unchanged.
- RESULT previous finding: a2453ea7 was blocked on main's governance / instrument-self-tests red. The body records it as cured on main by hotfix #4209, and this head merges main 3fe682eb. CI at this head decides it: see the classify line.
- RESULT CI wait: classify polled from 21:39Z to 22:08Z and still prints `WAIT 3aa5b90e179823deefffdde8253a921d80c270fe pending: gate red: none` (ev/classify_log.txt). At the last read (ev/checks_live.txt), these owed contexts were queued or in progress: gate, tests / closure-scope, governance / env-matrix, tests / mutation, and codeql / Analyze for javascript-typescript and python. governance / instrument-self-tests was queued. tests / nightly-status is red, and it is outside the owed set.
- RESULT owed reds (step 11): ev/owed_reds.txt is the set. budget-raise-gate is the raise's owner-approval point, which follows this verdict. Live checks at read: ev/checks_live.txt. Classify history: ev/classify_log.txt.
- review_packet.py refused `head-ready` because classify was unreadable through GraphQL (HTTP 403 in this session). I read the live checks through REST and ran classify directly.

## Findings

- Note: stale-body: `## Merge` and `## Raise justification` quote the structure_budgets figures against main 513331e0b9 (16985->16986, 21559->21574, 7584->7579), and the head now sits on main 3fe682eb (16983->16984, 21557->21572, 7582->7577). The deltas are the same. Carry: dismissed: paperwork; the deltas are unchanged and the train re-proves on current main
