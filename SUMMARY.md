STATUS: FINAL

# R12 pre-intake finder: D1 slice 3 of 3

Seat `s3` of `dev/audit/config/scopes.json` D1 (0-based index 2), steps M5 (guards, waits) and M6 (external-input parsers), files `**`.
Baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674, detached worktree. Production and tests untouched (`git status --porcelain` at the end: only `?? dev/audit/rounds/round12pre/`).

## Coverage

| step | enumerator (from the baseline root) | universe | examined | not_reached |
|---|---|---|---|---|
| M5 handlers | `python3 tools/audit/enumerate.py d1-excepts` | 269 | 269 | 0 |
| M5 peer waits | `PYTHONPATH=tests/hastub:custom_components python3 dev/audit/harnesses/silent_peer_waits.py --scan custom_components/heatpump_optimizer` | 8 | 8 | 0 |
| M6 parsers | `python3 tools/audit/enumerate.py d1-parsers` | 39 | 39 | 0 |

The 308 enumerated items were split contiguously (sorted) across seven sub-seats, ex0-ex4 for handlers and pa0-pa1 for parsers and peer waits. Each item has a verdict row in `subseats/<sub>.nonfindings.tsv`, or is cited in the evidence of a finding in `subseats/<sub>.findings.jsonl`. The ten items whose evidence gives the line in another form (manual_plan.py:288, price_model.py:841, room_record.py:65, services.py:1414, slab_seed.py:137, wood_fuel.py:352/379/411/437) were mapped to their findings by hand.

## Findings: 13 (high 1, medium 2, low 10)

The 22 sub-seat findings are merged by mechanism into 13. Each one's `merged_from` lists the sub-seat ids it came from. Every harness was run at baseline and under its perturbation, and the number moved. Each also has a null control. This seat re-ran D1-k3-1 (two of its seams), D1-k3-2 (the ex1 seams) and D1-k3-3 in both arms, and all reproduced.

- **D1-k3-1** [high] `legionella.LegionellaGuard.async_load (store load boundary) ; custom_components/heatpump_optimizer/store.py:QuarantiningStore.async_load (an`: Property: a store loader that hits a read failure (Home Assistant re-raises an unreadable file as HomeAssistantError; only corrupt JSON is moved aside) must not let the next save overwrite the intact document on disk. At the baseline, several loaders catch any exception, log at DEBUG, adopt defaults, mark themselves loaded, and the next ordinary save replaces the learned/persisted document. QuarantiningStore.async_sa
- **D1-k3-2** [medium] `drift.stored_instant (stored-instant rule) / away.parse_return_time ; store.py stored-instant boundary (_bound_instants / drift.stored_insta`: Property: every parse of an instant or number from outside the process must reject a value that parses but cannot be represented downstream; handlers catching only (ValueError, TypeError) or a module error let OverflowError through. Trigger: an ISO instant whose UTC conversion leaves years 1-9999 (e.g. 0001-01-01T00:00:00+05:00, 9999-12-31T23:00:00-05:00) or int(round(float('inf'))). Seams demonstrated: set_away serv
- **D1-k3-3** [medium] `coordinator._fetch_tibber_prices (price ingress acceptance)`: Property: a price fetch that parses but covers no plan step must not replace a published series that still covers now (a failed fetch bridges on the last prices; #2233 already refuses an empty 200). coordinator._fetch_tibber_prices installs any 'ok' payload: a Tibber HTTP 200 whose rows are all yesterday's, or a price entity whose raw_today is still yesterday's with raw_tomorrow empty, replaces a series covering all 
- **D1-k3-4** [low] `assistant.parse_tuning_answer (_parse_json_envelope, _validate_number) ; heatpump_optimizer.assistant:_parse_json_envelope / answer_from_str`: Property: JSON parsers of text the integration did not produce must refuse, not raise, on hostile shape. assistant._parse_json_envelope (json.loads guarded by ValueError/TypeError only) lets RecursionError escape on deep nesting; assistant._validate_number lets OverflowError escape on a 400-digit integer; answer_from_structured's json.dumps is unguarded (TypeError for non-serialisable AI Task data); debugger._parsed 
- **D1-k3-5** [low] `actuator write seams: heat_curve.publish_ecl110_topics, pump_mode.write_mode, pump_arbiter.switch_supply, pump_arbiter._write ; custom_compo`: Property: a repeatedly failing actuator write must log once per episode (the package's log_latch.log_held), not at WARNING/ERROR on every attempt. Seams: disinfection.DisinfectionSwitch._write (96 WARNINGs per day when the OFF never lands, retried every idle cycle by LegionellaGuard._drive_switch), heat_curve.publish_ecl110_topics (:267, :285), pump_mode.write_mode (:380), pump_arbiter.switch_supply (:2018), pump_arb
- **D1-k3-6** [low] `heatpump_optimizer.config_flow:validate_tibber_token`: config_flow.validate_tibber_token's broad except returns 'cannot_connect' for every exception and emits no log record at any level: a network failure, a 200 with a non-JSON body (ContentTypeError), a 200 whose JSON is null (TypeError at the 'errors' test) and a programming error inside the call are all indistinguishable and leave nothing in the log to diagnose them. Property: a broad except on an external call logs t
- **D1-k3-7** [low] `heatpump_optimizer.coordinator:_replay_interval / _hybrid_replayed`: The fabric-learning replays (_replay_interval, used by the house-scale, lower-floor, slab and lower-zone-carry learners, and _hybrid_replayed, used by the hybrid source's freeze rows) wrap the model step in a broad except that logs only at DEBUG and returns None. Worker faults are already translated upstream (_await_off_loop: Unavailable -> executor fallback, Timeout -> held warning), so what this arm catches is the 
- **D1-k3-8** [low] `coordinator.py:_forecast_in_model_units / _fetch_weather_forecast`: The weather-forecast row guard (_plausible_forecast_rows: a non-dict row is dropped whole, D1-s2-02) runs AFTER _forecast_in_model_units, whose conversion loop calls dict(entry)/entry.get on every row. On any entity whose units need converting (degF, mph, inches, or degC with km/h wind -- the common metric default), one non-dict row raises inside _fetch_weather_forecast's broad handler, so the whole reply is refused:
- **D1-k3-9** [low] `heat_curve.publish (ECL110 MQTT actuator arm)`: heat_curve.publish discards publish_ecl110_topics' verdict and returns True whenever the fault hold is not holding, so a displace whose every MQTT publish raised is recorded by the coordinator as the payload in force (_ecl110_last_payload). The step-boundary call then skips the same displace as 'already sent' (heat_curve.already_sent), so a refused command is not retried at the step ticks, only at the next full cycle
- **D1-k3-10** [low] `inputs._value_in_model_units / InputReader.read`: InputReader.read's non-finite guard (_value_in_model_units) checks the raw state before the unit conversion, so a finite state that the conversion overflows (an energy entity reporting 1e306 in MWh, x1000 -> inf) is delivered as inf and published as measured_energy.
- **D1-k3-11** [low] `price_model.apply_price_adjustments / prices_from_entity_attributes / prices_from_tibber_payload (price ingress)`: The external price parsers bound a row only by finiteness: a finite but absurd value (1e300 for one hour in a price entity's raw_today) is planned as that hour's price and published, e.g. baseline_cost 5.2e300, while the cycle reports 'optimal'. No magnitude plausibility exists on the price ingress (the grid-fee config path has IMPLAUSIBLE_FEE_SEK_PER_KWH; the price rows have none).
- **D1-k3-12** [low] `wood_fuel.simulate_wood_slots (_wood_slots_error, _wood_override_fuel) and SERVICE_SCHEMA_SIMULATE_PLAN`: Property: the what-if's wood override parsers do not reject non-finite numbers. simulate_plan's schema admits wood_price_sek_m3 through vol.Coerce(float), so 'nan' and 'inf' pass, and wood_slots items are unvalidated dicts. _wood_slots_error checks `liters <= 0.0` and _wood_override_fuel checks `price <= 0.0`, and both comparisons are False for NaN. (a) price nan or inf: async_simulate returns simulated_cost, cost_de
- **D1-k3-13** [low] `assistant._sanitize_reason`: assistant._sanitize_reason runs its markdown regexes (_RE_MD_IMAGE / _RE_MD_LINK, each a `[^\]]*` scan from every '[' start) over the whole model-supplied reason before applying the 200-character cap, so CPU grows quadratically with the reason length; parse_tuning_answer runs on the event loop (suggest_settings service handler and the options/config-flow assistant steps call it from async code), so one accepted item 

## Non-findings: 275 examined that held

Each one has its verdict and how it was checked in `subseats/*.nonfindings.tsv`. Highlights:
- The process-worker reply wait at coordinator.py:2090 is bounded. `silent_peer_waits.py --drive --reply-timeout 2` returns in 2.00 s, and the `--answer` null control returns in 0.10 s. stop_elapsed_s is 0.00 in every arm.
- process_worker.py:73 is the worker's own idle wait.
- The `_JOB_LOCK` and `_PROCESS_LOCK` sections are short or bounded.
- dhw_schedule, grid_fee, quiet_windows `_parse_spec_pair` and cop_law were fuzzed (90k to 200k calls). They raise only their own refusal errors.
- The ECL110 parser takes 18 hostile payloads with 0 escapes. Its finiteness check is pinned: the perturbation gives 3 escapes.

## Leads (outside the cells measured, no harness)
- Every normal cycle publishes `peak_threshold_kw = inf` in the coordinator data dict (owner: coordinator published data).
- An ECL110 MQTT state subscription that fails once is not retried until reload (coordinator `_async_setup_ecl110_state_subscription`).
- Hygiene noted, not filed:
  - `setpoint_check.evaluate` logs at DEBUG every cycle, and one failing check skips the checks after it.
  - `bool("false")` on a hand-edited store, in snapshots and wear.

## Caveats
- D1-k3-1 assumes Home Assistant's Store re-raises an OSError as HomeAssistantError and moves aside only undecodable JSON. That matches upstream `helpers/storage` as I know it. The stub cannot show it, so the harness injects the error.
- D1-k3-12's window fuzz script is committed as `dev/audit/rounds/round12pre/D1/k3/ex4/fz_windows.py`, and its paths may need adjusting before a re-run.

## Coverage gaps
None: 316 of 316 items were examined.
- No REPORT.md or schema-validated JSON report was produced in the round directory. FIND.md names `findings.jsonl` and `SUMMARY.md` as the outputs.

Security/privacy (DX0) items: 0.

Harness paths are relative to a baseline worktree root. Copy this ref's `dev/audit/rounds/round12pre/D1/k3/` into one and run with `PYTHONPATH=tests/hastub:custom_components`.
