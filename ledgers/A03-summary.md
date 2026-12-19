# A03 summary (D5-s4 slice: optimizer.py, thermal_model.py)

units=834 rowed=834 (text_ledger check over the seat: for these two files 0 unrowed, 0 orphan, 0 malformed;
the seat-wide unrowed=3288 belong to the seat's other files, not this slice)

Verdicts: claim=800, no-claim=34; true=737, unverifiable=55, false=5, stale=3.
- unverifiable = units that cite a past measured figure (%, SEK, MiB, "measured ...") which this pass did not re-run;
  the code statement around each reads true.
- false/stale rows (see ledger truth column):
  1. optimizer.py:2829 compressor_starts "space heating schedule" -> counts space+DHW (FINDING A03-1)
  2. optimizer.py:3134 _Horizon "These eighteen values" -> dataclasses.fields(_Horizon) = 42
  3. optimizer.py:1866 _multi_start_minimize "see the note beside the seed constants above" -> no refinement-cut note there (grep 'refinement': L1877, L5471 only)
  4. optimizer.py:4604 "Solar energy in the FUTURE (next 6-24 hours) / weight more heavily 6-12 h" -> only the 6-12 h slice is summed, no weighting
  5. optimizer.py:5957 _optimize_with_dhw "Decision variables [P_space, P_dhw]" (stale) -> the gradient solve's vector is P_space only, DHW planned first
  6. optimizer.py:6655 _replay_end_state "trajectories only carry room and slab" (stale) -> simulate_trajectory returns zones and buffer too
  7. optimizer.py:2491 classify_space_steps "no point in the LP" (stale) -> space solve is L-BFGS-B, not an LP
  8. thermal_model.py:2035 room_temperature "(or upper floor temp in two-zone)" -> area-weighted mean (FINDING A03-2)
  Only one finding per file is filed (brief rule); items 2-7 are rowed false/stale in the ledger, not filed.

Findings: 2 (both C1, low, hygiene), harnesses under $OUT/harness/A03/, both perturbations executed in a private
worktree (removed), both null controls clean.

C2: every backticked/role identifier resolves outside its own comment (mech.py token count over tracked .py/.js/.sh/.yaml/.md,
comments and docstrings of the seat files excluded): 3 non-resolving tokens, all formula symbols, not identifiers
(openblas_ f-string fragment, heat_in, c_ij). All 15 named paths resolve (git ls-tree at baseline). 71 issue refs not
checked (no GitHub reads).

C5 (measured, not filed: one finding per file is taken by C1): sentences over 40 words: optimizer.py 130 sentences in 93 units,
thermal_model.py 93 sentences in 76 units (text_ledger.sentences splitter, mech.json `long`). C4 not measured mechanically.

Non-findings (held, with check):
- worst Euler ratio at defaults "near 0.05" (thermal_model.py:154): computed 0.040 single-zone, 0.0483 two-zone.
- "0.1 kWh/°C is about 90 litres" (thermal_model.py:141): 86.2 L.
- DHW_HOURLY_DRAW_PATTERN "24 values, sum=24": len 24, sum 24.0.
- _price_guess_weights "[0.2, 1.0]", _dhw_space_starts / _space_only_starts seed lists match their docstrings (read).
- buffer_is_store "default 35 L tank": DEFAULT_BUFFER_TANK_VOLUME=35, BUFFER_STORE_MIN_VOLUME=100.
- configured_flow_heat_c "every caller passes pump_arbiter.FLOW_HEAT_C, the same 55 °C": one caller (pump_arbiter.py:433), FLOW_HEAT_C=55.0.
- "The options flow offers 0.5-15 K": config_flow.py:1604 _number(0.5, 15, ...).
- "The 95 °C ceiling" (wood): WOOD_TANK_MAX_TEMP=95.0. CHANNEL_ACTIVE_KW (0.05) under MIN_RUNNING_DRAW_KW (0.1) as stated.
- runs.edge_count counts on MIN_RUNNING_DRAW_KW as planned_draws_run's docstring says.

Coverage: every line of both files was read; every unit rowed. Verdicts "true" rest on reading the code each unit sits on
plus the identifier/path resolution; behaviour was executed only for the claims listed above and the two findings.
not_reached: none by unit; depth gap: per-unit execution was not done for the 737 true rows (read-checked).

for D6: none.
exposure: none beyond the brief's files.
