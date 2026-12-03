# BLOCKED: fixer-r11-carry-predict (PR #4062)

Question: pr-contract runs the head's tools/audit/carry_audit.py against the base's tools/audit/seat/roster_lib.py (pr-contract.yml "Restore the check source from the base commit" pins roster_lib.py; the carry step's comment says so). So `carry_audit.GROUP_TOK`'s use of `roster_lib.GROUP_NAME` (round 1 of this PR) fails at every head with `AttributeError: module 'roster_lib' has no attribute 'GROUP_NAME'` (job 144615629031 at 381bed1abd). `pr-contract / pr-contract` is in `merge_train.py owed-reds`, and `ci_predict.py` predicts it red at e17c60aa60 (`GRADER carry_audit.py check ... REFUSED by the base's copy, over tools/audit/seat/roster_lib.py`). No change in this PR reaches the base's copy. fixer.md step 5 prescribes a split: p1, the `roster_lib.GROUP_NAME` hunk alone, lands on main first; p2 is this PR, handed off once p1 is on main. Do you dispatch p1 (or rule another route)? Moving the shape into carry_audit.py would give plan_page, replan, review_strength and size_durations a second owner or an import of carry_audit, which is worse architecture, so I have not done it.

State at the stop:
- Code head e17c60aa60665dfab9f8e37c063e1100e7abd3f9, on this ref's second parent. It is not pushed to handoff/r11-carry-predict.
  - e17de68bb5: plan_page `_GROUP_ID` and `_DELIVERY_TITLE`, review_strength `GROUP_RE` and size_durations `MARKER` read `roster_lib.GROUP_NAME`. The rule `git grep -nE 'R\\d\+|R\[0-9\]\+|\[A-Z\]\[A-Z0-9\]\*\(\?:-|GROUP_NAME' -- tools/ tests/*.py .github/` enumerated them; size_durations was not in the verdict. The bus.sh sentinel token is now `R10-LIVE_x`, with an arm that checks the premise against GROUP_NAME. replan gains the `absorbed into R10-SEAM-low-case` arm.
  - e17c60aa60: selftest scope recorded for review-strength-enumerator (a prepr-predicted UNDER-SCOPED).
- Verified at e17de68bb5:
  - Failing tests first: plan_page 2 failed, review_strength 1 failed, size_durations 1 failed. After the fix, 0 failed at each.
  - Each reader line reverted to its base shape is killed by its own self-test. The replan ABSORBED_RE mutant is killed: 2 failed.
  - `bus.sh --self-test`: 251 checks, 0 failed.
  - `tests/structure.py` passed.
- prepr.sh, run at e17de68bb5 with PREPR_SKIP_CLOSURES=1, refused on three things:
  - ci predict: the pr-contract GRADER above.
  - review-strength-enumerator UNDER-SCOPED: fixed in e17c60aa60.
  - diff mutants: MUTANT_CMD baseline exited 2 in the git-archive copy. The next run should set MUTANT_IN_PLACE=1.
  
  Everything else passed: pr-body 0 errors, carry 4 routed 0 bad, figures 0 refused.
- The draft body is updated for round 2: re-derived figures (194/194, base shape 138/194, 938/938), the reader enumeration with a disposition per site, and the mutation proofs. It is ready once p1 lands. The `## Head` and the merge base must then be re-taken.
- Not owed here: `tests / fast (3.14, 2/4)` at 381bed1abd failed in `case_select.py run tests/entities.py --sample`. `merge_train.py classify` lists it as not introduced.
