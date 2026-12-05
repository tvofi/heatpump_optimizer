Fix review: blocked 7c412fc19c872178e519f21ffbb4494943c0f940 code-defect: a wood month's saving_wood_cost label on the receipt event, the sensor and the card is read from the current config, not from the row it labels, so withheld wood months go unexplained and a priced month can be labelled not counted

bus-nonce: c725228733df4e08041af81bbc35381c

Round 1 (first review, scope full). Head measured: 7c412fc19c872178e519f21ffbb4494943c0f940, which is the PR's live head.

## Block

- **The label is read from the payload, not from the month row (custom_components/).** The ledger row carries the truth (`ledger.MonthlyLedger._fuel_columns` sets the row's `saving_wood_cost` to `not_counted` exactly where `savings_sek` is withheld). Every surface stating a month's saving reads `wood_fuel.saving_wood_cost(data)` instead. That function answers from the firewood price in force now (`WOOD_FUEL_PRICE_KEY`), not from the month:
  - `notifier._monthly_receipt` (the event's `saving_wood_cost`);
  - `MonthlySavingsSensor.extra_state_attributes`;
  - the card's `woodNoteKey`, which feeds both the receipt and the table note through `st.attributes.saving_wood_cost`.

  The reviewer's probe `ev/probe_row_vs_payload_label.py` (output in `ev/probe_row_vs_payload_label.out`) found two cases:
  - **A, deterministic on every priced wood house at upgrade.** The upgrade month has no `FUEL_BASIS_META`. Its row reads `{'savings_sek': None, 'saving_wood_cost': 'not_counted'}`, but the receipt fires `{'saving_sek': None, 'saving_wood_cost': 'estimated'}`. On the card, the table row for that month carries no badge (`tr()` badges `old_basis` and `below_meter_floor` only), and the page note says "The saving subtracts an estimated firewood cost". The withheld month is never explained. The approved design's section 6 has "the card says the firewood price or sensors are missing" for such a month. The same happens to any month with unpriced hours, such as a detector-off span, once the house is estimable again.
  - **B.** A priced month (`savings_sek -80.0`, `fuel_sek {'wood': 120.0}`, row `estimated`) has its receipt read after the price stops being estimable. The receipt fires `saving_wood_cost: 'not_counted'`. The blueprint then says "Firewood's cost is not counted" next to a saving that subtracted 120 SEK of firewood.
  - **Null control:** the same rows read while the payload agrees with them give matching labels.

  The fix: each surface reads the row's own `saving_wood_cost`. That means the receipt reads `saving.get("saving_wood_cost")`, and the card's receipt and table read the row's key, with a per-row badge for a withheld wood month. The sensor attribute and the planned saving can keep the payload predicate. `docs/automations.md`'s list of `saving_sek` null reasons also leaves out the two new ones (unpriced wood hours, and a month booked before the fuel line). The current tests feed `_wc_receipt` the no-wood rows `_wc_bare` only, so no check compares a label with its row.
- **Surviving mutants on the diff's production lines.** All three survived `features_surface.py && features_plan.py` (`ev/mutants_A.txt`, `ev/mutants_B.txt`), and none is on the body's pinned list:
  - `m2_fuel_unscaled_by_factor`: `ledger.py` `_fuel_columns` `self.line(key, name)["sek"] * factor` changed to drop `* factor`. Every fuel check uses a closed month (factor 1.0), so the open month's pro-rata estimate, which scales `baseline_sek` and `actual_sek` by `coverage_factor`, would subtract unscaled fuel undetected. `grep` finds no booked fuel line in `tests/entities.py` or `tests/features.py` either.
  - `m4_basis_stamp_every_booking`: `if first and pending.get("wood_heated") is not None:` changed to drop `first`. No check drives a month whose wood is configured mid-month, after bookings without wood keys.
  - `m11_price_needs_no_tank_probe`: `and config.get(CONF_WOOD_TANK_TOP_ENTITY)` removed from `wood_fuel_sek_per_kwh`. `_WC_NO_SENSOR` evidently lacks another input as well, so the tank-top term alone is unpinned.

## Evidence

- RESULT mutants (reviewer's own spec `ev/mutants_spec.json`, `mutant_run.py --spec`, cmd `features_surface.py && features_plan.py`, two halves; NULL SURVIVED in both): KILLED m1_ledger_saved_no_fuel, m3_book_fuel_no_dt, m5_planned_no_dt, m6_space_site_no_fuel, m7_dhw_site_no_fuel, m8_event_optional_off, m9_coord_no_fuel_price, m10_settlement_heat_ignored. SURVIVED m2, m4, m11 (Block above). Also SURVIVED m12_sensor_attr_dropped under these two drivers. `tests/golden/coord_all_features.json` records that attribute, so `tests/golden.py` likely kills m12, but this reviewer did not run it.
- RESULT kernels: `cloud-setup.sh --kernels` running `features_plan.py`: `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none` (`ev/kernels_features_plan.txt`).
- RESULT seam scripts at head: `ALL 520 FEATURE CHECKS (surface) PASSED`, `ALL 120 FEATURE CHECKS (PLAN SEAM) PASSED`. Both match the body.
- RESULT harness (the fixer's; the finder has none, since this is an owner ruling): `r11_owner_wood_cost_saving.py`, sha1 2a1df62eb512daddf6b4aba13c55955228c9b642, exits 0 at head. Its RESULT lines match the body's figures (drop 3.552632, objective 15.756973297359364 on both sides, ledger line 18.75 kWh / 7.401315789473684 SEK, counterexample b=0.8 u=0.2 o=0.2 floor 24.00 raw 0.00). At the merge base 37086c73d85b it exits 1 with `AttributeError ... 'wood_fuel_sek_per_kwh'`, as the body states (`ev/harness_head.txt`, `ev/harness_base.txt`).
- RESULT drift: `env_drift.py --all 37086c73d85b` printed `NO UNCLAIMED DRIFT: 56 scenario(s)` and `NO STALE FIXTURE`. The only claim is `coord_all_features`, under `claims-for` 10.2.0, which equals `VERSION`.
- `VERSION`, the manifest and `RELEASE_NOTES.md` are untouched (an empty three-dot diff).
- `git merge-tree --write-tree origin/main <head>` exit 0: no conflict.
- `git diff merge-base...origin/main -- dev/governance/roles/` is empty, so the contract is current.
- CI: `merge_train.py classify` printed `APPROVAL-OWED 7c412fc19c872178e519f21ffbb4494943c0f940 3 budget raise(s), first tests/structure_budgets.json: class_excess_loc: 17011 -> 17056 (a cap went up) ...` with rc=4. This review treats the head as GREEN. The block is on code, not CI.
- Budget raises (`class_excess_loc` +45, `max_class_loc` +1, `module_excess_loc` +38) are under the mandate 6893738184 that the body cites. The listed payments were judged plausible. The repair above will move these figures, so they are re-owed at the next head. The structure figures and the archscore were not re-derived here; CI's `arch-score` was read as success.
- The body's red-check answers (`tests / fast` 2/4 doc ratchet, `tests / mutation`, `budget-raise-gate`, `tests / replay` not owed) name each red that is in the owed set. Read, not re-derived.
- Steps 1 and 3 were run with the reviewer's own mutants (above) and its null probe; the body's mutant list was not re-run line for line.
- A stray untracked path `".git\n/"` exists in the seat's checkout. It does not come from this review and was left alone; nothing but this probe ref is pushed.
