partial: all 5 ready heads completed every scoped script and are pushed with logs; hot-water is not Ready yet, and settings-table has 2 real #5184 reds.
Not done:
- probe/pre-t-join-r13-pins-hot-water (bbaaa9fd6f1e): still INCOMPLETE on origin at 17:11Z (waiting for Ready).
- r13-learn-evidence-d: its 117 unpinned mutation sites are owned by G9 (not duplicated here); mutation_table exited rc=1 in 4s naming them.
- r13-settings-table: 2 real #5184 reds remain in features_model.py and features_cycle.py.
- r13-notices-d and r13-message-path-d: features.py hit the dies-mid-reply time check (1.07s, 0.77s), confirmed red on public main too.
Completed and pushed (all hpo-burst2/hpo-burst3 results pulled off before 17:25Z; 0 G19 procs left on any burst server; nice 18; no code/test edits):
- r13-notices-d 6a407a5f0d3ff32e03dae940ebb25a958358d17a: probe/agy-bench-notices 29336e781c (45/45, entities 3535, card, structure, mutation_table 0/8 passed).
- r13-learn-evidence-d f5163930b9d8a451659efbbb244d2d67c6adce75: probe/agy-bench-learn-evidence c38483623c (44/44 green incl. entities 3529, card).
- r13-message-path-d 04b1515cfc1898970e51d47c228030ee41f2e3e3: probe/agy-bench-message-path ed9a4406e1 (46/46, entities 3535, card 251s, mutation_table 0/8 passed).
- r13-freq-split-4 22d6a213f683e595dd8dc0ce8a57decf6fd26566: probe/agy-bench-freq-split-4 39bcdec925 (42/42 green incl. entities 3527, card, mutation_table 0/8 passed).
- r13-settings-table 94c26a12f483601548fd569f0e57822ca9e401bb: probe/agy-bench-settings-table 0555b60aa5 (45/45, card, mutation_table 0/8 passed; 2 real #5184 reds).
