# `agy_wake.sh`

- `agy_wake.sh` — Antigravity reactive wake runner executing one cycle of `$HPO_STATE_DIR/s9/wake.sh` and printing a timestamped `AGY_WAKE` banner plus full output so turn wakeup triggers on exit. Requires `HPO_STATE_DIR` (fails closed rc 2 when unset) and `$HPO_STATE_DIR/s9/wake.sh` (exits 1 when missing); uses pure-bash line scanning with zero `pipefail` hazards; `--self-test` verifies unset-env refusal, missing target refusal, and banner formatting offline.
