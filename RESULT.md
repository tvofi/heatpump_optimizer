VERDICT: INCOMPLETE
# RESULT ciproxy/nzone-schema-ca6960e5

head=ca6960e5ec2e94eb214b86d15866045b3ddac130
target=ca6960e5ec2e94eb214b86d15866045b3ddac130
main=9f4fa043ef2479bdf117be9265ed451635d18163
merged=01d11dab7e2b79321571cb67ad3527c212f05204
tree=4ec8a1334279c410ec3a604f26372b5ef2d5ba1f

## Planned commands, each with its rc or NOT RUN
- setup-checkout-head: 0
- setup-merge-driver: 0
- setup-merge-main: 0
- setup-pip-ci: 0
- env-drift-claims: 0
- gate-run-tests: 1
- structure: 0
- class-ratchet: 0
- closures-changed: 0
- closures-derive: NOT RUN
- closures-check: NOT RUN
- closures-no-copies: NOT RUN
- coverage-setup: NOT RUN
- coverage-probe: NOT RUN
- coverage-measure: NOT RUN
- coverage-summary: NOT RUN
- mutation-table: NOT RUN
- fold-ledger-check-main: NOT RUN
- wave-script-worktree: NOT RUN
- wave-script-driver: NOT RUN
- selftest-scope-select: NOT RUN
- selftest-driver: NOT RUN
- policy-lint: NOT RUN
- finite-boundary: NOT RUN

## Driver rows (run steps of the job files, named by step)

## FAIL lines
FAIL gate-run-tests: 1
      Run everything here and now with: GATE_SCOPE=full ./tests/run.sh
    
    2 TEST SCRIPT(S) FAILED

VERDICT: INCOMPLETE
