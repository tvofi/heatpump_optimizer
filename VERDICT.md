Fix review: merge 4a1ec171a321603654e410da41cd2d771e046599

bus-nonce: 8bb5bc85
base: e841f89ce59613dc5807842ea2815bc0ffca03f2
head: 4a1ec171a321603654e410da41cd2d771e046599

Summary:
- Delta touches only `tests/closures.json` (+38) and `tests/features_frozen_budgets.json` (+1).
- Both JSON files parse cleanly with `python3 -m json.tool`.
- `tests/closures.json`: all 33 scripts with `emitter_learning.py` also list `emitters.py`, plus 5 additional scripts (`tests/backtest.py`, `tests/edge.py`, `tests/optimality.py`, `tests/stress.py`, `tests/validate.py`), totaling 38 entries.
- `tests/features_frozen_budgets.json`: restores `"R11-OWNER-FROST-HOLD: an idle step below the frost threshold keeps the power switch on"`.
- No edits to `VERSION`, `manifest.json`, or `RELEASE_NOTES.md`.

Evidence:
- `evidence/delta.diff`
- `evidence/json_check.txt`
