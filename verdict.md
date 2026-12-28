Fix review: merge 426a32b2bf8bb49832cb018d68e6ab8ebc99a7fd

bus-nonce: b7eca035

## Scope and round
Delta adversarial fix-review (round 2) of `origin/handoff/r12-batch-v-strings` over
`09dab6118fe137d46f40faec6b2fcfbe5018dd7d..426a32b2bf8bb49832cb018d68e6ab8ebc99a7fd`
plus merge conflict resolution commit `09dab6118fe137d46f40faec6b2fcfbe5018dd7d`
(parents `dd6b2a7e02f77d6880abee4ad49caf75780fc0e9` and
`0e416f880c488d0d67600b2907b38a4f490a7830`, merge base
`4b559714ef6ed1d2aa1876036241ed89a947bfb3`). Live remote head re-verified at
`426a32b2bf8bb49832cb018d68e6ab8ebc99a7fd` against `origin/main`
`5316ce35843dce194572cc44c6ccf5796ab4b40a`.

## Findings
None in the reviewed delta (`09dab6118f..426a32b2bf`) or conflict resolution (`09dab6118f`).

Note: closure-under-scoped: `tests/entities.py` line 21549 flags `tests/deployment_shape.py` reaching 171/174 production files because `tests/closures.json` does not yet include Batch Q-AG's `setup_check.py`, `setup_history.py`, and `setup_page.py` (pre-existing in parent `dd6b2a7e02`, untouched by `09dab6118f` and `426a32b2bf`). Carry: dismissed: pre-existing in parent dd6b2a7e02 outside reviewed delta and repaired by pre-PR closure sync or closures-autofix

## Evidence
- `ev/head.txt`: head, base, merge parents, live remote verification.
- `ev/delta-and-merge-check.txt`: 3-way merge verification of `09dab6118f` against `git merge-tree`, full 7-file JSON key/placeholder/duplicate/label parity check, `features_freeze.py`, and clean `git merge-tree --write-tree origin/main HEAD`.
- `ev/test-runs.txt`: independent test and policy check results at `426a32b2bf8bb49832cb018d68e6ab8ebc99a7fd`.

RESULT reviewed_head=426a32b2bf8bb49832cb018d68e6ab8ebc99a7fd
RESULT delta_files=7
RESULT merge_conflicts_resolved=8
RESULT json_locales_checked=7
RESULT json_leaf_keys=2308
RESULT json_dropped_p1=0
RESULT json_dropped_p2=0
RESULT json_duplicate_keys=0
RESULT json_missing_keys=0
RESULT json_extra_keys=0
RESULT json_placeholder_mismatches=0
RESULT config_flow_steps_passed=1339/1339
RESULT setup_check_passed=302/302
RESULT assistant_passed=217/217
RESULT guard_pins_passed=668/668
RESULT structure_ratchet=PASS
RESULT features_freeze=HOLDS
RESULT comment_ratchet=OK
RESULT policy_lint_errors=0
RESULT tmp_paths_refused=0
RESULT ref_privacy_refused=0
RESULT merge_tree_origin_main_rc=0
