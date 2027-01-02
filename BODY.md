# G19 test bench status (INCOMPLETE)

All `hpo-burst2` and `hpo-burst3` runs finished and pushed before 17:30Z (`nice 18`, zero code or test edits).

| group | head SHA | merge base | probe ref | scripts | mutation_table | real reds |
|---|---|---|---|---|---|---|
| settings-table | 94c26a12f483601548fd569f0e57822ca9e401bb | 463533c559bf | `probe/agy-bench-settings-table` `0555b60aa5` | 45/45 done | PASS (0/8, 1643s) | 2 (`#5184` in `features_model.py`, `features_cycle.py`) |
| learn-evidence | f5163930b9d8a451659efbbb244d2d67c6adce75 | 463533c559bf | `probe/agy-bench-learn-evidence` `c38483623c` | 44/44 green | G9 owns 117 pins | 0 |
| freq-split-4 | 22d6a213f683e595dd8dc0ce8a57decf6fd26566 | 463533c559bf | `probe/agy-bench-freq-split-4` `39bcdec925` | 42/42 green | PASS (0/8, 2050s) | 0 |
| notices | 6a407a5f0d3ff32e03dae940ebb25a958358d17a | 4a56951fdb79 | `probe/agy-bench-notices` | 44/45 (tail left) | PASS (0/8, 1402s) | 0 (`features.py` 1.07s also red on `main`) |
| message-path | 04b1515cfc1898970e51d47c228030ee41f2e3e3 | 4a56951fdb79 | `probe/agy-bench-message-path` | 34/46 running | PASS (0/8, 1691s) | 0 |

Bench-environment notes (verified by reruns):
- `card.mjs` initial rc=1 on all 5 heads was missing venv `PATH`; all 5/5 reruns passed rc=0.
- `entities.py` initial 3–4 fails were missing venv `PATH` (`#2835`, coverage reuse), `PYTHONDONTWRITEBYTECODE=1` (cached bytecode), and no `zip` on `hpo-burst`; clean reruns on `hpo-burst2`/`hpo-burst3` passed 3527/3529/3535.
- `notices` `structure.py` initial rc=1 was stale `origin/main`; rerun passed rc=0.
- `message-path` `card.mjs` `layoutArrange` 2000 ms bound failed on loaded `hpo-burst` (1709s); rerun on `hpo-burst3` passed rc=0 (251s).
- `probe/pre-t-join-r13-pins-hot-water` (`bbaaa9fd6f1e`): still `INCOMPLETE` on origin.
