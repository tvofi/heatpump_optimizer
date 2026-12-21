# Independent Delta Fix Review: PR #4791 (`r11-hotfix-floor-debug-button-0121`)

You are an **independent fix-review seat** (`dev/governance/roles/fix-review.md`) on Antigravity Cloud (`cloud-1`).

## Exact Targets
- **PR**: `#4791` (`fix/r11-hotfix-floor-debug-button-0121`)
- **Head SHA to review**: `bace102c5857c8841b64008383a7a7a2da165f85`
- **Previously reviewed head**: `8df36f714609242c818bce383ee1ca29e167d8c3`
- **Pre-minted bus nonce**: `bd57fce2ad46d9549107c6371e461fad`
- **Return ref**: `refs/heads/probe/rev-4791-bd57fce2` (publish verdict `Fix review: merge bace102c5857c8841b64008383a7a7a2da165f85` or `Fix review: blocked bace102c5857c8841b64008383a7a7a2da165f85 <reason>` via `bus.sh push-verdict` or commit `VERDICT.md` with that exact subject).

## What Changed (`8df36f714609..bace102c5857`)
- `tests/nightly_ha.py`: adds `await _async_settle(hass)` before initial `before = _a4_records(hass, entry)` snapshot so all 5 `_a4_records` reads in `_async_check_a4` settle background tasks first.
- `tests/entities.py`: updates `_nightly_a4_trailing` to start an in-flight background `_trailing_solve()` before `_async_check_a4` starts.
- `tools/audit/seat/nightly_ha_local.sh`: adds manifest `dependencies` / `after_dependencies` to boot-requirements closure, skips `uv pip install` when already installed, guards `[ -e "$e" ] || continue` in mount overlay loop.

## Review Steps (detached worktree at `bace102c5857c8841b64008383a7a7a2da165f85`)
1. Inspect `git diff 8df36f714609242c818bce383ee1ca29e167d8c3..bace102c5857c8841b64008383a7a7a2da165f85` and `git diff $(git merge-base origin/main bace102c5857c8841b64008383a7a7a2da165f85)...bace102c5857c8841b64008383a7a7a2da165f85`.
2. Verify all 4 hand mutants on `_async_check_a4` / `_nightly_a4_trailing` / `_nightly_a16_last_published` are killed (drop `before` settle, revert bridged settle, revert recovery settle, revert a16 republish), and run targeted checks: `tests/class_ratchet.py`, `tests/layout.py`, `tests/closure.py no-copies`, `tests/structure.py`, `tests/env_drift.py --claims-only origin/main`, `bash -n tools/audit/seat/nightly_ha_local.sh`, `python3 -I tools/audit/seat/bare_array.py tools/audit/seat/nightly_ha_local.sh`, `python3 -I tools/audit/seat/shell_hazard.py tools/audit/seat/nightly_ha_local.sh`.
3. Verify PR #4791 body matches head `bace102c5857c8841b64008383a7a7a2da165f85` and check CI status (note: `tests / nightly-status` is non-required and red from dispatch `50715060230`, which this PR fixes).
4. Publish your verdict cleanly using nonce `bd57fce2ad46d9549107c6371e461fad` (no agent attribution, `Co-Authored-By`, or local host paths).
