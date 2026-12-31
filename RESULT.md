INCOMPLETE
review-brc-join-tests, joined head a924c3d201867e011103d85e1d71e06a612e1f5f, and what came after it up to 916d001f883c750203efa0544b2308fc3037f07e. Everything but custom_components.
No blocking finding so far.
Read: small test files, docs, figures, budgets, features tests, guard pins, claims, the pins added after the joined head.
Settled: no check was lost in the join; the 32 checks the review of 948da55b12 listed as lost are back; structure budgets are below both parents and main; claims-for equals VERSION, 56 claims, none twice.
Open: 13 planted faults with a null control, claim figures at this head, setup_outcomes, results of the other boxes.
