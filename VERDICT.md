Fix review: merge 3d2f5634ec7b3d012502534c59b08d1776201c2c

bus-nonce: 872615e6031d9ff7ddcf4b6e7f3af0b9

## Scope

Round: delta review after the merge verdict at 6015337d7d9317589bf0663adea2ddaff277f531 (comment 7404860850). `review_carry.py 6015337d 3d2f5634` reads FRESH-REVIEW: the PR's own diff moved. The delta is fd22f7a1aa (production: `_arm_state` in optimizer.py, and the `_publish_breach_reports` breach rewritten as one `np.max(..., initial=0.0)` to pay for it), 5ee95b2fcd (its tests in tests/features_plan.py), the structure re-record, the mutation-ledger pin deletions, closures re-records and the main merges. The production delta is in scope, so this round re-reads that code in full; nothing else under custom_components/ moved apart from main's own changes.

## Evidence

- Head: 3d2f5634ec7b3d012502534c59b08d1776201c2c, re-read from the PR API just before this verdict (ev/HEAD.txt).
- Merge with main: `git merge-tree --write-tree origin/main 3d2f5634` rc=0, no conflict (ev/merge-tree.txt).
- Role contracts current: `git diff $(git merge-base origin/main HEAD)...origin/main -- dev/governance/roles/` is empty.
- CI: `merge_train.py classify 3d2f5634 --pr 4014` exit 4, `APPROVAL-OWED ... 2 budget raise(s), first tests/ci_budgets.json: script_runs_full_case_pr: 78 -> 80 ... tvofi's approval is on 6015337d7d93, not this head` (ev/classify.txt). The only red is the budget raise's approval, which follows this verdict, so the head is judged GREEN. The packet's digest shows `gate` and `budget-raise-gate` red and every other required context green.
- Mutation proof (step 1): I ran these myself, each on a `git archive` copy of the head with `PYTHONPATH=tests/hastub python3 tests/features_plan.py`:
  - Control M0 (unmutated): `ALL 114 FEATURE CHECKS (PLAN SEAM) PASSED`, rc=0.
  - MA: `_arm_state`'s setter leaves the fraction alone (`opt._space_avail, opt._dhw_requirement = state[:2]`), which is the leak the PR fixes. KILLED: `2 of 114 FAILED`. Red checks: "each descent arm starts from the solve's entry ... combi hot-water fraction" and "a branched combi solve keeps the shipped arm's hot-water fraction".
  - MB: the shipped-arm restore `_arm_state(opt, shipped.kept)` deleted. KILLED: `3 of 114 FAILED`.
  - MC: `arm_through`'s `kept` drops the fraction (`(..., None)`). KILLED: `1 of 114 FAILED`, published None.
  - Logs: ev/mutant_M0.txt, ev/mutant_MA.txt, ev/mutant_MB.txt, ev/mutant_MC.txt.
- CI's mutation lane is green at this head. It pinned the new sites under `killed_by`: `_arm_state` GUARD_OFF 16dd27e4 and RETURN_DEL 573e7189 by tests/features_plan.py, plus the `combi_dhw_fraction`/`recount_dhw` and `get_current_action` sites. So the two "Unpinned sites" the body left to mutation-autofix are now pinned.
- Breach rewrite equivalence: I re-derived this independently (ev/breach_equivalence.txt). `max(clip(gap,0))` and `np.max(gap, initial=0.0)` agree on [], all-negative, mixed, NaN-led, NaN-trailing, +inf, -inf, [0.0] and [3.0]. The one representational difference is a gap of exactly [-0.0]: old 0.0, new -0.0. They compare equal, and IEEE subtraction of equal finite operands yields +0.0, so a real bounds-minus-plan gap does not produce it. The pre-existing value pin dd84d80c (tests/guard_pins.py) still holds the line. Deleting the two ledger pins on the removed `if steps > 0:` guard is correct, because the guard no longer exists.
- Class read (step 6): the claim's set is "what a descent arm leaves". Every write of arm state in optimizer.py is to `_space_avail`, `_dhw_requirement` or `_combi_dhw_fraction` (grep of `opt._*`/`self._*` assignments: lines 339, 480-521, 2073-2074, 4169-4189, 5145/5160 outside the arm path, 5886-5887 before `_lowest_arm`). `_arm_state` carries exactly these three, so no other seam is open. Production reach is none today (a combi store forces a throttling valve, so `_first_solve_branches` refuses the branch), as the body states. The checks force `branch_descents=True` to reach it.
- Architecture (step 15): one helper replaces four hand-kept tuple copies at the seam that owns the arm's state. This is sound and agrees with the body's rejected alternative.
- Budgets (step 14): structure caps only go down (class_excess_loc 17011 -> 16995, module_excess_loc 21676 -> 21671); `tests/structure.py` at the head reads STRUCTURE RATCHET PASSED. ci_budgets `script_runs_per_push` 66 -> 68 and `script_runs_full_case_pr` 78 -> 80 is the +2 per seam script that tests/features_inputs.py costs, unchanged in kind from the raise the owner approved at 6015337d. Main's merge moved only the base it sits on (64->66 / 76->78 there). The approval is re-owed at this head (classify APPROVAL-OWED).
- Claims (step 4): `tests/env_drift.py --claims-only origin/main` reads `claims hygiene: origin/main ok`. The claim file holds this PR's five `coord_*` `split_method` claims; #4013's expired `config_flow` claim is dropped by the stamp's one-claim-per-diff rule. I did not re-run the full `env_drift.py --all`; I cite CI's gate for it (the gate's only red is the approval).
- VERSION, manifest.json and RELEASE_NOTES.md are untouched in the three-dot diff (step 5).
- Finder's harness (step 2): the packet names none for this delta. The leak is measured by the two tests/features_plan.py checks the fixer added; I re-ran those under my own mutants above. I did not re-derive the body's tie figure (objective 86.04671824154298, fractions 0.08415919472984276 / 0.08580012519038048). On this host the same check printed fractions 0.0835774... / 0.0858274... and 0.0973269... / 0.0981903..., a kernel- or host-dependent difference with the same shape: the last arm's fraction differs from the shipped arm's.
- Owed reds: `merge_train.py owed-reds` names coverage-ratchet, fast, mutation, typing and validate-hacs. All are green at this head, so no `## Red checks` answer is owed by this round.

## Findings

none
