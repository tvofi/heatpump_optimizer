# RESULT: batchc-f1745e2e-r-coverage

head=f1745e2e5111b3aaf3c76e79d2b21185f9ddddc5
target=f1745e2e5111b3aaf3c76e79d2b21185f9ddddc5
main=4230235afbe0edc4e69dd97d00a50e8d09b10683
tree=2d1474d144275d38e5e004a97302be55955624cb

coverage (the coverage job's measuring step) rc=0 (1660 s, logs/000.log)
stress rc=1 (691 s, logs/001.log)
coverage rc=0 (1 of 1 steps)

    FAIL no scenario exceeds its own recorded cost by the budget factor  [light_new/winter at 61.3x its reference vs its own budget 55.0x (recorded 18.3x x 3); confirmed at median 57.5x over 3 re-solves (min 57.1x, max 58.9x)]
    ok   no scenario got dramatically cheaper without a re-record
    no scenario in the kernel doubt band
    ok   every scenario in the kernel doubt band was re-measured on both trees (round-5 D9-07)
NOTE the plan names no closures, no mutation: ask another record or GitHub for these
REASON: stress rc=1: FAIL no scenario exceeds its own recorded cost by the budget factor  [light_new/winter at 61.3x its reference vs its own budget 55.0x (recorded 18.3x x 3); confirmed at median 57.5x over 3 re-solves (min 57.1x, max 58.9x)]
VERDICT: INCOMPLETE
