# G19 test bench summary (partial)

All 5 ready heads finished every scoped script (plus clean reruns where bench setup caused false alarms) and were pushed before 17:25Z. Zero code or test edits were made. Zero G19 processes remain on `hpo-burst`, `hpo-burst2`, or `hpo-burst3`.

| group | head SHA | merge base | probe ref | scripts | mutation_table (--scope changed) | real reds |
|---|---|---|---|---|---|---|
| notices | 6a407a5f0d3ff32e03dae940ebb25a958358d17a | 4a56951fdb79 | `probe/agy-bench-notices` `29336e781c` | 45/45 done | PASS (0/8, 1402s, unpinned=0) | 0 (`features.py` 1.07s red on `main` too) |
| learn-evidence | f5163930b9d8a451659efbbb244d2d67c6adce75 | 463533c559bf | `probe/agy-bench-learn-evidence` `c38483623c` | 44/44 green | G9 owns 117 pins (4s rc=1) | 0 |
| message-path | 04b1515cfc1898970e51d47c228030ee41f2e3e3 | 4a56951fdb79 | `probe/agy-bench-message-path` `da9d4970c1` | 46/46 done | PASS (0/8, 1691s, unpinned=0) | 0 (`features.py` 0.77s red on `main` too) |
| freq-split-4 | 22d6a213f683e595dd8dc0ce8a57decf6fd26566 | 463533c559bf | `probe/agy-bench-freq-split-4` `39bcdec925` | 42/42 green | PASS (0/8, 2050s, unpinned=0) | 0 |
| settings-table | 94c26a12f483601548fd569f0e57822ca9e401bb | 463533c559bf | `probe/agy-bench-settings-table` `0555b60aa5` | 45/45 done | PASS (0/8, 1643s, unpinned=0) | 2 (`#5184` in `features_model.py`, `features_cycle.py`) |

## Verified bench-environment false alarms (original logs kept alongside clean reruns)
- `card.mjs` initial rc=1 on all 5 heads: missing venv `PATH` (`ModuleNotFoundError: voluptuous`); all 5/5 reruns passed rc=0.
- `message-path` `card.mjs` on loaded `hpo-burst` (1709s): `layoutArrange` 2000 ms bound failed; rerun on `hpo-burst3` passed rc=0 (251s).
- `entities.py` initial 3–4 fails: missing venv `PATH` (`#2835`, coverage reuse), `PYTHONDONTWRITEBYTECODE=1` (cached bytecode), and no `zip` on `hpo-burst`. Clean reruns with `env -u PYTHONDONTWRITEBYTECODE` and venv `PATH` passed on `learn-evidence` (3529), `freq-split-4` (3527), `notices` (3535), and `message-path` (3535).
- `notices` `structure.py` initial rc=1: stale `origin/main` ref; rerun passed rc=0 (101s).

## Real branch reds (`r13-settings-table`)
- `tests/features_model.py` rc=1 (419s): `1 of 1232 FEATURE CHECKS (MODEL SEAM) FAILED` — `#5184` comfort weight restating (`2.3 vs 5.0`, `0.5 vs 1.0`, `12.0 vs 30.0`).
- `tests/features_cycle.py` rc=1 (6s): `1 of 123 FEATURE CHECKS (CYCLE SEAM) FAILED` — `#5184` learning-on first/next plan restated weight (`(0.5, 5.0)`).

## Waiting
- `probe/pre-t-join-r13-pins-hot-water` (`bbaaa9fd6f1e`): still `INCOMPLETE` on origin at 17:11Z.
