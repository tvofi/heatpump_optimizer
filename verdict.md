Design review: revise 04128174f12d430e83c3b5cdc00711d1633b1b4d class-open: the step-back enumerator does not see an age that arrives through a helper or a method, so at least three sites, the plan's own staleness among them, are neither covered nor carried by name

- **Reviewed:** revision 2 against revision 1 (`bbd54dbc63`) and the verdict at `d59c631100`. Measured on `origin/main` `29be5a7849` (`module_excess_loc` budget 21365), where the spike applies without conflict. Paths without a directory are under `custom_components/heatpump_optimizer/`.
- **Token count:** not reported by the harness.

The code shape is right and nothing in it has to change for point 1, which is a repair of the enumerator and of the carried list. All five findings with a text are fixed by the spike.

## The question: must this group change `coordinator.py`?

**No. The boundary can be cut without it, and I recommend that.** The only hunk there is `_fold_away`, one of the four checks of D7-s3-05. No other finding or sibling this group covers needs the file.

- **No boolean reaches it.** `min_temperature` is `opt.min_temp`, and the away target is `parsed.away_temperature`; both come through `EntryConfig`, whose parser is `finite_float`. Measured: a stored `True`, `False` or NaN gives 19.0 and 16.0, the defaults. During recovery, when the target is a comfort temperature, `_fold_away` returns before it compares them.
- **Cost for the finding.** Its Metric reads 1 instead of 0 of 4. The other three sites, the P1 count (72 instead of 71) and all null controls hold.
- **Cost for the budget.** The hunk also pays for the others: without it `module_excess_loc` is 21368 against 21365. Three lines pay for it, tried here: in `_same_setting`, `if (mixed := isinstance(stored, bool) != isinstance(posted, bool)) or stored == posted: return not mixed` (2 lines), and the cache test of `dhw_inlet_reference` as one walrus condition (1 line). Then it is 21365, no budget is breached, and `proto/probe.py` is unchanged at the three sites.

`decision: orchestrator`: leave `_fold_away` out and free the slot, or keep it and hold one. If it is left out, D7-s3-05 is not closed by this group: the row says 3 of 4, and `_fold_away` goes by name to a group that edits the file anyway. R12-SEAM-entry-config-F lists `coordinator.py` in the roster draft at `4591a77583`.
Carry: R12-MOVE-M1-INPUT-BOUNDARY (item m1-coordinator-slot)

## Revise point

1. **`class-open`, "Sibling sites", and `proto/elapsed_window.py:20` `HELPERS`.** The note says the command lists each comparison of an elapsed time with a window, and counts 57 open. Every one of the 57 is named in the note, and 5 + 7 + 45 adds up. But the command knows five helper names and otherwise follows a name only inside one function. An age made by `_utc_age_seconds`, `_age_s` or `hours_since`, or handed over as an argument, is invisible to it. Found this way:

   | site | set back 0 / 60 min / a day | how |
   |---|---|---|
   | `coordinator.py` `_plan_is_stale`, through `_plan_age_minutes` (clamped at 0) | stale after 91 / 151 / 1531 min | run |
   | `pump_signals.py` `read`, `last_good_age_minutes <= MODE_LAST_GOOD_MAX_AGE_MINUTES`, from `coordinator.py` `_utc_age_seconds` | last good mode dropped after 181 / 241 / 1621 min | age against the limit run; the branch in `read` read, not run |
   | `dhw_planner.py`, `hours_since` against the elastic minimum interval, from `legionella.py` `hours_since` (clamped at 0) | the same shape | read, not run |
   | `heat_curve.py` `_age_s`, against `HELD_GRACE_S` and against the dwell | negative until the clock catches up | age run; its docstring states this as intended |

   The first matters most: while the plan does not read as stale, the pump keeps following it. It is one of the coordinator's sites, so covering it here is not wanted.
   Fix wanted: teach the command these helpers and ages passed between functions, or state in the note what it cannot see and add a second search (`git grep -nE '_utc_age_seconds|_age_s\(|hours_since|age_minutes'`). Then add each site found to the carried list by name, or to "No fault" with the reason, and correct the counts. No code of this group changes.
   Carry: R12-CLASS-CLOSE-PRODUCT (item m1-step-back-helpers)

## The rulings

- **(a) step-back siblings.** `allow_on` and `_probe_waits` are one line per site, as ruled, and `_fit_waits` is the same. Minutes to act, set back 0 / 60 / 1440: `allow_on` 10 / 10 / 10 (main 10 / 70 / 1450); both experiment clocks 10080 / 0 / 0 (main 10080 / 10140 / 11520); a second probe an hour after the first is refused. Open only in the list, point 1.
- **(b) text and numpy scalars.** `"20"`, `np.float32(20)` and `np.int64(20)` are refused at all three sites on main and on the spike, and the plan pins them with a mutant. Held. Revise point 2 of the first verdict is closed.
- **(c) files.** The note follows the ruling. The roster draft at `4591a77583` still lacks `const.py`, `valve_store.py` and `tests/features_actuation.py`, which the shape needs. `decision: orchestrator`.
  Carry: R12-MOVE-M1-INPUT-BOUNDARY (item m1-roster-files)
- **(d) four without a text.** Named as unbuilt open carries. Held.
  Carry: R12-MOVE-M1-INPUT-BOUNDARY (item m1-unbuilt-four)

## D14-s3-93

Handled in this group. The judge's harness, arm `s3_03` at `da482b32d7`:

| | main | spike |
|---|---|---|
| pump-origin energy at the gap | 0.00 kWh | 8.99 kWh |
| excess free heat over 6 h | 6.53 kWh | 0.00 kWh |
| no gap, and separate tanks | 0.00 kWh | 0.00 kWh |

`proto/provenance_gap.py` gives 8.99 kWh for each of the four missing readings, and after a 2 h gap. The owner is right: `valve_store.py` keeps the question whether a plant couples. The roster draft's row does not list the finding yet.
Carry: R12-MOVE-M1-INPUT-BOUNDARY (item m1-d14-s3-93-row)

## Checked and held

- **Findings.** `proto/probe.py`, main then spike: D1-s2-10 1.6667 and 1.0; D1-s2-79 120 min and 0; D1-s3-84 2 and 0; D7-s3-05 4 and 0. The null pairs do not move.
- **Counts.** Step back 57 and 54 open; P1 75 and 71 at this main.
- **Suites on the spike:** `features_inputs`, `features_actuation`, `config_flow_steps`, `open_meteo`, `dst_checks`, `block_duty` and `physics_metamorphic` pass. `features_model` and `finite_boundary` fail one check each, the same check with the same text on main, so neither is the spike's. `structure.py` reports no breach. `features.py`, `entities.py` and `golden.py` were not run in this review.
- **First verdict's notes:** the assistant tail, the forms row, the stack heads and the NaN step are all in the note.

## Notes for the fixer

- `design/learners-sysid-f` is approved at `c057a1ae2d` and changes the one-hour limit inside `account_provenance` to the detector's `max_sample_hours`; it also edits `sysid.py`. The two concerns differ, but the hunks meet, and the note does not name it. Whichever merges second passes the limit through `_split_wood_energy` and runs both harnesses again. The serial order is `decision: orchestrator`.
  Carry: R12-MOVE-M1-INPUT-BOUNDARY (item m1-sysid-f-overlap)
- The two checks that fail on main, `R11-D12-no-indoor-learners row 11` in `tests/features_model.py` and the saved-back instant (#4481) in `tests/finite_boundary.py`, were seen in this review's container only. Read them again before blaming the branch.
  Carry: R12-MOVE-M1-INPUT-BOUNDARY (item m1-red-at-main)
