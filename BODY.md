# G19 test bench checkpoint (INCOMPLETE)

Detached test-bench runs started at nice 18 with zero code or test edits.

| group | head SHA | merge base | host | progress | reds |
|---|---|---|---|---|---|
| notices | 6a407a5f0d3ff32e03dae940ebb25a958358d17a | 4a56951fdb79024aee6ab0f2222a0be2eccc716f | hpo-burst | 10/45 passed | 0 |
| learn-evidence | f5163930b9d8a451659efbbb244d2d67c6adce75 | 463533c559bff0b71d7bbfaf04ce4f56f1624565 | hpo-burst3 | 10/44 passed | 0 |
| message-path | 04b1515cfc1898970e51d47c228030ee41f2e3e3 | 4a56951fdb79024aee6ab0f2222a0be2eccc716f | hpo-burst | 6/46 passed | 0 |
| freq-split-4 | 22d6a213f683e595dd8dc0ce8a57decf6fd26566 | 463533c559bff0b71d7bbfaf04ce4f56f1624565 | hpo-burst3 | 6/42 passed | 0 |
| settings-table | 94c26a12f483601548fd569f0e57822ca9e401bb | 463533c559bff0b71d7bbfaf04ce4f56f1624565 | hpo-burst2 | 11/45 passed | 0 |

Notes:
- `r13-notices-d`: `unpinned_head=0`, `unpinned_base=0` across 13644 candidate sites.
- `r13-message-path-d`: `unpinned_head=0`, `unpinned_base=0` across 13781 candidate sites.
- `r13-learn-evidence-d`: 117 pins already owned by G9; not duplicated.
- `probe/pre-t-join-r13-pins-hot-water`: not present on origin at checkpoint.
- `logs/` holds the current `TABLE.tsv` and `bench.log` snapshots for each active head.
