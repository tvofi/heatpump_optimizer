Fix review: merge 95597f0afe05b91950ff6a99cd2182fc930971d4

bus-nonce: ea7141f2ac1822e1b4e90f4989e066f2
pending-ci: gate (classify: WAIT 95597f0afe05b91950ff6a99cd2182fc930971d4 pending: gate red: none; every required check queued since ~08:36Z, polled to 09:09Z)

Round 2 (later round, delta scope over the reviewed head f6138b17fa03dc6ac94b87d711cf28dccc5cca0a). Head measured: 95597f0afe05b91950ff6a99cd2182fc930971d4 (the PR's live head by the REST pulls API); merge base with main 6ece58f66ebfe19fca2fc3d76ff3616821c59c79; `dev/governance/roles/` unchanged on main since the merge base.

## Evidence

- RESULT delta: the delta is one commit, a merge of origin/main 6ece58f6 into f6138b17; `review_carry.py f6138b17 95597f0a` prints `CARRY` (0 of 1 branch-only commits non-merge) (ev/review_carry.txt). The head's tree 1c921a5e equals `git merge-tree --write-tree f6138b17 6ece58f6` exactly, so the resolution is git's own; the only driver-resolved path is `tests/structure_budgets.json` (`LEDGER-MERGE: resolved`, main's value plus both deltas).
- RESULT scope: main's production delta (coordinator, draw_range, ledger, notifier, optimizer, payload, sensor, wood_fuel, card) touches none of this PR's files (`sysid.py`, `button.py`, translations) and no symbol the PR changed; no widening owed.
- RESULT ratchet: three-dot vs main, `class_excess_loc` 16973 -> 16942, `max_method_loc` 373 -> 361, `module_excess_loc` 21516 -> 21505: decreases only, the same -31/-12/-11 judged earned at round 1 (ev/threedot_budgets.diff). `tests/structure.py` at the head: `STRUCTURE RATCHET PASSED` (ev/structure_head.log).
- RESULT tests: `tests/features_model.py` at the head (PYTHONPATH=tests/hastub): `ALL 97 FEATURE CHECKS (MODEL SEAM) PASSED` (ev/features_model_head.log).
- RESULT mutation-proof: `sysid.py:2826` predicate's `and reason.key in ARM_REFUSAL_KEYS` deleted at the head: `tests/features_model.py` rc=1, `1 of 97 FEATURE CHECKS (MODEL SEAM) FAILED` on the refusal predicate's domain check; restored (ev/mutant_boolop_2826.log).
- RESULT vacuous-probe: `VACUOUS-PROBE: PASS -- 3 changed production file(s); rule A 0, B 0, C 0 (11 line revert(s), 0 hand-owed)` (ev/vacuous_probe.log).
- RESULT merge: `git merge-tree --write-tree origin/main 95597f0a` rc=0 (origin/main is 6ece58f6, the merged parent) (ev/merge_tree_main.txt).
- RESULT version: `VERSION`, `manifest.json` and `RELEASE_NOTES.md` are absent from the three-dot diff.
- RESULT prior findings: round 1's two residuals stand as routed (R11-D12-CAUSE-LANGUAGE-POLICY; the `.2f` precision survivor dismissed); the main merge touches neither `store.py` nor `pump_arbiter.py`'s cited lines nor `sysid.py`.
- RESULT D12 and step 16: unchanged by the delta (no production line of this PR moved).
- RESULT claims: `tests/env_drift.py --all` at the head rc=0, `NO UNCLAIMED DRIFT: 56 scenario(s) checked against origin/main`, `NO STALE FIXTURE: 56` (ev/env_drift.log); the claim-file and golden lines in the delta are main's own, carried by the merge.
- RESULT CI: `merge_train.py classify 95597f0a --pr 4219` printed `WAIT ... pending: gate red: none` from 08:36Z to 09:09Z; the check runs at the head were queued (only `prelude` and one `cancel-superseded` completed, success). No red read. Owed-reds set: `tests / coverage`, `tests / coverage-ratchet`, `tests / fast (3.14)`, `tests / mutation`, `tests / typing`, `validate / validate-hacs`.
- RESULT packet: `review_packet.py render` refused `head-ready` because its live-head read uses GraphQL, which this session cannot reach; the live head was re-read by the REST pulls API as 95597f0a.
