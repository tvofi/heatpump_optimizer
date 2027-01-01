# D1-s3, round 13: exception handlers (M5) and external-input parsers (M6)

Baseline `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`. Findings: 3. Non-findings: 13.

## Method

Every handler the census prints was entered with a raised exception, by a repository test script run under a line tracer or by a driver of this seat; `handler_reach.tsv` holds the driver per handler. Persisting faults were held over six real update cycles and the WARNING records counted per call site. Every parser was fed malformed, non-finite, oversized and hostile input; the outside replies went through the real update cycle for three cycles each.

## Findings

### D1-s3-01 (high): A weather reply without temperatures replaces the held forecast as fresh and plans on 5 °C

A get_forecasts reply whose rows carry no usable temperature is accepted as a successful fetch: it replaces the good held forecast, is published as fresh with no warning, and moves the outdoor input by up to 17.01 K.

coordinator.forecast_reply_problem asks only that a row covers now. The row reader (coordinator.py:4822) then reads finite_float(entry.get("temperature"), 5.0), so each missing, text or non-finite temperature becomes 5.0 °C. _plausible_forecast_rows itself turns implausible temperatures into None, which reach the same default. From a -10 °C start the second cycle's real solve predicts 8.46 SEK where the held forecast gives 26.30 SEK.

- Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D1/s3/weather_unusable.py`
- Value: 17.01 K (worst outdoor step error against the held forecast)
- Symbol: `custom_components/heatpump_optimizer/coordinator.py:forecast_reply_problem`
- Perturbation: forecast_reply_problem also refuses a reply in which fewer than half the rows carry a finite temperature (in memory, the harness's fix=1 arm); observed 0.0
- Null control: plan[healthy] 26.30 SEK, stale None; plan[temp none] fix=1 26.30 SEK, stale 0.0 (a healthy second reply, and the perturbed arm, both keep the plan; an empty reply is marked stale and warned)
- Property: An external reply that lacks the quantity the plan needs is never counted as a successful fetch, and no constant stands in for it without the stale mark.
- Seams: `grep -nE 'finite_float\([a-z_]+\.get\("[a-z_]+"\), *[0-9.]+\)' custom_components/heatpump_optimizer/coordinator.py`
- Fix scope: Judge the reply on usable temperatures in the horizon beside the covering row; route a reply that fails through _weather_fetch_failed so the held forecast stays and is marked stale; decide per missing row between interpolation and refusal instead of the 5.0 default.

### D1-s3-02 (low): Two cycle-path conditions still log at WARNING on every cycle instead of once

While a circulation pump's switch call keeps failing, circulation.command logs one WARNING per pump per cycle (12 in 6 cycles for two pumps), and unparsable stored grid-fee rules log 7 in the same 6 cycles.

circulation.command (circulation.py:121) and GridFeeSchedule.from_config (grid_fee.py:332, called uncached from _update_current_state at coordinator.py:4396) call _LOGGER.warning directly where every sibling actuator write goes through log_latch.log_held. The failed pump command is rightly retried each cycle; only its log is not latched. ThermalParameters.from_config and parse_day_overrides latch in the main process by running once, but the solve worker re-parses the same config and prints the line to stderr once per cycle (6 in 6).

- Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D1/s3/cycle_faults.py --cycles 6 --extra '{"vvc_pump_entity":"switch.dhw_pump","space_circulation_pump_entity":"switch.space_pump","grid_fee_mode":"rules","grid_fee_rules":"garbage"}'`
- Value: 12 WARNING records from circulation.command over 6 cycles
- Symbol: `custom_components/heatpump_optimizer/circulation.py:command`
- Perturbation: --latch: route the two warnings through log_latch.log_held in memory; observed 2 from circulation (one per pump), 1 from grid_fee
- Null control: 0 (the same pumps with a service that answers)
- Property: A condition that persists across update cycles is logged at WARNING when it starts, not on every cycle, in the main process and in the solve worker.
- Seams: `grep -nE '_LOGGER\.(warning|error)\(' custom_components/heatpump_optimizer/circulation.py custom_components/heatpump_optimizer/grid_fee.py custom_components/heatpump_optimizer/dhw_schedule.py custom_components/heatpump_optimizer/thermal_model.py`
- Fix scope: log_held per pump entity in circulation.command, cleared on the next landed command; cache or latch the grid-fee schedule by config identity as _grid_fee_schedule does.

### D1-s3-03 (low): The set-point Fix button clears its notice when the entity could not take the write

DhwSetpointRepairFlow.async_step_confirm clears the notice and reports the repair done for an unavailable or missing set-point entity, to which Home Assistant delivers no call: 2 of 2 undelivered writes were cleared.

write_setpoint sends without asking inputs.delivers_to, and the flow ignores its result; the call to an unavailable entity returns normally, so clear_issue runs. off_restore._land and circulation.command ask delivers_to before the same kind of write. A write that raises is handled: the notice stays. Whether a later set-point check raises the notice again was not measured.

- Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D1/s3/repair_write.py`
- Value: 2 notices cleared with no write delivered, of 2 undeliverable states
- Symbol: `custom_components/heatpump_optimizer/repairs.py:DhwSetpointRepairFlow.async_step_confirm`
- Perturbation: --guard: write_setpoint refuses an entity delivers_to says cannot hear; observed 0
- Null control: healthy: delivered 1, cleared 1; write_raises: cleared 0 (the deliverable and the raising arm behave)
- Property: A user-started write is reported done, and its notice cleared, only when the entity could receive it.
- Seams: `grep -rnE 'await write_setpoint(_c)?\(' custom_components/heatpump_optimizer --include='[a-z]*.py'`
- Fix scope: Ask delivers_to (and read write_setpoint's result) in the flow; answer with a form error or abort, keeping the notice.

## Non-findings

- Each of the 288 handlers was entered with a raised exception by a test script or a harness of this seat. `read dev/audit/rounds/round13/D1/s3/handler_reach.tsv (HANDLER_TRACE runs through trace/sitecustomize.py)`: 288 of 288
- 61 direct injections stay inside the guarded function or raise its declared error; the one escape needs two faults at once (an unreadable manual-plan record and a store refusing the reset save) and ends only that tracked load task. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D1/s3/handlers_direct.py`: sites_faulted=61 escaped=1
- Frequency, disinfection and heat-curve writes that keep failing log one record for three failures. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D1/s3/handlers_direct.py`: warns=1 each
- A silent, live solve worker is timed out and the stop returns; a worker that answers is not cut. `PYTHONPATH=custom_components:tests/hastub:tests python3 dev/audit/harnesses/silent_peer_waits.py --drive --reply-timeout 3 --silent 20 --cap 15 (null: --answer)`: reply_elapsed_s=3.01, stop_elapsed_s=0.00, reply_released_after_stop=1; null 0.11 s
- Stored-record loaders and text parsers raise nothing outside their contract for values the JSON loader can hand them. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D1/s3/loader_fuzz.py`: calls=13204 escapes=0; perturbed --narrow 100
- Disproved lead: DrawStats.from_dict, priced_pair and _stored_number raise OverflowError on an integer beyond a double; orjson refuses such a file, so no store load can deliver one. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D1/s3/loader_fuzz.py`: escapes_only_on_an_int_beyond_float=4
- Tibber replies: no escape other than UpdateFailed, one bad row costs that row alone (47 of 48 kept), nothing non-finite published. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D1/s3/external_payloads.py --source tibber`: esc=0 nf=0 over 83 payloads
- Price-entity attributes: as Tibber. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D1/s3/external_payloads.py --source entity`: esc=0 rep=0 nf=0 over 54 payloads
- Weather replies: no escape and no repeated warning; a NaN humidity in the solve inputs is the absent-humidity mark and a real solve completes on it. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D1/s3/external_payloads.py --source weather`: esc=0 rep=0 over 121 payloads
- PV forecast attributes, Open-Meteo replies and pump-signal states: cycle completes, nothing non-finite published. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D1/s3/external_payloads.py --source {pv,openmeteo,states}`: esc=0 rep=0 nf=0 over 54, 32 and 15 payloads
- ECL110 MQTT payloads, NaN and Infinity included, never leave the handler. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D1/s3/external_payloads.py --source ecl110`: esc=0 rep=0 nf=0 over 19 payloads
- Assistant answers, token check, debug-bundle store files, snapshots and manual-plan channels: no escape, no non-finite suggestion accepted. The token check answers ok for a 200 reply of [] or {}, which Tibber does not send. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D1/s3/parsers_rest.py`: calls=299 escapes=0 nonfinite_accepted=0
- A before-stop hook raising its own TimeoutError would skip the hooks after it; only one hook is registered at the baseline, so nothing is skipped today. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D1/s3/handlers_direct.py`: registered hooks=1

## Coverage

- D1.M5: 288 of 288 (`python3 tools/audit/enumerate.py d1-excepts --repo <clean checkout of the baseline>`). handler_reach.tsv names the driver and exception per handler. C1-C20, C22-C27, C30: driven (handlers_direct.py, cycle_faults.py, loader_fuzz.py, or a repository test under the tracer). C21, C28, C29: the enumerator prints no handler there any more; the functions were driven by repair_write.py (C21 gave D1-s3-03; wood_fuel_ready and _wood_override_fuel raise only on a list or mapping as a wood type). C31, C32: the whole universe was run. Reach is not a proof per handler of every exception type. The five modules named under exposure were run as the export carries them. D1-s1-02 was not met.
- D1.M6: 42 of 42 (`python3 tools/audit/enumerate.py d1-parsers --repo <clean checkout of the baseline>`). external_payloads.py (378 payloads, three cycles each; one real solve per process, later solves reuse its result after their inputs were checked for NaN), loader_fuzz.py, parsers_rest.py, handlers_direct.py. services.py:425 reads the integration's own strings file, not outside input.

## Exposure

The export differs from the baseline commit. enumerate.py and several test scripts stop on five macOS metadata files (custom_components/heatpump_optimizer/._*.py) that the commit does not hold, so the enumerators ran with --repo on a git archive of the baseline. Comparing the two trees to explain that crash also showed one-line content differences in comfort_band.py, defrost.py, dhw_draws.py, silent_mode.py and tank_memory.py; no object in the repository holds those versions. This seat saw the differences through that diff, not by its method, so it reports none of them as a finding, and its view of those five files is not independent. No earlier round's report was read.

## Harnesses

- `dev/audit/rounds/round13/D1/s3/cycle_faults.py`
- `dev/audit/rounds/round13/D1/s3/external_payloads.py`
- `dev/audit/rounds/round13/D1/s3/weather_unusable.py`
- `dev/audit/rounds/round13/D1/s3/loader_fuzz.py`
- `dev/audit/rounds/round13/D1/s3/handlers_direct.py`
- `dev/audit/rounds/round13/D1/s3/parsers_rest.py`
- `dev/audit/rounds/round13/D1/s3/repair_write.py`
- `dev/audit/rounds/round13/D1/s3/trace/sitecustomize.py`

## Unfinished

None.
