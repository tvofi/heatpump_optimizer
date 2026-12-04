Fix review: merge dc6b41f24298f227295f7bafbea06983174aee24

bus-nonce: ac5c56c9db367f7dd49748ae2457133b

## Findings

- Follow-up: the open question from the previous round still stands. The relayed ruling asks for "the smallest width passing the per-scenario check" and also recommends 0.002 kW. Measured across four kernels, those two halves disagree. The head keeps the design's 0.002 kW, and the body records this as `pending owner confirmation`. The width comes from the approved design, so it is not a departure under step 15. Carry: dismissed: the owner decides it in the approving review on this PR, and the body already surfaces it as pending owner confirmation

## Notes

Note: stale-body: the body's `## Head` section names b13edd5ae4 as the latest merge, but the head is dc6b41f242 (the `ci: merge main` ledger merge). Its structure figures (17039 / 21792 "equal the recorded budget") predate the two ledger merges; the budget now records class_excess_loc 17028 and module_excess_loc 21787, and `tests/structure.py` passes at the head. Carry: dismissed: paperwork on this PR's body, not code; the figures only moved down through ledger merges

## Evidence

Round: third (a delta over the merge verdict at edd89737487f2518dc072aa64bad70a599e41f1a). `review_carry.py edd8973748 dc6b41f242` printed FRESH-REVIEW, because b13edd5ae4 is a hand-resolved merge (ev/review_carry.txt).
RESULT resolution: `git show --remerge-diff b13edd5ae4` (ev/resolution_b13edd5.diff) shows one content conflict in tests/features_plan.py. It is resolved as a pure union: this PR's descent-threshold section is kept, then main's R11-SEAM-solver-coopt section, with only the closing `)` and a blank line restored. The other change is structure_budgets.json `recorded_at`. dc6b41f242 is a ledger-driver merge with no remerge diff; both budget rows moved down only (17029->17028, 21790->21787).
RESULT own diff unchanged: the PR's production diff (custom_components, merge base to head) is byte-identical at edd8973748 and dc6b41f242. Its tests/features_plan.py and tests/stress.py diff lines are identical too.
RESULT main's code under the fix: main brought 13 custom_components files between the two heads, including optimizer.py's R11-SEAM-solver-coopt descent arms (`_lowest_arm`, `branch_descents`). Those changes route each descent arm separately, which could change what the descent's capacity term reads. Re-measured at this head on every kernel (ev/kernels_g2.txt, `cloud-setup.sh --kernels`, ev/g2_probe.py from the previous round's evidence): hard/softplus at 0.002 is SkylakeX 3704/2120 = 0.572, Haswell 3172/1992 = 0.628, Sandybridge 2976/2248 = 0.755, Nehalem 3462/2070 = 0.598, red on none. These equal the body's table and the previous round exactly. At 0.0005, Haswell reads 0.917 and Sandybridge 1.096, matching the body.
RESULT features_plan at head: ALL 113 FEATURE CHECKS (PLAN SEAM) PASSED on SkylakeX, Haswell and Sandybridge (ev/kernels_features_plan.txt; the wrapper hit this seat's 235 s timeout before Nehalem) and on Nehalem run alone (ev/features_plan_nehalem.log, rc=0).
RESULT mutant at this head (git archive copy, optimizer.py:4267 batch operand `DESCENT_HINGE_KW if descent else None` -> `None`, Haswell): the (g2) probe reads hard=3172 soft=3172 ratio=1.000 and fails the 0.9 bound (ev/mutant_batch_operand.txt). features_plan fails 2 of 113 ("the scored capacity term keeps the hard threshold ...", "the objective twins agree row for row ...") with rc=1 (ev/mutant_batch_operand_features_plan.log). The fix's removal is detected.
RESULT version: the three-dot diff touches no VERSION, manifest, RELEASE_NOTES or claim file.
RESULT structure: `python3 tests/structure.py` at the head: STRUCTURE RATCHET PASSED.
RESULT merge-tree: `git merge-tree --write-tree origin/main dc6b41f242` rc=0 (ev/merge_tree.txt). The roles diff from the merge base to main is empty.
RESULT CI: `merge_train.py classify dc6b41f242 --pr 4070` reads `GREEN dc6b41f24298f227295f7bafbea06983174aee24 pending: none red: none` (ev/classify.log). The only red check-run, `tests / nightly-status`, is outside the `owed-reds` set and owes no answer.
RESULT harness: no finder's harness is named. stress (g2) is the instrument, and g2_probe.py is the previous reviewer's driver of stress.py's own build_case.
