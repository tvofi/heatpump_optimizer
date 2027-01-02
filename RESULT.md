INCOMPLETE: x4-pages, step 1 (01:18Z). Read whole: message-path, all-well, look-back, day-record, one-record, input-ranking, help-page. First-hour has no note yet.

# Do the pages' designs fit together?

Heads read: designs message-path da1a06c1d6, all-well f42d3fac78, look-back 01eb205172, day-record 0fb1b3e8d2, one-record 769347bf79, input-ranking 7cec675c63, help-page 1670858cb9. Builds: message-path f11caab3fb, notices 01a849b88d, help-page c226d3c9c0, settings-table 76ab98b615.

## Contradictions, heaviest first

1. **The reader of standing notices that two designs name is not in the build.** Message-path's note owes R13-ALL-WELL `issues.standing(hass, entry_id)` (its commit 2), and all-well's line reads it as id -> ignored. The build at f11caab3fb has no `standing`: `issues.up_now` returns id -> (text key, placeholders) and leaves out every ignored notice; `issues.known` returns bare ids. All-well's rule "ignoring never silences `too_cold`, `act_now` or `no_plan`" cannot be kept from `up_now`: an ignored `house_cold` would read `well`. `issues.described`, which all-well's sensor sketch calls for `because`, does not exist either. Smallest change, in the message-path build: one reader of the registry that keeps the ignored flag, `up_now` being its not-ignored part. Proven by `git grep "def standing"` over the build (none) and `issues.py` 277-285.
2. **All-well moves 103 lines that input-ranking deletes.** All-well's commit 4 pays for its sensor by moving `_numeric_samples`, `_gap_energy_rate`, `_GapTerms`, `_gap_probe_terms` (`sensor.py` 2831-2943 on main) to `topology.py`, renamed without the underscore. Input-ranking's commit 2 deletes the same four by their old names, with `rank_sensor_gaps`; the plan's note on R13-INPUT-RANKING says the gap terms become one record "here, not earlier". The plan has no edge between the two. Smallest change, in all-well's note: commit 4 needs no payment once input-ranking's commit 2 is on main (`sensor.py` is lighter by more than the sensor adds); if all-well lands first, input-ranking's list must name the moved functions in `topology.py`.

## Followed and found right
- `cold_unwatched` and the line: all-well's column maps it to nothing, so a house without a room sensor reads `room_not_measured`, as the plan asks.

## Unread
- settings-table and notices builds in depth; first-hour's prototype; the floors the help page and the cold alarm each use; the day record's reader; the shared table.
