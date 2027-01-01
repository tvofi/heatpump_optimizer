# Seam: the cycle that reads, decides, stores and restores

66 findings: 64 keep, 2 merge, 0 done, 0 refuse. No product fix since the baseline cures one whole; #5071 and #5072 touch D1-s2-01 and D1-s3-75 and leave both open. Lines are at main 080843615d9, in `custom_components/heatpump_optimizer/`.

## A. Mechanisms that cure several findings, in the order I would build them

**entry-last-save** (3: D15-s1-72, D15-s3-09, D15-s3-75). Owner `entry_tasks.py`. `EntryTasks.at_end(name, save)` takes each module's last save once and runs it at the unload and at Home Assistant's stop, which unloads nothing; the first one settles the open interval into the energy totals and the ledger. Closes by construction "saved hourly and at unload only" if a check refuses a throttled save with no `at_end`. Size M. Files: entry_tasks, debugger, slab_keep, room_record, fault_log, boost (`persist_room_source` has the same hole, no finding), `__init__`, coordinator. Before it: replay-real-home-assistant; entry-left-prune goes in the same pull request. Group: none. Harm: a longer stop (keep `END_WAIT_S` as the bound); an interval settled twice if the setup pairs it again; the energy save must come after the settlement. It books up to the stop, not the time Home Assistant was down.

**weather-feed** (2: D1-s2-01, D1-s3-01). Owner: a new `weather_feed.py`. One object holds the rows, when they went stale, and the single answer to "what does the plan stand on now": usable rows, else the entity's live temperature, else the held rows; a reply is accepted only with a usable temperature, and no reader has a 5.0 default. Closes the invented-temperature class for this feed. Size M-L. Files: coordinator, new module, tests/layout.json, payload if the fallback is disclosed. Before it: nothing; conflicts with any branch in `_weather_series`. Group: none. Harm: the entity's live temperature would now beat the last day #5071 repeats; decide that order in the brief. A gap inside a reply should be interpolated, not refused.

**slot-active** (4: D12-s2-71, -72, -73, -78). Owner `inputs.py`. One table says for each optional slot when anything reads it, and `InputReader.read` answers `not_configured` for a slot not in use; the health record, the price-unit notice, the PV export price and the set-point check ask that table. Closes P2 for reads that go through the reader; the two slots of the compressor frequency get a key each. Size M. Files: inputs, coordinator, setpoint_check, scenario_offer. D12-s2-78 is medium and one line: ship it first, alone. Before it: nothing. Group: R12-CLASS-CLOSE-PRODUCT (feature-ungated roll-up). Harm: five of the eight slots still feed a shown value when live, so the predicate is "something reads it", not "the feature is on"; a wrong row silently hides a real sensor, so test every row both ways.

**replay-doc-complete** (3: D15-s3-03, D15-s2-77, D15-s1-73). Owner `replay_doc.py`. The document gains each select's live option list, the last report read from the recorder's own column, and structured settings (windows, quiet hours, fee rules) parsed and written by their own shape; every key it drops is listed by name. Closes "dropped without a word" by construction, not "dropped". Size M. Files: replay_doc, debugger, setup_history, tools/replay/export.py, tests/replay.py. Before it: nothing. Group: none. Harm: privacy. A structured setting must be re-serialised from its parsed value, never passed as text, and option labels holding a digit are cut on purpose today.

**replay-real-home-assistant** (2: D15-s3-01, D14-s3-03). Owner: the test harness. One task double that returns a task, and recorded rows delivered to the registered listeners between cycles, with an invariant that booked energy equals the meter's integral. Closes P11 for the replay tools only. Size M. Files: tests/harness.py, tests/replay.py, tools/replay/debug_replay.py. Before it: nothing. **Build it first**: it is the proof for entry-last-save and cycle-draw-coverage. Group: none. Harm: nightly figures move; re-record with the cause.

**cop-at-store** (2: D2-s2-74, D2-s2-75). Owner `thermal_model.py`. The coordinator asks the model for the COP at the store the heat goes into (`marginal_cop(outdoor, store, store_temp, humidity)`) and never calls `compute_cop(outdoor)` for a tank. A check refuses `compute_cop(` in the coordinator; its other calls (6552, 7909, 7954; also sensor.py:700, 1785) become named exceptions or are fixed. Size S-M. Before it: nothing. Group: none. Harm: the external-heat threshold falls by a third at a hot tank, so false wood detections may rise: measure on a real charge. The heat-loss learner's evidence shifts.

**freq-trip-restores** (2, one merged). Owner `number_restore.py`. The trip hands the register back through the same restore as Off and a stale plan, and the watchdog rests while a fault is held. Every stand-down then has one exit. Size S. Files: coordinator, number_restore. Before it: nothing. Group: R12-SEAM-actuation-feedback-P2 names the files; its listed text does not name this fault. Harm: a write to a register that is not listening; try once, latch the failure.

**plausible-windows** (2: D1-s3-75, D2-s2-78). Owner `inputs.py`. Forecast rows pass the same kind of ceiling as the live power slots got in #5072, and the supply's lower end is asked where the bias is learned. Size S. Files: inputs, pv_forecast (replay_doc imports no sibling, so the bound is applied by its caller), flow_lift. Harm: a supply under the floor is refused; that suits a heating curve.

**held-latch** (2: D1-s3-78, D1-s3-79). Owner `log_held`. Each arm of an outside feed latches its own outage, so one good arm hides no other; the MQTT subscription is tried again until it lands. Size S. Files: open_meteo, coordinator. Group: none. Harm: a house outside the satellite's area must not warn for ever.

**freeze-row** (2, both weakened: D7-s2-74, D7-s2-76). Owner `learning_freeze.py`. A row per learner names its sample kind and the inputs it keys on, and the caller passes only the row's name. Closes "the gate forgot a key". Size M. Harm: small gain today (1.5 % of leads; no error with a right forecast); do it only with another change there.

**bp-override-identity** (3, one merged). Owner `manual_plan.py`. `state_at` publishes `created_at`; the blueprint compares that, skips an unavailable or missing previous state, and names the pinned channels in local time. Size S. Files: manual_plan, payload, the blueprint, docs/automations.md. Harm: users must re-import the blueprint.

**bp-price-level** (2: D4-s2-04, D12-s2-77). The trigger reads the day's own price level. `CurrentPriceSensor` declares no such attribute, so a sensor gains one; the two fixed defaults and the cap go. Size S-M. Before it: the surface seam's word on the attribute.

**census-dotted-views** (3: D7-s1-01, D7-s1-73, D7-s4-71). Owner tests/structure.py and archscore/counters.py. One shared reader of "which private member does this name reach" accepts dotted paths and `_view`. Size M. **Before any coordinator refactoring**, or the score pays for spelling. Harm: budget rows rise (306 to 411 measured for one); needs the owner's word.

**cop-map-law** (2: D2-s2-71, D2-s2-72). `cop_law.py`: a finite floor, and a cap at Carnot after the scale, in `priced`. Size S.

## B. One finding, one change

| mech | owner and change | size | note |
|---|---|---|---|
| start-order | coordinator: collect the loads in `__init__`, start them after construction; the backfill asks for its refresh after the first one | M | closes "work started in a constructor"; the order of restores is load-bearing |
| store-field-table | `store.py`: a store's document is a list of (field, dump, restore); a field nobody restores cannot be saved | M | closes N-restore-race for the ledger and accuracy stores; R12-CLASS-CLOSE-PRODUCT |
| store-reads-counted | `store.py`: wait until no read of the key is in flight | S | with the above; weakened |
| slab-one-verdict | `slab_seed.py`: read the pump's signals first, decide once, use that answer for seed and learner | S-M | moves the signals above the slab read; check what `supply_hold.cycle_pass` needs first |
| held-reading-expiry | coordinator: an unreadable valve target returns the configured one | S | or a stated bound |
| heat-run-gate | `flow_meter.py`: ask the run before any meter branch | S | medium |
| setpoint-write-delivers | `inputs.write_setpoint` asks `delivers_to` itself and every caller reads the answer | S | closes N-record-before-send for set-points; `_valve_write_problem` and `heat_curve._send` need handling for it |
| zone-measured-temp | `rooms.py`: a group's shortfall is taken against its rooms' readings | S | medium; R13-NZONE-FULL-MODEL if that lands first |
| space-pump-curve | `pump_schedule.py`: curve driven only where `heat_curve.commanded` and the step heats rooms | S | ask the actuation seam; the rails stay |
| cycle-draw-coverage | `cycle_draw.py`: keep the mean when enough of the cycle was metered | S | needs the replay fix as proof |
| running-level | `quiet_windows.py`: the frequency branch asks the same running level | S | |
| room-slot-table | `room_source.py`: one reader taking the slot's three keys | S | R12-LEDGERED-SURVIVORS has the file |
| room-rated-peak | `room_source.py`: min for a stored source, or correct the text | S | a test asserts the max: rule first |
| room-history-snapshot | `room_record.py`: hand over a copy; keep the answer only if the key still stands | S | |
| debug-cycle-id | `debugger.py`: a row carries its solve's stamp; count stamps | S | keep the rows |
| debug-selftest-resume | `debugger.py`: a final collection without tests runs them at setup | S | |
| debug-one-parser | `debugger.py`: `_read_stores` uses `_parsed` | S | |
| whatif-answer-key | `whatif.py`: the kept answer names what was asked; another ask gets "busy" | S | the card must show it |
| worker-reap | `worker_pipe.reap_killed` at both places | S | R12-SIMPLIFY-P05 has the file |
| entry-left-prune | `entry_tasks.py`: a done callback | S | |
| irradiance-bisect | `open_meteo.py`: bisect the sorted times | S | the result must match bit for bit |
| ctx-publish-fresh | refactoring 1 below | M | |
| price-unit-vocab, diagnose-guard, bp-own-load, bp-receipt-hold, bp-entity-id-note, product-reads-list-slot, layer-declared, ha-floor-shims | as the finding says | S each | one pull request per surface |
| dependency-exception | say it in quality_scale.yaml | S | R13-HA-DEPS |
| assistant-removed | deleted with the assistant | 0 | R13-ASSISTANT-REMOVAL; if it slips, one line |

## C. The one list of limits: `_solve_record` against `simulate_plan`

The list is `SolveLimits` (optimizer.py:3057), with the heat rows of `ForecastSeries`. It is filled twice: `_solve_record` (coordinator.py:4041) and `_whatif_solve` (8105), which serves `simulate_plan`, the fuse advisor and the price tiles. Side by side, the what-if leaves out the fuse guard's ceiling and the learned capacity ceiling (it starts from `power_cap_kw` or nothing), the manual pins, `away_floor_drop_c`, and the room sources' heat, the external-heat forecast and the wood price (`horizon.series` gets only the ask's wood). I found no stated reason in the code I read, while the answer is a cost difference against a plan that had them. Not measured, and no finding in this pack says it. A caller with `base` holds the finished record and its limits, and still rebuilds them.
Build both from one function in `solve_record.py`: readings taken once on the loop (`WhatIfSnapshot` grows to be that, for the live solve too), then `limits_for(readings, config, params, overrides)`. An ask tightens or moves a field; it never starts from empty. Size L. It changes prices on the card and the fuse advice. Null control: an empty ask must build the live plan's own inputs.

## D. Facts or rules with two owners

- Limits of a solve: coordinator.py:4041 and 8105 (section C).
- The mold floor's cap: `_mold_floor_series` (coordinator.py:6476) and `whatif.capped_floors`/`mold_cap_c`.
- 5.0 °C for a missing temperature: coordinator.py:636 and 4823; a third at sensor.py:1785.
- Irradiance: the forecast rows and `_solar_radiation_forecast`, a parallel list, both read in `_weather_series` (4832 on).
- The row covering now: `covering_forecast_row` (591), and `_current_humidity` (6934), which takes the nearest row with no end, so an ended forecast still gives a humidity.
- Outdoor temperature now: frost_hold.py:81 refuses a stale sensor, coordinator.py:4265 lets the forecast stand in. Perhaps intended; not stated together.
- Outage latch: Tibber (4504), weather (4625), Open-Meteo (`_failures`), and `log_held`.
- Last save at stop: room_record.py:67 and fault_log.py:324 each with a listener; the unload's order in `__init__.py:435-449`.
- The ledger's fields: written at 5766, restored at 5730 and, for the fuse advice, by `_stored_fuse_advisor` (2247).
- Waiting for a read: store.py:506 waits, yet the document is built before the call, so coordinator sites wait by hand first (5726, 5768, 5806, 5846).
- Reaping the worker: coordinator.py:1326 and worker_pipe.py:58.
- "Was it fabricated": `_forecast_meta` (4095) says so only for an empty list, and the fabricated trajectory is not empty.

## E. Three refactorings that help without a finding

1. **One writer for the context.** The `_hub` setters, `publish`, `publish_config` and `_publish_params` become one module function that reads the live context at the write. Deleted: two methods, the setter half of `_hub`, the second home of the parameters (`_thermal_model.params` reads the context), and the `getattr(self, "_ctx", self)` idiom. Written from one place afterwards: `_ctx` (now 1817, 1825, 2018, 2758, 4202), and with it `_thermal_params`, `_opt_config`, `_current_state`. Needs test doubles with a real `_ctx`. Size L.
2. **The feeds leave the class.** weather-feed, then prices the same way. Deleted: `_fetch_weather_forecast`, `_weather_fetch_failed` and `_recovered`, `_fabricated_forecast`, the three Tibber outage methods. No longer written from several places: `_weather_forecast`, `_weather_stale_since`, `_weather_outage_cycles`, `_tibber_outage_cycles`, `_tibber_reauth_started` (3 or 4 write lines each); `_solar_radiation_forecast` goes. Size L.
3. **A store saves by asking for its document.** `async_save(build)` waits for the read, then builds; fields come from store-field-table. Deleted: the hand-written waits before a save, the load and save pairs for price model, ledger, accuracy, energy and snapshots, `_stored_fuse_advisor`, `_snapshots_loaded`. Installed from one place afterwards: `_comfort_learner` and `_defrost` (load and rollback share the restore), and the restore writes of `_score_day`, `_operation_score`, `_mode`. Waits before a *setter* (3330, 4171, 7857) stay. Size L.

## F. Not read

No test, solver or harness was run; sizes and harms are judgements. Read in part only: optimizer.py, thermal_model.py, pump_arbiter.py, off_restore.py, boost.py, scenario_offer.py, and the coordinator outside the functions named here (peak guard, published views, scores). The register's nine public D15 findings read here carry no mechanism; theirs is from the code. Not read: docs/automations.md, config_flow.py, the finders' harnesses, Home Assistant's source (that history rows lack the last report rests on the finding; that a select's options are not recorded rests on the docstring in setup_history.py). The tools behind D7-s1-01 and D12-s3-76 were read at the named functions only. Group coverage is from the one-line text in groups.txt.
