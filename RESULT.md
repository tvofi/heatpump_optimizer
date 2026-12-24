head=459a8346896673f7eb0c73476d1fce1da76ff1b0
target=459a8346896673f7eb0c73476d1fce1da76ff1b0
main=dc1c212439389e7d4ab7e29e49026b847fb2b64c
merged-tree=2c60a02876e517c5e303e756b08d475a06b79a90
part=j
fold-ledger-check-tree rc=0 seconds=2
wave-script:01-Restore-the-check-source-from-the-base-commit rc=0 seconds=1
wave-script:02-Drive-the-wave-scripts-branching rc=0 seconds=0
wave-script:03-Refuse-two-readers-of-one-concept-that-disagree rc=0 seconds=37
wave-script:04-Show-the-agreement-lane-refusing-each-shape-it-exists-to-refuse rc=0 seconds=2
wave-script:05-Check-the-bug-class-register-against-the-rounds-in-the-tree rc=0 seconds=2
mutation rc=0 seconds=10
VERDICT: PASS
mutation-summary:
    |   524 unpinned site(s) of 11287 candidate sites, 536 at the ratchet base dc1c212439389e7d4ab7e29e49026b847fb2b64c; the ledger agrees with the deterministic inventory

mutation (full lines as tests/mutation_table.py printed them, run not --self-test):
    |   524 unpinned site(s) of 11287 candidate sites, 536 at the ratchet base dc1c212439389e7d4ab7e29e49026b847fb2b64c; the ledger agrees with the deterministic inventory
    | MUTATION TABLE -- scope changed: 37 production file(s) whose code this diff adds or modifies
    |   no mutant is both generatable and drivable
    | MUTATION TABLE PASSED (empty pool)
    | note: the pool was empty (no mutant both generatable and drivable), so this mutation check exercised no mutant; the table prints no added-site or stale-ledger-row count
fold-ledger check of the merged tree: rc=0 (fold_ledger.py check)
wave-02 log contains 4 lines reading 'FAIL (probe, expected)' from deliberate probes inside a passing run (310 passed, 0 failed); rc=0, not counted as failure
