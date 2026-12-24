# RESULT ciproxy-4867-7220c9c2

head=7220c9c20f5c751bf27709b2cc88033c59ed50bc
target=7220c9c20f5c751bf27709b2cc88033c59ed50bc
main=d46b45d398089621ed95b75472d37d67034498f9
tree=not-recorded

## Commands (rc)
- setup_merge_driver: rc=0
- setup_merge: rc=0
- claims: rc=0
- run, stress, structure, class_ratchet, policy_lint, brief_lint, closure_nocopies, mutation, closures, finite_boundary: NOT COMPLETED (run stopped)
- coverage, governance self-tests (28): NOT RUN
- governance wave-script run steps 1-4: rc=0 (run on a shared checkout, see Notes); step 5: rc=1

## Notes
- The shared checkout moved from 7220c9c to 8a847f5 during the run, and a parallel wave-script extraction ran rm -rf and git checkout in the same tree. The run's results cannot be attributed to head 7220c9c, so the run was stopped.
- Inherited on main d46b45d3: UNRECORDED-BARRIER N-instrument-locator from fold_ledger.py (named as the seat was asked).
- Wave-script step 5 (bug-class register check) failed with rc 1; the failing line is not yet examined (log at /root/wave_steps/step5.log, outside the repo).

VERDICT: FAIL
