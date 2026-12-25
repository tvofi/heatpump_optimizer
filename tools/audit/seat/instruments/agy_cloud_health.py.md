# `agy_cloud_health.py`

- `agy_cloud_health.py` — read-only Cloud dispatcher heartbeat and queue health evaluator inspecting `heartbeats/<worker>.json` (staleness > 15m) and `queue/<job>.json` vs `status/<job>.json` (`UNCLAIMED` > 10m, `STALE-CLAIM` > 90m, `REQUEUE-OWED`). Reads `--dir <checkout>` or clones `dispatch/agy-cloud-queue` via `throwaway_git_clone`; `--strict` exits 1 when alerts > 0. `--self-test` checks healthy, stale, missing, active, unclaimed, and requeue fixtures offline alongside a zero-alert null control.
