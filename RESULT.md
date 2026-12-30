# RESULT: ciproxy-brc-f24cf262-open

head=f24cf262ab6f829b5e3bc269699020f3df1e315d
target=f24cf262ab6f829b5e3bc269699020f3df1e315d
main=5f85c2f1743fcf3e5db7ce83e10010721040c5d1
tree=6b593a66ddcf76282674b7194561f1929688190c

GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/features_surface.py rc=1 (9 s, logs/000.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/features_model.py: NOT RUN to its end yet: running for 3 min, last line: ok   a solve whose descents raise says failed, and never ships the all-off plan as optimal; with the first alone sound, and with none raising (the null control)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/features_dhw.py: NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/config_flow_steps.py: NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/guard_pins.py: NOT RUN

    the last lines:
    | heatpump_optimizer_test_entry_pump_duty: stored instant 2026-01-11T04:45:00+00:00 is ahead of the clock; bounded to 2026-01-10T06:00:00+00:00
    | heatpump_optimizer_test_entry_pump_duty: stored instant 2026-01-11T05:00:00+00:00 is ahead of the clock; bounded to 2026-01-10T06:00:00+00:00
    | heatpump_optimizer_test_entry_pump_duty: stored instant 2026-01-11T05:15:00+00:00 is ahead of the clock; bounded to 2026-01-10T06:00:00+00:00
    | heatpump_optimizer_test_entry_pump_duty: stored instant 2026-01-11T05:30:00+00:00 is ahead of the clock; bounded to 2026-01-10T06:00:00+00:00
    |   ok   frost hold replay: over 24 h no turn_off lands while the latch is set, where main writes some; the latch was set for the cold and the stale stretches and not at a warm 00:00; null control: opted out, the switch calls are main's
    |   figure: frost hold replay: turn_off while latched 0 (main 34), latched minutes 1020 of 1440, turn_off in all 14 (main 48); opted out == main: True
    | Traceback (most recent call last):
    |   File "./tests/features_surface.py", line 3692, in <module>
    |     _fh_tuya = _fh_pass()
    |   File "./tests/features_surface.py", line 3687, in _fh_pass
    |     _pa_run(coord, 0)
    |     ~~~~~~~^^^^^^^^^^
    |   File "./tests/plants.py", line 310, in _pa_run
    |     _pa_aio.run(_pa.apply(coord, _PA_T0 + timedelta(minutes=minutes)))
    |     ~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    |   File "/opt/hpo/python/cpython-3.14.7-linux-x86_64-gnu/lib/python3.14/asyncio/runners.py", line 205, in run
    |     return runner.run(main)
    |            ~~~~~~~~~~^^^^^^
    |   File "/opt/hpo/python/cpython-3.14.7-linux-x86_64-gnu/lib/python3.14/asyncio/runners.py", line 128, in run
    |     return self._loop.run_until_complete(task)
    |            ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~^^^^^^
    |   File "/opt/hpo/python/cpython-3.14.7-linux-x86_64-gnu/lib/python3.14/asyncio/base_events.py", line 720, in run_until_complete
    |     return future.result()
    |            ~~~~~~~~~~~~~^^
    |   File "./custom_components/heatpump_optimizer/pump_arbiter.py", line 1728, in apply
    |     await _arbitrate(coord, held, inp, mode, now, faulted)
    |   File "./custom_components/heatpump_optimizer/pump_arbiter.py", line 1763, in _arbitrate
    |     _note_pass(held, inp, served, boosted, now, rec)
    |     ~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    |   File "./custom_components/heatpump_optimizer/pump_arbiter.py", line 1248, in _note_pass
    |     held.last_pass = _pass_record(held, inp, "idle" if held.frost_holding else duty, boosted, now, rec)
    |                      ~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    |   File "./custom_components/heatpump_optimizer/pump_arbiter.py", line 1259, in _pass_record
    |     m = _map_inputs(inp, now, boosted, held.sweep_floor_c, _settle(held, inp), rec)
    |   File "./custom_components/heatpump_optimizer/pump_arbiter.py", line 840, in _map_inputs
    |     stop_c = _combi_heat_stop_c(inp)
    |   File "./custom_components/heatpump_optimizer/pump_arbiter.py", line 813, in _combi_heat_stop_c
    |     return None if inp.params is None or (stop := inp.params.combi_heat_stop_c) is None else _as_target(inp.config, stop)
    |                                                   ^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    | AttributeError: 'types.SimpleNamespace' object has no attribute 'combi_heat_stop_c'
NOTE the plan names no closures, no coverage, no stress, no mutation: ask another record or GitHub for these
REASON: GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/features_surface.py rc=1: AttributeError: 'types.SimpleNamespace' object has no attribute 'combi_heat_stop_c'
VERDICT: INCOMPLETE
