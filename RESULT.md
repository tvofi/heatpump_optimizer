# RESULT: batchc-18316ac1-r-coverage

head=18316ac139aae34ba22847e37cf577de8c60dd02
target=18316ac139aae34ba22847e37cf577de8c60dd02
main=4230235afbe0edc4e69dd97d00a50e8d09b10683
tree=ad05c1d9e6395a1ff173a6980417b41210d36017

coverage (the coverage job's measuring step) rc=0 (1729 s, logs/000.log)
coverage-ratchet rc=1 (0 s, logs/001.log)
stress rc=1 (880 s, logs/002.log)
coverage rc=1 (2 of 2 steps)

    FAIL every scenario's solve costs what it should, in CPU, for this machine  [shoulder/tariff+pv+cycle used 9605 ms of CPU = 390x the 24.6 ms reference measured beside it (budget 387x)]
    ok   every scenario has a per-scenario budget on record
    light_new/winter re-solved 3x on the sweep's own ruler -- a fresh reference sample, then the trailing-median unit that sample updates, then the solve -- median 45.3x its reference (min 43.9x, max 49.2x), within its budget -- the sweep's single reading of 67.9x was runner variance, not a regression (
    ok   no scenario exceeds its own recorded cost by the budget factor
NOTE the plan names no closures, no mutation: ask another record or GitHub for these
REASON: coverage-ratchet rc=1: FileNotFoundError: [Errno 2] No such file or directory: '$TMP/rt/coverage/coverage.json'
REASON: stress rc=1: FAIL every scenario's solve costs what it should, in CPU, for this machine  [shoulder/tariff+pv+cycle used 9605 ms of CPU = 390x the 24.6 ms reference measured beside it (budget 387x)]
VERDICT: INCOMPLETE
