"""D6-s9 harness: stated facts of da.json, docs/heat-curve.md, docs/automations.md and docs/index.html, driven against production.
Metric (one line): probes whose production result contradicts the sentence, per file (one probe = one fact, run on a state the sentence covers).
Command (from the export root): PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s9/probes.py [--perturb]
--perturb gives each probe, in memory, the production behaviour (or the caption) its sentence states: every count must fall to 0.
Expected at baseline: da=29 curve=3 automations=8 index=6 (exact); with --perturb all 0.
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; machine: box B12 (linux container).
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import asyncio, contextlib, dataclasses, json, re, resource, sys, time, traceback
from datetime import datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace as NS
from unittest import mock
sys.path.insert(0, os.getcwd())
import numpy as np
from custom_components.heatpump_optimizer import (boost, const, coordinator, curve_learning, debugger, disinfection, duty_legs, emitters,
    entry_config, hybrid_source, inputs, config_flow, notifier, price_model, price_tiles, pump_arbiter, running_cycle, setup_check,
    slab_seed, tank_memory, tariff, thermal_model, valve_store)
P = "--perturb" in sys.argv
NOW = datetime(2026, 7, 15, 12, tzinfo=timezone.utc)
C = coordinator.HeatPumpOptimizerCoordinator
DA = json.loads(Path("custom_components/heatpump_optimizer/translations/da.json").read_text())
PROBES = []
def probe(group, symbol, *units):
    return lambda fn: PROBES.append((group, symbol, units, fn)) or fn
def sub(obj, name, new):
    """The perturbation: ``name`` replaced for this probe under --perturb only."""
    return mock.patch.object(obj, name, new) if P else contextlib.nullcontext()
def at(path):
    o = DA
    for k in path.split("."): o = o[k]
    return o

@probe("da", "tank_memory:tank_levels", "K0293", "K0903")
def combi_probe_credits_fire():
    orig = tank_memory.tank_levels
    with sub(tank_memory, "tank_levels", lambda *a, **k: (lambda r: r._replace(buffer=r.buffer or r.dhw))(orig(*a, **k))):
        r = tank_memory.tank_levels(True, inputs.InputReading("dhw", "sensor.t", 50.0), inputs.InputReading("buffer", None), None, NOW)
    return r.dhw == 50.0 and r.buffer is None
@probe("da", "thermal_model:ceiling_probe_install", "K0569", "K0573", "K0574")
def probe_needs_measured_flow():
    cfg = {"pump_duty_mode": "control", "space_setpoint_unit": "flow", const.CONF_POWER_ENTITY: "sensor.kw", const.CONF_SPACE_SETPOINT_ENTITY: "number.f"}
    orig = thermal_model.ceiling_probe_install
    with sub(thermal_model, "ceiling_probe_install", lambda c: orig(c) and bool(c.get(const.CONF_FLOW_METER_ENTITY))):
        return thermal_model.ceiling_probe_install(cfg)
@probe("da", "thermal_model:modulation_floor_flow_c", "K0690", "K0708")
def floor_is_inlet_plus_lift():
    orig = thermal_model.modulation_floor_flow_c
    with sub(thermal_model, "modulation_floor_flow_c", lambda i, g=None, l=5.0: orig(i, None, l)):
        return thermal_model.modulation_floor_flow_c(18.0, 25.0, 5.0) != 23.0
@probe("da", "coordinator:HeatPumpOptimizerCoordinator._confidence_margins", "K1022")
def margin_is_the_error():
    me = NS(_config=NS(confidence_margins_enabled=True), _opt_config=NS(time_step_minutes=60), _accuracy=NS(trust=lambda: 0.0 if P else 0.5, sigma=lambda h: 0.5))
    return abs(float(C._confidence_margins(me, 1)[0]) - 0.5) > 1e-9
@probe("da", "price_tiles:take", "K1026")
def one_tile_per_solve():
    turn, specs = price_tiles.Rotation(), [("target_minus_1", {"t": 1.0}), ("target_plus_1", {"t": 2.0}), ("power_cap_75", {"power_cap_kw": 3.0})]
    with sub(price_tiles, "STEADY_REFRESH_HOURS", 0.0):
        return sum(price_tiles.take(turn, specs, NOW + timedelta(minutes=30 * i)) is not None for i in range(6)) < 6
@probe("da", "emitters:emitter_circuits", "K1090")
def plan_counts_on_hot_radiators():
    p = thermal_model.ThermalParameters.from_config({"mixing_valve_mode": "none"})
    orig = emitters._raw_uas_and_bends
    with sub(emitters, "_raw_uas_and_bends", lambda *a: (lambda r: (r[0], [0.3] * len(r[1]), r[2]))(orig(*a))):
        return all(c.bend == 0.0 for c in emitters.emitter_circuits(p))
@probe("da", "thermal_model:InstallCapability.can_duty_cycle", "K1136")
def on_off_needs_setpoint():
    orig = thermal_model.InstallCapability.can_duty_cycle
    with sub(thermal_model.InstallCapability, "can_duty_cycle", lambda s: orig(s) or "setpoint" not in s.writes):
        return not thermal_model.probe_install({const.CONF_HEAT_PUMP_SWITCH_ENTITY: "switch.hp"}).can_duty_cycle()
@probe("da", "pump_arbiter:_experiment_duty", "K1239")
def sweep_pauses_hot_water():
    inp = NS(state=NS(dhw_temperature=30.0))
    with mock.patch.object(pump_arbiter, "_dhw_start_below_c", lambda i: 45.0), mock.patch.object(pump_arbiter, "_experiment_kind", lambda i: pump_arbiter.KIND_SWEEP), \
            sub(pump_arbiter, "_sweep_tank_cold", lambda i: False):
        return pump_arbiter._experiment_duty(inp, 2.0) == "dhw"
@probe("da", "debugger:trace_cell", "K1245")
def only_switch_text_kept():
    with sub(debugger, "_TRACE_WORDS", frozenset()):
        return debugger.trace_cell("sensor.outdoor", "unavailable") == "unavailable"
@probe("da", "valve_store:metered_step", "K1323")
def metered_house_heat_replaces_model():
    m = NS(params=NS(mixing_valve_mode="manual" if P else "none"), _step_emitter_kwh=0.0, _emitter_factor=1.0)
    def step():
        m._step_emitter_kwh = 2.0 * m._emitter_factor
        return m._step_emitter_kwh
    with mock.patch.object(valve_store, "zone_bypasses_valve", lambda p: False):
        return abs(valve_store.metered_step(m, 3.0, 1.0, step) - 3.0) > 0.1
@probe("da", "duty_legs:leg_rule", "K1361")
def both_step_is_hot_water_first():
    with sub(duty_legs, "leg_rule", lambda *a: duty_legs.DEFAULT_RULE):
        return duty_legs.leg_rule((0.5, 0.0), (120.0, 0.0)).first != "dhw"
@probe("da", "thermal_model:ThermalModel.curve_flow_temp", "K1414")
def bias_only_recorded():
    p = thermal_model.ThermalParameters.from_config({})
    def flow(b):
        return thermal_model.ThermalModel(dataclasses.replace(p, flow_curve_cop=False, flow_curve_bias=0.0 if P else b)).curve_flow_temp(0.0)
    return abs(flow(3.0) - flow(0.0)) > 1e-6
@probe("da", "config_flow:HeatPumpOptimizerConfigFlow.async_step_quick_setup", "K1619")
def wizard_unchanged_while_off():
    F, seen = config_flow.HeatPumpOptimizerConfigFlow, []
    async def prefill(): seen.append(1)
    me = NS(_quick_path=P, _data={"prefill_offer": False}, async_step_device_prefill=prefill)
    with contextlib.suppress(AttributeError): asyncio.run(F.async_step_quick_setup(me))
    return bool(seen)
def _switch(raises):
    state = {"switch.d": "off"}
    async def service(*a, **k):
        if raises: raise RuntimeError("refused")
    return disinfection.DisinfectionSwitch({"dhw_disinfection_switch_entity": "switch.d", "dhw_disinfection_mode": "control"}, service, state.get)
@probe("da", "disinfection:DisinfectionSwitch._write", "K2002")
def notice_means_ha_refused():
    sw = _switch(False); orig = disinfection.DisinfectionSwitch._write
    async def honest(self, e, s):
        r = await orig(self, e, s); self.failed = False; return r
    with sub(disinfection.DisinfectionSwitch, "_write", honest):
        asyncio.run(sw.turn_on(dhw_blocked=False))
    return sw.failed
@probe("da", "disinfection:DisinfectionSwitch.turn_on", "K2003")
def retried_every_update():
    sw = _switch(True)
    async def go():
        for _ in range(6): await sw.turn_on(dhw_blocked=False)
    with sub(disinfection, "ON_ATTEMPTS_PER_BOOST", 99): asyncio.run(go())
    return sw.on_attempts < 6
@probe("da", "running_cycle:judge", "K2017")
def every_short_try_waits():
    orig = running_cycle.judge
    with sub(running_cycle, "judge", lambda **k: orig(**k)._replace(stamp=True)):
        v = running_cycle.judge(peak=50.0, target=60.0, why="cut_off", cause=None, unhonoured=False, probe=True, pending=False, attempt_peak=None, margin_k=1.0)
    return not v.stamp
@probe("da", "dhw_charges:place_legionella_step", "K2018")
def no_cycle_without_a_long_stretch():
    from custom_components.heatpump_optimizer import dhw_charges
    off = np.array([True, False] * 24)  # no free stretch longer than one 15-minute step; a credited hold is 20 minutes
    orig = dhw_charges.place_legionella_step
    with sub(dhw_charges, "place_legionella_step", lambda pr, f, l, o: orig(pr, f, l, o) if np.any(~o[:-1] & ~o[1:]) else None):
        return dhw_charges.place_legionella_step(np.ones(48), 0, 48, off) is not None
@probe("da", "running_cycle:judge", "K2072")
def short_written_cycle_retried_next_day():
    cyc, orig = running_cycle.RunningCycle(NOW, NOW, shown=True), running_cycle.judge
    for m in range(0, 400, 5): cyc.note_peak(min(50.0 + m / 10.0, 55.0), NOW + timedelta(minutes=m))  # stands at the 55 the step allows
    end = NOW + timedelta(minutes=395)
    with sub(running_cycle, "judge", lambda **k: orig(**k)._replace(stalled=False)):
        v = running_cycle.judge(peak=cyc.peak, target=59.0, why=None, cause=cyc.cause(None, True, end), unhonoured=False, probe=True, pending=False, attempt_peak=None, margin_k=1.0)
    return v.stalled  # attempt_stalled: legionella._retry_hours waits the whole interval
@probe("da", "thermal_model:ThermalParameters.dhw_max_temp", "K2082")
def never_above_setpoint():
    T = thermal_model.ThermalParameters
    p = T.from_config({"dhw_enabled": True, "combi_store": "uniform", "dhw_combi_tank_enabled": True, "mixing_valve_mode": "manual", "buffer_tank_volume": 300.0, "dhw_setpoint": 50.0, "dhw_min_temperature": 42.0, "combi_dhw_effectiveness": 0.7})
    with sub(T, "dhw_tank_setpoint", property(lambda s: s.dhw_setpoint)):
        return p.dhw_max_temp > p.dhw_setpoint + 0.1
@probe("da", "boost:supply_link", "K2184", "K2188")
def cooling_switches_nothing():
    later = NOW + timedelta(hours=1)
    held = boost.BoostState(blocked={c: later for c in boost.CHANNELS})
    with sub(boost, "supply_link", lambda held, value, **k: value):
        return boost.supply_link(held, None, cooling=True, switch_on=True, now=NOW) is False
@probe("da", "hybrid_source:_freeze_reason", "K2513")
def frozen_while_available():
    orig = hybrid_source._freeze_reason
    with sub(hybrid_source, "_freeze_reason", lambda s, r, a, i: orig(s, None if a else r, a, i)):
        return hybrid_source._freeze_reason(True, "hybrid_combi", "manual", None) == "refused_unmodelled"
@probe("da", "solve_pipeline:SolvePipeline.run_solve", "K1942")
def lost_prices_raise_the_failure_notice():
    from unittest.mock import MagicMock
    from custom_components.heatpump_optimizer import solve_gate, solve_pipeline as sp
    cls = next(c for c in vars(sp).values() if isinstance(c, type) and "run_solve" in vars(c))
    failed, reads, effects = [], MagicMock(), MagicMock()
    reads.stopping.return_value = reads.released.return_value = False; reads.clock.return_value = NOW
    reads.horizon.return_value.has_min_prices.return_value = False; reads.horizon.return_value.prices = []; reads.horizon.return_value.price_known = []
    if P: reads.horizon.side_effect = RuntimeError("no prices")
    effects.failed = failed.append; effects.keep_pace = None
    with mock.patch.multiple(solve_gate, begin_solve=lambda *a: True, end_solve=lambda *a: None, take_rerun=lambda *a: False, solve_failed=lambda *a: None):
        asyncio.run(cls(reads=reads, effects=effects).run_solve())
    return not failed
@probe("da", "setup_check:outlet_limit", "K2312")
def every_run_ends_there():
    hw, tank, sup = [0.0], [40.0], [30.0]
    for k in range(8):
        top = 55.0 if P or k < 4 else 45.0
        hw += [1.0, 1.0, 0.0]; tank += [42.0, 48.0, 48.0]; sup += [top, top, 30.0]
    e = setup_check.Evidence(c={"hot_water": np.array(tank), "pump_supply": np.array(sup)}, entity={}, hot_water=np.array(hw), set_point=np.full(len(hw), 55.0), dhw=True)
    v = next(iter(setup_check.outlet_limit(e)))
    return v.state == setup_check.QUESTION and not all(t >= v.value - 1.0 for t in setup_check._stops(e, e.hot_water, e.set_point)[1])
@probe("da", "setup_check:loop_level", "K0283")
def ignored_reading_raises_notice():
    e = setup_check.Evidence(c={"loop_return": np.full(2000, 35.0), "indoor": np.full(2000, 21.0)}, entity={}, floor_loop=True, loop_tempered=P)
    ignored = slab_seed.above_room(35.0, 21.0)
    return ignored and next(iter(setup_check.loop_level(e))).state != setup_check.QUESTION
def caption(units, path, phrase, shown):
    @probe("da", "translations/da.json:" + shown, *units)
    def named(path=path, phrase=phrase, shown=shown):
        text = at(path).lower().replace(phrase, at(shown).lower()) if P else at(path).lower()
        return phrase in text and at(shown).split(" (")[0].lower() not in text
O = "options.step."
caption(("K0459", "K0460"), "options.error.silent_mode_under_floor", "effekten i stille tilstand", O + "grid_connection.data.silent_mode_power_fraction")
caption(("K1405",), O + "entities_pump.data_description.heat_pump_dhw_booster_entity", "indstillingen for tilbagemelding fra elpatronen", O + "learning_features.sections.plant.data.immersion_feedback_enabled")
caption(("K1492",), O + "grid_connection.data_description.main_fuse_amperes", "frihøjde-sensoren", "entity.sensor.cost_power_headroom.name")
caption(("K1654",), "options.error.freq_control_needs_modulating", "husets og varmesystemets indstillinger", O + "thermal_model.data.compressor_modulation")
caption(("K1843",), "selector.setup_check_reason.options.duty_not_known", "sensoren for den igangværende opgave", O + "entities_pump.data.heat_pump_duty_entity")

@probe("curve", "curve_learning:CurveLearner.record_day", "9f5571637e")
def bias_well_inside_range():
    lr = curve_learning.CurveLearner()
    with sub(curve_learning, "BIAS_MIN", -0.5):
        for d in range(400): lr.record_day(NOW + timedelta(days=d), 2.0)
    return lr.bias < -1.0  # the options page accepts a largest downward offset of -1
@probe("curve", "coordinator:HeatPumpOptimizerCoordinator.async_publish_current_action", "708dc4d1db")
def guard_overrides_off():
    sent = []
    async def publish(**k): sent.append(k)
    me = NS(_current_action={"displace_value": 0.0}, _mode="comfort" if P else const.MODE_OFF, _peak_guard=NS(suppressing=True), async_publish_ecl110_command=publish, _cycle_on=lambda: True)
    with mock.patch.object(coordinator, "_space_let_go", lambda s: False): asyncio.run(C.async_publish_current_action(me))
    return not sent
@probe("curve", "__init__:async_unload_entry", "85c4fbf4e3")
def removal_writes_nothing():
    import custom_components.heatpump_optimizer as pkg
    from unittest.mock import AsyncMock, MagicMock
    calls, real = [], pkg.async_remove_entry
    mod = MagicMock(async_expire=AsyncMock(side_effect=lambda *a: calls.append("expire")), async_let_go=AsyncMock(side_effect=lambda *a: calls.append("let_go")), async_forget=AsyncMock(), forget=MagicMock())
    with mock.patch.object(pkg, "_async_lazy", AsyncMock(return_value=mod)), mock.patch.object(pkg, "_plan_handovers", lambda h: {}), mock.patch.object(pkg, "_handover_stamps", lambda h: {}), \
            sub(pkg, "async_remove_entry", AsyncMock()):
        asyncio.run(pkg.async_remove_entry(NS(), NS(entry_id="e", data={}, options={})))
    return bool(calls)

def _headroom(when):
    t = tariff.CapacityTariff(enabled=True, price_per_kw=50.0, months=(12, 1, 2))
    me = NS(_fuse_kw=lambda: None, _capacity_tariff=lambda: t, _peak_tracker=NS(threshold_kw=lambda *a: float("inf")), _measured_house_power=1.0, _optimization_result=None)
    with mock.patch.object(coordinator.dt_util, "now", lambda *a: when): return C._power_headroom(me)
@probe("automations", "coordinator:HeatPumpOptimizerCoordinator._power_headroom", "e353400f07")
def unavailable_only_unbounded(): return not _headroom(NOW.replace(month=1) if P else NOW)["available"]
@probe("automations", "coordinator:HeatPumpOptimizerCoordinator._power_headroom", "1683e34076")
def tariff_makes_it_report(): return "headroom_kw" not in _headroom(NOW.replace(month=1) if P else NOW)
@probe("automations", "coordinator:HeatPumpOptimizerCoordinator._power_headroom", "9a4e41150a")
def tariff_only_reads_zero(): return _headroom(NOW.replace(month=1) if P else NOW).get("headroom_kw") != 0.0
@probe("automations", "price_model:prices_from_entity_state", "1e02d4340f")
def price_is_spot_plus_fee():
    rows = [{"start": (NOW + timedelta(hours=h)).isoformat(), "end": (NOW + timedelta(hours=h + 1)).isoformat(), "value": 1.0} for h in range(24)]
    out = price_model.prices_from_entity_state(NS(state="1.0", attributes={"raw_today": rows, "unit_of_measurement": "SEK/kWh"}), 1.0 if P else 1.25, 0.0 if P else 0.1, "SEK")
    return max(float(v) for r in out for k, v in r.items() if isinstance(v, (int, float))) > 1.0001
@probe("automations", "sensor:PowerHeadroomSensor.native_unit_of_measurement", "6272681fe7")
def number_fits_a_current_entity():
    from custom_components.heatpump_optimizer import sensor
    with sub(sensor.PowerHeadroomSensor, "_attr_native_unit_of_measurement", "A"):
        return str(getattr(sensor.PowerHeadroomSensor._attr_native_unit_of_measurement, "value", sensor.PowerHeadroomSensor._attr_native_unit_of_measurement)) != "A"
@probe("automations", "manual_plan:ManualOverride.state_at (docs/automations.md condition)", "87344eb218")
def same_override_never_refires():
    md = Path("docs/automations.md").read_text()
    cond = re.search(r"- >-\n(\s+\{\{ trigger\.from_state is none.*?\}\})\n\s+action:", md, re.S).group(1)
    mo = {"expires_at": "2026-07-15T18:00:00+00:00"}
    frm = NS(attributes={"manual_override": mo} if P else {})  # unavailable after a restart: no attributes
    # The template's expression uses only operators Python shares with Jinja, `none` apart.
    expr = " ".join(cond.strip().strip("{}").split()).replace(" none", " None")
    return bool(eval(expr, {"trigger": NS(from_state=frm, to_state=NS(attributes=NS(manual_override=NS(**mo))))}))
@probe("automations", "inputs:InputHealth.details", "832e3118c3")
def every_late_input_fires():
    h = inputs.InputHealth(); h.readings = {"k": inputs.InputReading("k", "sensor.k", None, age_minutes=900.0, max_age_minutes=60.0, problem="stale", quiet=not P)}
    return not notifier._inputs({"input_problems": h.details()})
@probe("automations", "notifier:_manual", "6283eef291")
def once_per_release():
    f = lambda steps: notifier._manual({"manual_plan": {"expires_at": "T", "released_space": [{"step": s, "reason": "safety"} for s in steps], "released_dhw": []}})["manual_plan:space"]
    orig = notifier._manual
    with sub(notifier, "_manual", lambda d: {k: o._replace(**{o._fields[1]: str(o[2]["steps"])}) if hasattr(o, "_replace") else dataclasses.replace(o, **{dataclasses.fields(o)[1].name: str(o.data["steps"])}) for k, o in orig(d).items()}):
        a, b = f([1]), f([1, 5])
    second = lambda o: o[1] if isinstance(o, tuple) else getattr(o, dataclasses.fields(o)[1].name)
    return second(a) == second(b)

def default_off(key, unit):
    @probe("index", "entry_config:EntryConfig." + key, unit)
    def learner_runs(key=key): return not getattr(entry_config.EntryConfig.from_mapping({key: True} if P else {}), key)
default_off("solar_aperture_learning_enabled", "0c9c1ba6e6")
default_off("internal_gains_learning_enabled", "0c9c1ba6e6")
default_off("comfort_learning_enabled", "4c15fe28c4")
default_off("curve_learning_enabled", "4c15fe28c4")
default_off("dhw_quantile_targets_enabled", "7b34f8171a")
@probe("index", "coordinator:HeatPumpOptimizerCoordinator._contract_comparison", "b58f9e4d44")
def settled_three_ways():
    led = NS(metered_energy=lambda m: {"kwh": 100.0, "sek": 90.0}, line=lambda m, k: {"sek": 0.0}, meta_mean=lambda m, k: 1.0)
    me = NS(_ledger=led, _config=entry_config.EntryConfig.from_mapping({"contract_fixed_price": 1.5} if P else {}))
    out = C._contract_comparison(me, "2026-07")
    return sum(k in out for k in ("hourly_spot_sek", "monthly_avg_spot_sek", "fixed_sek")) < 3

t0, c0, h0 = time.process_time(), time.thread_time(), {}
errors = 0
for group, symbol, units, fn in PROBES:
    try: hit = bool(fn())
    except Exception:
        errors += 1; print("ERROR", fn.__name__, traceback.format_exc().splitlines()[-1], "|", traceback.format_exc().splitlines()[-3].strip()[:150]); continue
    h0[group] = h0.get(group, 0) + hit
    print("CONTRADICTED" if hit else "HOLDS", group, symbol, fn.__name__, ",".join(units), flush=True)
for g in ("da", "curve", "automations", "index"): print(f"RESULT {g}_contradicted={h0.get(g, 0)} count")
print(f"RESULT probes={len(PROBES)} count\nRESULT errors={errors} count")
print(f"RESULT thread_factor={(time.process_time() - t0) / max(time.thread_time() - c0, 1e-9):.2f} ratio\nRESULT load1={os.getloadavg()[0]:.2f} load\nRESULT swapins={resource.getrusage(resource.RUSAGE_SELF).ru_nswap} count")
