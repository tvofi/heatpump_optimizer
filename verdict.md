Fix review: blocked 86d9a8499b08efb7b3cfc73dfe4ddc58f277fd16 tests: tests/entities.py fails four checks of this batch's own making, two register rows were left behind
pending-ci: gate

The code is right. Everything the verdict on 03d37f3a (`probe/pre-batch-g-03d37f3a-local`) says about the production files still holds, for none of them changed since.

## The block

tests/entities.py on the box at 03d37f3a (`ciproxy/batchg-03d37f3a-behaviour`) ends "4 of 3401 ENTITY CHECKS FAILED". Neither tests/entities.py nor a production file differs between that head and this one, so the same four fail here. Batch F passes them. Two rows of the registers describe code that commit 9198a1839e8 (P07) changed.

- Block: tests/entities.py:50139, `_R10_COVERING_ALLOWED`. The row `("sysid.py", "_probe_waits")` allows one lookup; `_probe_waits` no longer has one, since its wait is now read through `stored_age_seconds`. Remove the row. It turns "R10 N-no-expiry barrier" red.
  Carry: dismissed: repaired in this batch
- Block: tests/entities.py:52914, the row of `HeatPumpOptimizerCoordinator._record_accuracy`. Its second token quotes the old condition, `... and pairs_interval(_utc_age_seconds(now, pending['when']) / 3600.0, _longest_h(self, PAIR_MAX_H))`. The new code asks `pairs_interval(elapsed, ...)` once, before, and drops the pairing there; the fold's own condition is `pending is not None and pending.get('split') is not None`. Shorten the token to that. The window is still guarded by the row's third token, `pairs_interval(elapsed, `. It turns three "R11 N-confounded-learner" checks red.
  Carry: dismissed: repaired in this batch

The learners are as well protected as before: outside the window `pending` becomes None before the fold, so neither the flow lift nor the draw range is folded. Only the text of the register is stale. The repair is two rows of one test file, and the check needs one run of tests/entities.py at the new head.

## The joins since 03d37f3a

- af4111c8 (joins batch F) and 86d9a849 (joins F's repair abdbc164 and d00cb8a9) are each exactly what the automatic merge gives; nothing is hand-resolved and nothing is lost from either side.
- d00cb8a9 changes one check in tests/features_actuation.py: a probe stamp that raises now fails the check by its name instead of ending the script. Right.
- The 22 ledger records that came along quote lines that exist here.
- dev/audit/scopes.json is batch F's, and `check_scopes.py --ref` passes on this head. No budget is above main.

## Still owed before the merge

- The rest of the box: it was still in tests/features_plan.py when it last reported, with 21 of its scripts done and only entities red.
  Carry: dismissed: a condition of the merge, not of the code
- The closures check and the `replay` comparison, as the verdict on 03d37f3a says.
  Carry: dismissed: a condition of the merge, not of the code
