# `agy_board.sh`

- `agy_board.sh` — read-only Antigravity orchestrator status snapshot printing CLAUDE.md sync state, standing daemon PIDs/uptimes, disk headroom, undisposed board lines (`--no-write`), resume head lines, and Cloud dispatcher health. Requires `HPO_STATE_DIR` (fails closed when unset), locates companion sync/health scripts via `$HPO_PLUGIN_ROOT`/`$PLUGIN_ROOT` or its own script directory, avoids `pipefail` early-pipe hazards, and checks unset-env refusal + offline snapshot output in `--self-test`.
