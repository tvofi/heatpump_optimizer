PR: #4970
Head: e760bbdd5d85b1bff5ece4b29484d59689ee1926
Branch: origin/handoff/r12-pr4970-r9
Main: 5316ce35843dce194572cc44c6ccf5796ab4b40a
Merge-Base: 4b559714ef6ed1d2aa1876036241ed89a947bfb3
bus-nonce: e760bbdd
Status: PASS
Gate-Status: PASS
Checks: structure,guard_pins,features_dhw,mutation_table

## Scoped Stand-In CI Receipt (`PR #4970`)

Verified at exact head `e760bbdd5d85b1bff5ece4b29484d59689ee1926` against merge-base `4b559714ef6ed1d2aa1876036241ed89a947bfb3` (`origin/main` at `5316ce35843dce194572cc44c6ccf5796ab4b40a`).

Note on `python3 -I`: `tests/guard_pins.py` and `tests/features_dhw.py` require `PYTHONPATH=tests/hastub` (as configured in `tests/run.sh` and each script's header docstring) so `tests/hastub` provides `homeassistant.util`. Under `python3 -I` (isolated mode, which ignores `PYTHONPATH`), both scripts fail on import before running any assertions. When executed with `PYTHONPATH=tests/hastub python3`, both pass all assertions cleanly. Both invocations are recorded below.

## Check Results

| Check | Command | Exit Code | Summary | Log |
|---|---|---|---|---|
| `structure` | `python3 -I tests/structure.py` | `0` | `STRUCTURE RATCHET PASSED` | `logs/structure.log` |
| `guard_pins` (with `tests/hastub`) | `PYTHONPATH=tests/hastub python3 tests/guard_pins.py` | `0` | `ALL 663 GUARD PIN CHECKS PASSED` | `logs/guard_pins.log` |
| `guard_pins` (isolated `-I`) | `python3 -I tests/guard_pins.py` | `1` | `ImportError: cannot import name 'util' from 'homeassistant'` (`-I` strips `tests/hastub`) | `logs/guard_pins_isolated.log` |
| `features_dhw` (with `tests/hastub`) | `PYTHONPATH=tests/hastub python3 tests/features_dhw.py` | `0` | `ALL 199 FEATURE CHECKS (DHW SEAM) PASSED` | `logs/features_dhw.log` |
| `features_dhw` (isolated `-I`) | `python3 -I tests/features_dhw.py` | `1` | `ModuleNotFoundError: No module named 'homeassistant.util'` (`-I` strips `tests/hastub`) | `logs/features_dhw_isolated.log` |
| `mutation_table` | `PYTHONPATH=tests/hastub python3 tests/mutation_table.py --scope changed --base 4b559714ef6ed1d2aa1876036241ed89a947bfb3 --max 0` | `0` | `247 unpinned site(s) of 11965 candidate sites, 247 at the ratchet base`; `MUTATION TABLE PASSED (empty pool)` | `logs/mutation_table.log` |
