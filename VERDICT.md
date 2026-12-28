Fix review: merge 90ddf045fa1bcb7a2dae536b50a69b596a5e177d
bus-nonce: 2e121a88
base: dd6b2a7e02f7
head: 90ddf045fa1bcb7a2dae536b50a69b596a5e177d

## Delta summary

Closures-only delta (`tests/closures.json`, +20/-0 lines). Records the Batch Q-AG r2 modules (`custom_components/heatpump_optimizer/setup_check.py`, `setup_history.py`, `setup_page.py`) in 6 package-wide closures (`tests/arch_score_head.py`, `tests/class_ratchet.py`, `tests/deployment_shape.py`, `tests/entities.py`, `tests/env_drift.py`, `tests/golden.py`) and adds `tests/setup_check.py` to `tests/class_ratchet.py` and `tests/entities.py`.

## Verification

- `tests/closures.json` valid JSON; 0 keys added/removed; 0 entries removed; 0 missing files; all 6 modified closure lists remain sorted with 0 duplicates (`evidence/closures-audit.txt`).
- `git diff --stat dd6b2a7e02f7..90ddf045fa1bcb7a2dae536b50a69b596a5e177d`: 1 file changed (`tests/closures.json`), 20 insertions(+) (`evidence/delta-stat.txt`).
- `python3 tests/deployment_shape.py`: EXIT=0, `ALL DEPLOYMENT SHAPE CHECKS PASSED` (`evidence/deployment_shape.txt`).
- No edits to `VERSION`, `manifest.json`, `RELEASE_NOTES.md`, or `tests/closures_recorded/`.
