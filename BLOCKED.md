Question: may this PR record N-stale-step-actuation at 31 (from 30) in `dev/audit/config/class_ratchet.json`, naming `record_setpoint_override` as a seam that writes no actuator, or should the enumerator be narrowed in its own PR first?

State of PR #4843 at code head `c0fd21b7eb5293c3a08177edd68381d9eec6ce51` (on `handoff-wip/r12-seam-learners-admission`, parent of the tip; descends from the PR head `8f4b36f271`).

Fast reds at `8f4b36f271`, run 51210915602. All were the branch's own; the enumerators read 52 and 30 at main `c2f41ca8ac`.

- 2/4 `tests/entities.py`, 3 checks: `ComfortLearner.observe_quiet_period` was unlisted in the N-confounded-learner census. Repaired: registered as guarded.
- 3/4 `tests/class_ratchet.py`, N-silent-zero 53 above 52: repaired, 52. The frozen override now logs its reason instead of returning silently.
- 3/4 `tests/class_ratchet.py`, N-stale-step-actuation 31 above 30: OPEN, this question.

Why the last one is not closed in code:

- `record_setpoint_override` reads `_current_action["setpoint"]` as the override's baseline and writes no actuator itself. The enumerator joins functions by bare name, and its path to a write runs `_learning_frozen`, `_freeze_facts`, ..., `read`, `record`, `finalize`, ..., `release`, `_write`.
- Removing the `_learning_frozen` edge from the scan leaves the count at 31: the seam moves to `async_set_target_temperature`, which #4457 makes save before the reload. So #4698 and #4457 each produce it.
- Not taken: hiding the read behind a property or the published payload (evades the detector); reading the plan's covering step instead (changes the baseline in fixed modes, and the existing override tests set `_current_action`).

Recommendation: record 31 with the reason in the commit message. The file's own docstring says the ratchet only tightens, so this seat does not raise it unasked.
