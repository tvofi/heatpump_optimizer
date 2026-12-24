head=dc840245bf838748d902e18f18e64ca5f3b29892
target=dc840245bf838748d902e18f18e64ca5f3b29892
main=d46b45d398089621ed95b75472d37d67034498f9
tree=2d2aeaa5f899eb6739e37b2618559fb7b89be509
--- commands (name: rc) ---
env_drift_merge_driver: 0
1-claims-only: 0
2-gate-drift: 0
3-stress: 0
4-structure: 0
5-class-ratchet: 0
6-policy-lint: 0
7-brief-lint: 0
8-no-copies: 0
9-mutation-table: 0
10a-closures-changed: 0
10b-closures-affected: 0
11-coverage: 1
12a-selftest-select: 0
13-finite-boundary: 0
w1-restore-check-source: 0
w2-check-wave-script: 0
w3-agreement: 0
w4-agreement-self-test: 0
w5-fold-ledger: 1
--- FAIL lines ---
FAIL 11-coverage rc=1
FAIL w5-fold-ledger rc=1
  ok   check: a rule no class names and no reason covers is UNLINKED-RULE, and only that one
  ok   check: a blank reason is none
  ok   check: a rule both linked and given a reason for no link is UNLINKED-RULE
  ok   check: a reason for a rule that is no file at the root is MISSING-PATH
  ok   check: a baseline that is no full SHA, or a key that is no round holding an instance, is BAD-BASELINE (R5: 8a92eb6cd, 9 characters)
  ok   check: a baseline that is no full SHA, or a key that is no round holding an instance, is BAD-BASELINE (R5: 8a92eb6cd, 41 characters)
  ok   check: a baseline that is no full SHA, or a key that is no round holding an instance, is BAD-BASELINE (R5: 8A92EB6CD, 40 characters)
  ok   check: a baseline that is no full SHA, or a key that is no round holding an instance, is BAD-BASELINE (R5: None, 4 characters)
  ok   check: a baseline that is no full SHA, or a key that is no round holding an instance, is BAD-BASELINE (R05: 8a92eb6cd, 40 characters)
  ok   check: a baseline that is no full SHA, or a key that is no round holding an instance, is BAD-BASELINE (5: 8a92eb6cd, 40 characters)
  ok   check: a baseline that is no full SHA, or a key that is no round holding an instance, is BAD-BASELINE (R3: 8a92eb6cd, 40 characters)
  ok   check: a rules entry that is no file at the root is MISSING-PATH
  fold_ledger: 88 classes, 1232 instances, 336 in-tree judge survivors (rounds [8, 10, 11]), 196 rca entries
  UNRECORDED-BARRIER: N-instrument-locator has an rca in dev/audit/rca and no barrier or barrier_refusal, while tests/entities.py name it
  fold_ledger: 1 violation(s)
NOTE: w5-fold-ledger's UNRECORDED-BARRIER N-instrument-locator is reported as inherited from main d46b45d3 (orchestrator NOTE); not verified on this run.
NOT RUN: 12b the self-test step commands the select mode line names (not enumerated in this run)
VERDICT: FAIL
