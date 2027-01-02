INCOMPLETE: all hpo-burst2 and hpo-burst3 results are pushed; notices harness_headers, 11 message-path scripts on hpo-burst, and hot-water remain.
Not done:
- r13-notices-d: finish harness_headers.py on hpo-burst (44/45 done; stress.py passed 139).
- r13-message-path-d: finish 11 remaining scripts on hpo-burst (34/46 done; card, entities, mutation_table passed on hpo-burst3).
- probe/pre-t-join-r13-pins-hot-water: still INCOMPLETE at bbaaa9fd6f1e on origin; waiting for Ready.
Done and pushed (nice 18, no code/test edits):
- r13-settings-table 94c26a12f4: probe/agy-bench-settings-table 0555b60aa5 (45/45, mutation_table 0/8 passed; 2 real #5184 reds).
- r13-learn-evidence-d f5163930b9: probe/agy-bench-learn-evidence c38483623c (44/44 green incl. entities 3529; G9 owns 117 pins).
- r13-freq-split-4 22d6a213f6: probe/agy-bench-freq-split-4 39bcdec925 (42/42 green incl. entities 3527, mutation_table 0/8 passed).
- r13-notices-d 6a407a5f0d: probe/agy-bench-notices (44/45, entities 3535 passed, mutation_table 0/8 passed; features.py 1.07s also red on main).
- r13-message-path-d 04b1515cfc: probe/agy-bench-message-path (34/46, card 251s, entities 3535, mutation_table 0/8 passed; 0 real reds).
