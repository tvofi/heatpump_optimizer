# The next change: `coverage` in shards, with both scripts cut

1. **Close the three leaks in `tests/features.py` first.** `blocks.py join` refuses the script until then. Values: `logs/leaks.txt`.
   - Line 1508 sets the logger `heatpump_optimizer` to DEBUG and never puts the level back. `_d102_records` (line 9572) depends on it.
   - Lines 44814-44818 and 45562-45566 register the heat-curve consumer again without `stale` and `cooling`. From there on, no block of the script tests the restore of the heat curve on a stale plan. `_r11ar_st` (line 66518) shows it: in the whole run 4 restores and no write to `number.offset`, in a lane 5 and the write. Read in the code, the fix not tried: `mock.patch.dict` over `_CONSUMERS`.
   - Earlier blocks leave a stored file for the shared entry name `test_entry`; `_cconn_records` (line 31069) then logs 14 more lines. An entry name of its own for that block would do. Which block leaves the file was not traced.
   - The script may not grow (`tests/features_frozen_budgets.json`): it has 201 lines of room.
2. **Watch logger levels in the recorder** (`outside()` in `blocks.py`), so that the first kind of leak becomes a link.
3. **Use the lanes in `coverage` only.** In `closures` they gain nothing (`logs/replay3.txt`, arm B).
4. **The two held patches are rebased** on a7106c5777 (`coverage-patches/`). The selftests of closure, prelude and sweep pass there; `tests/entities.py` was not run on them.
5. **Where the recording lives.** 2.2 MB for `tests/features.py` (0.6 MB packed), 0.3 MB for the other. The approved design has main record it outside `gate`. The twin must be made in another hour, or clock values stay compared. A red recording must not be published: `record` exits 1.
6. **Every lane must draw from the same recording.** Lanes from two recordings divide differently; `join` refuses them (seen once here).
