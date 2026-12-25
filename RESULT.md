head=2d960d090165f03f968d9f9980b2b1939ec28733
target=2d960d090165f03f968d9f9980b2b1939ec28733
main=4c8394524d74a8aa1228baface554ea3921ca99e
merged-tree=082f4f37315683cf57bd33546a11150ebfe767ca
part=e
scope rc=0 seconds=0
launch rc=0 seconds=0
policy-lint-mutants rc=0 seconds=211
lane-skip-decision rc=0 seconds=0
plan-public rc=0 seconds=1
round-metrics rc=0 seconds=55
plant-recall rc=0 seconds=3
owner-only-launcher rc=0 seconds=75
owner-only-channel rc=0 seconds=109
field-coverage rc=0 seconds=20
push-script-decisions rc=0 seconds=1
figure-block rc=0 seconds=0
app-verdict-poster rc=0 seconds=5
budget-raise-gate rc=0 seconds=4
codeql-leg-scope rc=0 seconds=0
p3-move-ledger-and rc=0 seconds=0
bare-array-expansion rc=0 seconds=2
orchestrator-tick rc=0 seconds=4
review-strength-enumerator rc=0 seconds=6
body-patch rc=0 seconds=38
self-tests-outside-seat rc=0 seconds=545
cloud-relay rc=0 seconds=236
post-merge-record-line rc=0 seconds=0
roster-queue-runner rc=0 seconds=3
mutant-driver rc=0 seconds=36
pr-merger rc=0 seconds=23
plan-page rc=0 seconds=1
ref-pruner rc=0 seconds=2
record-row-generator rc=0 seconds=0
review-carry rc=0 seconds=4
roster-library rc=0 seconds=3
seat-venv-recipe rc=0 seconds=0
state-doc-writer rc=0 seconds=14
tick-loop rc=0 seconds=116
selftest-absorb rc=0 seconds=3
agy-local-ports rc=0 seconds=2
merge-train rc=0 seconds=82
pin-rule rc=0 seconds=0
ci-shards rc=0 seconds=0
survivor-list rc=0 seconds=0
ci-probe-instrument rc=0 seconds=2
prepr rc=0 seconds=0
pr-args rc=0 seconds=0
update-pr rc=0 seconds=0
selftest-scope-mutants rc=0 seconds=42
app-approval rc=0 seconds=39
VERDICT: PASS

Selection: tools/ci/selftest_scope.py select --base 4c8394524d74a8aa1228baface554ea3921ca99e --head HEAD -> MODE: SCOPED -- 87 step(s) run. 87 numbered in governance.yml order (1..87).
Part e runs the odd numbers (44 steps); with scope and launch that is the 46 rows above. app-approval (number 19) ran last, after the other odd steps, with nothing beside it.
Odd-numbered steps (number:name): 1:policy-lint-mutants, 3:lane-skip-decision, 5:plan-public, 7:round-metrics, 9:plant-recall, 11:owner-only-launcher, 13:owner-only-channel, 15:field-coverage, 17:push-script-decisions, 21:figure-block, 23:app-verdict-poster, 25:budget-raise-gate, 27:codeql-leg-scope, 29:p3-move-ledger-and, 31:bare-array-expansion, 33:orchestrator-tick, 35:review-strength-enumerator, 37:body-patch, 39:self-tests-outside-seat, 41:cloud-relay, 43:post-merge-record-line, 45:roster-queue-runner, 47:mutant-driver, 49:pr-merger, 51:plan-page, 53:ref-pruner, 55:record-row-generator, 57:review-carry, 59:roster-library, 61:seat-venv-recipe, 63:state-doc-writer, 65:tick-loop, 67:selftest-absorb, 69:agy-local-ports, 71:merge-train, 73:pin-rule, 75:ci-shards, 77:survivor-list, 79:ci-probe-instrument, 81:prepr, 83:pr-args, 85:update-pr, 87:selftest-scope-mutants, 19:app-approval
Not run in part e: the even-numbered steps (part i). The job's final unread step runs after both parts are joined and is not part of this record.
Replay notes: scope step given the 87 selected ids as SELFTESTS; each run block executed via tools/ci/selftest_step.sh; PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 set for steps whose block calls prepr, open_pr, update_pr or handoff_push; PYTHONPATH=tests/hastub; GATE_SCOPE=auto; homeassistant not installed. The uses-step regret-oracle-python and the SELFTEST_TRACE-gated steps (strace, drift, keep, absorb) are not run blocks and are skipped, as CI skips them here.
Logs: logs/<step>.log.gz beside this file, host paths replaced with placeholders.
Failures (rc other than 0): none.
