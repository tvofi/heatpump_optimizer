head=f212c4b1e3232ecf17a121592b02887d7d8012c7
VERDICT: NOT RUN

Not run by this seat. Planned commands, each NOT RUN:
- closure record: tests/derive_closures.sh --scripts-from F --record-only --out-dir D (not run)
- closure check: python3 tests/closure.py check --in-dir D --partial (not run)
- tests/features.py (not run)
- tests/features_plan.py (not run)
- tests/features_actuation.py (not run)
- tests/features_dhw.py (not run)
- tests/features_inputs.py (not run)
- tests/block_duty.py (not run)
- python3 -I tools/audit/fold_ledger.py check on the merged tree (not run)
- governance.yml wave-script job run steps and diff-scoped instrument-self-tests steps (not run)

Reason: this seat claimed this job by running the claim script a second time, after an earlier claim
(ciproxy-batchc-f212c4b1-replay-ratchets) that this seat also holds and has not run. The venv-ci setup and the
wave-script steps were not established here, so no partial record is published as a pass.
