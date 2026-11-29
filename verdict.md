Fix review: blocked 22fe4b9e6513c46fce730d2f266a22a47d5722bd mutation-vacuous: grid_fee.py:118 whole-number normalisation survives; a stored 15.0 window shows 60 and no check fails

bus-nonce: d944b24a12e16dbdb16cbabd790d5c98

Round: first (no prior verdict at any head of #3968).

## Block

- `custom_components/heatpump_optimizer/grid_fee.py:118` (`shown = str(int(minutes)) if minutes.is_integer() else ""`), mutated to `shown = str(stored)`: `tests/config_flow_steps.py` passes 746 of 746 (`ev/mutants.txt`, mutant M3). Under the mutant, `peak_window_shown` renders a stored `15.0` (and `'15.0'`) as `'60'` (`ev/m3_probe.txt`). The grid save's `_peak_window_as_int` then stores `60`, so an untouched Save turns a 15-minute window into 60. That is the invariant this PR enforces elsewhere (`_StoredValuesAlwaysFit`, and the Comfort section's shown == stored == saved), and it applies to the population the body names: installs that migrated a `'15'` text window on v10.1.3 to v10.1.9 now hold `15.0`. The body says "Any stored whole number is shown as its option", but the stored-window loop in `nightly_a5_after_migration_fits_every_page` checks only that the untouched submit is accepted, never what the page shows or saves. Any value falling back to the default passes. The body's own M3 (dropping the bool guard) is a different mutant. Repair: in that loop, also check `schema_default(shown, window)` against the expected option (`'15'` for `15.0`/`15`/`'15'`, `'60'` for `60.0`/`60`), or check that the untouched save stores the stored value's whole number. Then show that this mutant is killed.
  Carry: dismissed: blocking finding, repaired on this PR before merge

## Evidence

- Mutation proof (my driver `ev/mutant_driver.py`, each mutant over the whole `tests/config_flow_steps.py` at this head; output `ev/mutants.txt`): 13 mutants, 12 KILLED, 1 SURVIVED (M3 above). KILLED: M1 `_whole` -> `finite_float` (`FAIL the migration stores the window as the whole number ... [stored 60.0]`); M2 grid row back to `str(cur.get(...))` (4 FAILs, stored 60.0/15.0/45/nan); M4 renderer drops the default fallback (FAIL 45/nan/True); M5 `option_resubmit` posts the stored value (FAIL every options page's shown schema accepts the a5 resubmit); and each of the eight weekend/holiday rows reading only its weekday key (each FAIL names that row, e.g. `holiday_day_end_hour: (21, 22, 22)`).
- Null control: this head's `tests/config_flow_steps.py` and `tests/nightly_ha.py` over merge-base `456613c0cf` production: `8 of 746 checks FAILED`. All 8 are in the two new sections (7 grid, 1 Comfort) (`ev/null_control_base.txt`). At this head: `ALL 746 checks PASSED` (`ev/config_flow_steps_head.txt`). The body's `7 of 744` was at `b34a7a2386` with the first commit only, which is consistent.
- Class (step 6): every `_Computed` row in `_OPTION_FIELDS` at this head (12 rows: `solar_location`, the eight weekend/holiday rows, `dhw_windows_by_day`, `wood_furnace_enabled`, `peak_tariff_window_minutes`) reads its own stored key first. `_default_location`, `day_overrides_enabled` and `wood_furnace_on` each return the stored value when present. The class is closed in the diff. The body's select census (1 of 19 select rows on a repairable key) was not re-derived: its `select_census.py` is scratch, not committed.
- Figures re-derived at this head: `tests/structure.py` `STRUCTURE RATCHET PASSED`, `module_excess_loc 21598 <= 21598`; `tests/doc_claims.py` `ALL 445 checks PASSED`; `tests/closure.py select --files <the five files>` `MODE: SCOPED -- 29 script(s) run, 6 scoped out.`; `tests/env_drift.py --claims-only` `claims hygiene: origin/main ok`.
- Step 5: the three-dot diff touches no `VERSION`, `manifest.json`, `RELEASE_NOTES.md`, claim file, budget file or `tests/closures.json`.
- Merge: `git merge-tree --write-tree origin/main 22fe4b9e65` exits 0 (tree `0aed2468aa`), so it merges cleanly.
- Head: the body names `22fe4b9e6513c46fce730d2f266a22a47d5722bd`, which is the head I measured.
- CI: `merge_train.py classify 22fe4b9e65 --pr 3968` printed `WAIT ... pending: gate red: none` at every poll so far (`ev/classify_log.txt`). This verdict does not depend on CI: the block is a local measurement. The review packet's `introduced-red: unreadable` (instrument-self-tests in progress) was still unresolved.
- Owed reds: none concluded red at this head as of the last poll.
