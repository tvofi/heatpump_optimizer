head=d4ef592552f0f6e8e7035127ae50e70e5b40e8c4
main=88b4b39842505cf7c2b084d1c38ee3a5de9623ee
VERDICT: INCOMPLETE (stopped)

Stopped by orchestrator STOP: the head under test was replaced. No step below was completed beyond what is listed.

Planned commands and status:
- (1) selftest_scope.py precheck --base 88b4b39842505cf7c2b084d1c38ee3a5de9623ee: rc=1 (refusal: missing reads). Ten steps traced: policy-lint-mutants, field-coverage, app-push, dependabot-merge-decision, app-verdict-poster, regret-oracle, self-tests-outside-seat, review-packet, merge-train, head-readiness. UNDER-SCOPED lines reported for merge-train, policy-lint-mutants, regret-oracle and self-tests-outside-seat (the last one with 900+ dirs missing).
- (1b) selftest_scope.py record --step (the ten steps above): started, not finished. The log holds only its launch line and no rc; the run was not completed before STOP.
- (2) derive_closures.sh --scripts-from F --record-only, then closure.py check --partial: NOT RUN
- (3) instrument self-tests (governance.yml odd and even steps): NOT RUN
- fold_ledger.py check: NOT RUN

A result with NOT RUN steps is never PASS.
