# BLOCKED: r11-seam-solver-coopt (round 2, fixer)

Question: handoff/r11-seam-solver-coopt moved to 2cbac451106c0ff25f06092bc70efe4d41f197df (00c250a036 merges this seat's 646684c978 with 450417c51f; 9b33c96092 and 2cbac45110 add production commits this seat did not make) while this seat's handoff was in flight. Which seat owns the group's handoff now, and should this seat's round-2 body be applied, folded into that seat's body, or dropped?

This seat's round-2 work, answering `Fix review: blocked 02dde25a95 tests` (optimizer.py's `repairs_caps` throttling conjunct unpinned):
- 923ee14e85: one new check in tests/features_plan.py, `a first solve under a space-power cap that does not throttle still branches over the descent arms and publishes at most each arm run alone`; no production line changed. It is in 2cbac45110's ancestry.
- Mutants at the `repairs_caps` line, each in a git-archive copy of 923ee14e85, `PYTHONPATH=tests/hastub python3 tests/features_plan.py`: M7 (`power_caps is not None`) and M10 (`power_caps is not None or throttling`) each 1 of 102 FAILED on the new check (`both 31.480083353859808, operand 31.41932215906225`, flags `[False, False, False]`), rc=1; unmutated, ALL 102 PASSED. The head's script at merge base 7c9ffb609d: 5 of 102 FAILED.
- prepr.sh rc=0 at 31c2817864f9ac483ee7f6f1ad682c5ff0cbf84b (646684c978 merged with 450417c51f; tree equal to 00c250a036 bar ledger pins), receipt written. body_push.sh then refused: `handoff/r11-seam-solver-coopt is at 2cbac451106c, this checkout at 31c2817864f9; push the code, then the body`.
- The round-2 body (Head, Mutation proof, and the corrected `optimizer.py:4604 BOOLOP` Unpinned-sites line) is kept at handoff-wip/r11-seam-solver-coopt-body 9455e9b553 as of 646684c978. The restamped copy for 31c2817864 was not pushed.

Not done: no body push, no force-push of the handoff ref, no deletion of this wip ref (a delete was refused by the proxy with 403 earlier in the session).
