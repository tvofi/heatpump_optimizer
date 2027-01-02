INCOMPLETE: all 5 ready heads are running detached with 0 reds so far; mutation_table --scope changed and per-script probe pushes remain.
Not done:
- Finish scripts and push probe/agy-bench-notices, probe/agy-bench-learn-evidence, probe/agy-bench-message-path, probe/agy-bench-freq-split-4, probe/agy-bench-settings-table.
- Run mutation_table.py --scope changed --base <mb> on each head (pin ledger rows only if any unpinned; notices and message-path measured 0 unpinned).
- Wait for probe/pre-t-join-r13-pins-hot-water to say Ready (absent on origin at checkpoint).
Progress at 2027-01-02T13:02Z (nice 18, no code/test edits):
- r13-notices-d 6a407a5f0d3ff32e03dae940ebb25a958358d17a (mb 4a56951fdb79): hpo-burst, 10/45 passed, 0 red.
- r13-learn-evidence-d f5163930b9d8a451659efbbb244d2d67c6adce75 (mb 463533c559bf): hpo-burst3, 10/44 passed, 0 red (117 pins handled by g9).
- r13-message-path-d 04b1515cfc1898970e51d47c228030ee41f2e3e3 (mb 4a56951fdb79): hpo-burst, 6/46 passed, 0 red.
- r13-freq-split-4 22d6a213f683e595dd8dc0ce8a57decf6fd26566 (mb 463533c559bf): hpo-burst3, 6/42 passed, 0 red.
- r13-settings-table 94c26a12f483601548fd569f0e57822ca9e401bb (mb 463533c559bf): hpo-burst2, 11/45 passed, 0 red.
