# RESULT: batchb-ae0c5f19-r-coverage

head=ae0c5f19093cd65c19e4887262a3099140c87f99
target=ae0c5f19093cd65c19e4887262a3099140c87f99
main=4230235afbe0edc4e69dd97d00a50e8d09b10683
tree=3aee7543e4e74a6e853fce6a0529a21dc46da6eb

coverage (the coverage job's measuring step) rc=0 (1894 s, logs/000.log)
coverage-ratchet rc=0 (1874 s, logs/001.log)
stress rc=1 (772 s, logs/002.log)
coverage rc=0 (2 of 2 steps)

    FAIL no scenario exceeds its own recorded cost by the budget factor  [winter/tariff+cycle at 241.1x its reference vs its own budget 207.3x (recorded 69.1x x 3); confirmed at median 209.4x over 3 re-solves (min 195.9x, max 242.7x)]
    ok   no scenario got dramatically cheaper without a re-record
    kernel doubt band: re-solved 1 scenario(s) 3x on both trees in 4.3 s (a worktree of origin/main); summer_negative/2z/space median 37 ms against 36 ms
    ok   every scenario in the kernel doubt band was re-measured on both trees (round-5 D9-07)
NOTE the plan names no closures, no mutation: ask another record or GitHub for these
REASON: stress rc=1: FAIL no scenario exceeds its own recorded cost by the budget factor  [winter/tariff+cycle at 241.1x its reference vs its own budget 207.3x (recorded 69.1x x 3); confirmed at median 209.4x over 3 re-solves (min 195.9x, max 242.7x)]
VERDICT: INCOMPLETE
