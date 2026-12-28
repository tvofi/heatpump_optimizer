# Pin Job Summary: r12-post1500-p0-pin-4952-r9g-shard4

- Status: FAIL (timeout)
- Base ref: `8eb4a0f4f7608feb81ee015a876dcdebb7dad08f`
- Head commit: `d036fe5100e05b4aa099b8363e0c4679839b8335` (`handoff/r12-pr4952-r9g-p1`)
- Command: `python3 tests/mutation_table.py --scope changed --base 8eb4a0f4f7608feb81ee015a876dcdebb7dad08f --pin-killed --shard 4/4`
- Scope: 32 production file(s), 130 of 532 site(s) in shard 4/4, 41 of 41 recorded closures
- Result: Command exited with code `-1` (killed/timed out after ~600s) before writing any `tests/mutation_ledger/killed_by/*.json` files.
- Follow-up probe: `timeout 30 python3 tests/env_drift.py` exited with code `124` (timed out after 30s with no output), indicating the non-deferred `tests/env_drift.py` driver hangs or is slow in this environment.
- Pinned files written: 0
