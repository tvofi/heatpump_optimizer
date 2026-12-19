# D17-k1 group D — grid tariff, peak tariff, fuse and peak guard, silent mode, grid fees, solar PV, scenario savings

Baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674, tree `$SCRATCH/wt`, all runs `PYTHONPATH=tests/hastub` from the tree root.
Universe: `python3 tools/audit/enumerate.py d17-features --kind option|options-step`, the 47 lines of `groups/D.txt`.

Method. Oracle per item from strings.json `options.step.<step>.data_description.<key>` and docs/configuration.md
(sections "Grid peak tariff", "Transfer fees and contract", "Fuse and peak guards", "Solar panels", "Scenario savings",
the "After saving" row) and docs/how-it-works.md "Capacity (effekt) tariffs" / "Living inside the peak", written before the
implementation was read. Each option was set through the real options flow (`HeatPumpOptimizerOptionsFlow.async_step_<step>`),
the saved entry re-read by a fresh `HeatPumpOptimizerCoordinator` (the restart), and the effect checked in a real solve
(`async_run_optimization`, in-process optimizer, rig of `tests/plants.py:_r9f13_make`) feature-on vs feature-off,
plus the named state changes (Thursday vs Saturday, Jan vs Feb-Mar mask, month rollover Jan 31 -> Feb 1, local time under
`HASTUB_TZ=Europe/Stockholm`). Probe scripts (not harnesses) are in `$SCRATCH/Dpriv/p*.py`; finding harnesses are in
`dev/audit/rounds/r12pre/D17-k1/D/` of the tree.

## Findings

- **D17-k1-D1** (medium, bug) — `grid_fee_rules`: a newline or `;` between a rule ending in a digit and a rule starting with a
  digit is read as a decimal comma, so documented two-rule texts are refused (`invalid_grid_fee_rules`) and a stored one plans
  no fee. `fee_rules_line_join.py`: refused=8/8, misplanned=8/8; null (lines swapped) 0/8, 0/8; `--fix` 0/8, 0/8.
- **D17-k1-D2** (medium, bug) — `dso_product`: the selected product is re-applied on every grid_fees save; rule edits on that
  page are discarded and peak-tariff edits on the Grid page are reverted by the next grid_fees save.
  `dso_product_reapply.py`: edits_lost=6/6; null (product none) 0/6; `--fix` 0/6 with selection_writes=2/2 both arms.
- **D17-k1-D3** (medium, bug) — `silent_mode_windows`/`silent_mode_power_fraction`: the on/off-compressor shortfall inside the
  schedule is published as `idle_fuse` ("Capped by the fuse") with no fuse configured. `silent_cap_reason.py`:
  fuse_blamed=32 steps; `--no-silent` 0; null without window 0; real fuse arm 192 (label right there).

## Per item

| item | verdict | evidence (command / number) |
|---|---|---|
| option grid.after_save | non-finding | p10/p1-style flow drive: `menu` -> menu `menu_grid` (grid, grid_fees, grid_connection, back), `close` -> create_entry; `after_save` absent from entry.options |
| option grid.peak_tariff_distinct_days | non-finding | Dpriv/p3.py (peaks seeded 2 kW): plan 15-min max 4.968 (on) vs 4.720 (off); Dpriv/p18.py tracker over 4 h: distinct on keeps 1 peak/day, off keeps 3 |
| option grid.peak_tariff_enabled | non-finding | p3: projected billed peak 5.0 kW off -> 2.0 kW on, objective 15.800 -> 16.408; no reference peak = term off, documented (how-it-works "Capacity (effekt) tariffs"); p25 flow->restart cfg True |
| option grid.peak_tariff_hours | non-finding | p3: 07:00-19:00 factor 0 -> plan cost 10.463 vs factor 1 8.720; p21 under Europe/Stockholm window factors 1 for local 07-18, 0 for 19-06; p18 tracker records 06-07 at factor 0.5; p29 refuses `Foo` |
| option grid.peak_tariff_months | non-finding | p3: `Feb-Mar` in January plans identically to off (cost 10.668, proj 0.0), `Jan` = on; p18 tracker records nothing outside mask; p26 Jan 31 plan: factor 0 for Jan windows, 1 from Feb 1 00:00 |
| option grid.peak_tariff_offpeak_factor | non-finding | p3 hours arm f0 vs f1 (above); p18 Saturday weekdays_only f0.5 records 2.0 for a 4 kW window, f0 records none |
| option grid.peak_tariff_peaks_averaged | non-finding | p3: marginal price 200/1 = 200 vs 200/10 = 20 in the solve config; plan max 4.768 vs 4.358 |
| option grid.peak_tariff_price_per_kw | non-finding | p3: 45 vs 200 -> solve price 15.0 vs 66.7, plan 15-min max 4.039 vs 4.968 |
| option grid.peak_tariff_weekdays_only | non-finding | p3: f0 Thursday proj 2.0, Saturday proj 0.0 (24 h horizon all weekend); p18 tracker Saturday f0 records none |
| option grid.peak_tariff_window_minutes | non-finding | p3: 15 -> peak_cost 133.333 at proj 4.0 vs 60 -> 0 at proj 2.0; p18 tracker 15-min windows; p25 '15' stored as int 15 |
| option grid_connection.after_save | non-finding | menu -> `menu_grid`; close -> create_entry |
| option grid_connection.fuse_guard_enabled | non-finding | p6: 10 A 1-phase on -> plan max 2.300 kW, off -> 5.000; p7 with house meter 1.5 kW -> 2.180, 3 kW -> 0.680 ("after the rest of the house"); p30 6 A at -15 C -> comfort_at_risk event fires (cause comfort_floor) |
| option grid_connection.main_fuse_amperes | non-finding | p6: 0 with guard on -> max 5.0 (dormant); p17 headroom: fuse 0 no tariff -> available False, fuse 0 + tariff -> limit_source "capacity tariff with no peak reference yet", 16 A -> limit 11.04 |
| option grid_connection.main_fuse_phases | non-finding | p6: 10 A 3-phase -> cap 6.9 kW, plan max 5.0; 1-phase -> 2.3 |
| option grid_connection.peak_guard_enabled | non-finding | p16: listener registered only when on (False/True); 5 kW over a 3 kW threshold -> suppressing on the 2nd reading; tank 50 C: plan hot water in the window 2.82 kW -> 0 while suppressing; p28 heat-curve entity nudged 2 K (3.0 -> 1, within band); p19 field absent with no hot water and no heat-curve output |
| option grid_connection.peak_guard_margin_kw | non-finding | p16: 2.8 kW projection vs 3.0 threshold: margin 0.5 engages, 0.0 does not; margin 1.0 engages at 2.3 |
| option grid_connection.silent_mode_power_fraction | non-finding (effect) / see D17-k1-D3 (report) | p8: 0.6 caps the window at 3.0 kW of 5, 1.0 caps nothing; p20: 0.5 and 0.3 clamp to the 0.6 floor (3.0); with a 2.3 kW fuse the lower (2.3) applies; on/off shortfall published as idle_fuse -> D3 |
| option grid_connection.silent_mode_windows | non-finding (effect) / see D17-k1-D3 (report) | p8: 22:00-10:00 wraps midnight (04-09 capped, 10+ not); p7 `weekend 08:00-14:00` caps Saturday (3.0), not Thursday (5.0); p21 local hours under Stockholm; p19 a 10-min frame refused, a cleared field over a setup value stores '' |
| option grid_fees.after_save | non-finding | menu -> `menu_grid`; close -> create_entry |
| option grid_fees.contract_fixed_price | non-finding | p13: 10 kWh/8.00 booked: price 0 -> no `fixed_sek`; 1.0 -> fixed_sek 10.0, cheapest hourly_spot |
| option grid_fees.dso_product | D17-k1-D2 | dso_product_reapply.py edits_lost=6/6 (null 0/6); first selection writes rules, mode rules, peak tariff on and its fields (p11) |
| option grid_fees.grid_fee_entity | non-finding | p9: sensor 0.4 -> +0.40 on every planned step; with fixed 0.1 -> +0.50 |
| option grid_fees.grid_fee_fixed | non-finding | p9: mode none + fixed 0.3 -> +0.00; rules + fixed 0.1 -> +0.10 off-rule, +0.35 in-rule; entity + 0.1 -> +0.50 |
| option grid_fees.grid_fee_mode | non-finding | p9: none -> 0, rules -> rule fee, entity -> sensor value |
| option grid_fees.grid_fee_rules | D17-k1-D1 | fee_rules_line_join.py refused=8/8 misplanned=8/8 (null 0/8); otherwise p9: `Mon-Fri 06:00-22:00 = 0.25` Thu 06-21 +0.25, Sat 0; `Jan = 0.05` +0.05; `= 0,25` +0.25; p21 local hours under Stockholm; p26 `Feb = 0.3` applies from Feb 1 00:00 in a Jan 31 plan |
| option scenario_savings.after_save | non-finding | p22: menu -> `menu_savings_energy`, close -> create_entry |
| option scenario_savings.scenario_currency_factor | non-finding | p15: price entity 0.3 x 10 -> scenario_price 3.0, booked 6.0 for 2 kWh baseline; external x 10 -> 3.0 |
| option scenario_savings.scenario_entity | non-finding | p15: price_entity / external read 0.3 from the entity; p22 price_entity without entity refused `scenario_entity_required` |
| option scenario_savings.scenario_flat_price | non-finding | p15: 1.0 -> 1.0, 2.0 -> 2.0 per kWh; baseline 2 kWh booked 2.0 / 4.0 |
| option scenario_savings.scenario_offset | non-finding | p15: spot 0.683 x 2 + 0.1 = 1.4666 |
| option scenario_savings.scenario_savings_enabled | non-finding | p15: off -> no pending field, no scenario ledger lines; disabled with flat 2.0 -> none |
| option scenario_savings.scenario_scale | non-finding | p15 (scaled arm above) |
| option scenario_savings.scenario_source | non-finding | p15: template vs external_integration resolve from template vs entity |
| option scenario_savings.scenario_template | non-finding | p15: flat / scaled / price_entity each resolve as documented, before grid fee (fee added at booking) |
| option solar_pv.after_save | non-finding | menu -> `menu_savings_energy`, close -> create_entry |
| option solar_pv.pv_enabled | non-finding | p13 (summer day, 800 W/m2 noon): off -> surplus 0 kWh, cost 6.497; on 5 kWp -> 14.80 kWh surplus, self-consumed 4.09 kWh, cost 5.022; disabled with kWp set -> 0 |
| option solar_pv.pv_export_price | non-finding | p13: export 0.0 -> self-consumed 4.09 kWh, 0.3 -> 2.604 kWh (surplus priced at compensation) |
| option solar_pv.pv_export_price_entity | non-finding | p13: entity 0.9 replaces fixed 0.3 in the solve (pv_export_price 0.9), self-consumed 0.383 kWh |
| option solar_pv.pv_forecast_entities | non-finding | p14: a 1.0 kW forecast replaces covered steps (surplus 0.6 = 1.0 - 0.4 base), efficiency 0.5 not applied to covered steps; stale (30 h) falls back to the model |
| option solar_pv.pv_peak_kw | non-finding | p13: 5 -> 14.80 kWh, 10 -> 34.00 kWh surplus |
| option solar_pv.pv_production_entity | non-finding | p14: 4 kW reading -> step 0 surplus 3.6 (later steps modelled); 20 kW reading capped at 5 kWp -> 4.6 |
| option solar_pv.pv_system_efficiency | non-finding | p13: 0.8 -> 14.80 kWh, 0.5 -> 7.73 kWh |
| options-step grid | non-finding | p31: reachable from Savings, grid & solar -> Grid tariffs & fuse protection; renders the 9 peak-tariff fields + after_save; purpose (capacity charge in the objective) shown by p3 |
| options-step grid_connection | non-finding | p31 reachable; fuse cap, peak guard, silent schedule each act (rows above) |
| options-step grid_fees | non-finding (purpose) / findings D1, D2 | p31 reachable; fees reach the plan prices (p9) and contract comparison (p13) |
| options-step scenario_savings | non-finding | p31 reachable, placeholders currency/external_offer supplied; booking as above |
| options-step solar_pv | non-finding | p31 reachable; surplus pricing as above |

Restart: p25 drives one non-default value of every option field through its page and reads it back from a fresh coordinator's
`EntryConfig` (all equal; grid_fee_mode/rules read through `GridFeeSchedule.from_config`, exercised in p9); p17 the peak tracker's
peaks survive `_async_save_accuracy` -> new coordinator `_async_load_accuracy` ([2.0, 2.0, 2.0], threshold 2.0).

Null controls on cost/gain claims: PV and capacity-tariff effects were measured against the feature-off arm of the same day;
no gain is claimed by any finding (D1/D2 key on refusals and stored values, D3 on published reasons).

## not_reached

None. Not exercised within the items: `grid_fee_entity` / `pv_export_price_entity` unit conversion (no documented unit rule);
DST-transition days for silent windows and peak hours (local-time behaviour checked on a January day only).

## Leads (outside D17, no harness)

- D0 (price optimality), `custom_components/heatpump_optimizer/coordinator.py` solve record (`_tariff_fields(tariff, threshold)` at
  ~6136-6152) and `tariff.py:PeakTracker.threshold_kw`: a plan that crosses a month rollover prices the new month's windows
  against the closing month's threshold (Dpriv/p26.py: Jan 31 12:00 plan, threshold 2.0 kW applied to Feb 1 windows) while
  the new month starts with no reference; worth checking whether those windows should be billed from zero or left off.
- D16 (actuator writes), `heat_curve.py:offset_target`: the peak guard's 2 K nudge is cut by `heat_curve_offset_band_k`
  (Dpriv/p28.py: displace -2.1 -> written -3 instead of -4 while suppressing); check the documented "nudge down" against the band.

## exposure

Read: README.md (grep only), docs/configuration.md (Grid peak tariff, Transfer fees and contract, Fuse and peak guards,
Solar panels, Scenario savings, After saving row, Pre-fill rows 140-160), docs/how-it-works.md (Capacity tariffs, Living
inside the peak, ~800-860), docs/automations.md line 148, strings.json options steps grid/grid_connection/grid_fees/
solar_pv/scenario_savings and selector options. No dev/audit/rounds/* other than this directory, no registers, no GitHub.

universe=47 examined=47
