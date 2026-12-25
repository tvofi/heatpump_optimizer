"""One install's learner cycles on ROOT's real coordinator, every cycle's learned state as a line.
usage: bits.py ROOT INSTALL [CYCLES] [--fault]   compare two ROOTs' outputs with cmp.
Every cycle also settles the last one (frequency, coupling, flow lift, hybrid span) and runs the drift watch; two real
solves run in-process; the whole diagnostics download is read every 32 cycles."""
import asyncio, json, math, re, sys, random
from datetime import datetime, timedelta, timezone
root, name = sys.argv[1], sys.argv[2]
N = int(sys.argv[3]) if len(sys.argv) > 3 else 480
sys.path[:0] = [root + "/tests/hastub", root + "/tests", root + "/custom_components"]
from harness import FakeEntry, FakeHass, FakeState
from homeassistant.util import dt as dt_mod
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator
import heatpump_optimizer.coordinator as cm
from heatpump_optimizer import diagnostics, hybrid_source, room_record
async def in_process(hass, optimizer, inputs): return cm.optimize_in_process(optimizer, inputs)
cm._await_optimize = in_process
S = dict(tibber_token="x", weather_entity="weather.home", indoor_temp_entity="sensor.indoor", outdoor_temp_entity="sensor.outdoor",
         heat_pump_power_entity="sensor.hp_power", solar_radiation_entity="sensor.solar", optimization_interval=15)
FLAGS = dict(solar_aperture_learning_enabled=True, internal_gains_learning_enabled=True, capacity_curve_enabled=True, curve_learning_enabled=True)
TWO = {"two_zone_mode": "on", "upper_floor_thermal_mass": 3.0, "lower_floor_thermal_mass": 8.0}
def groups():
    from dataclasses import replace
    from heatpump_optimizer import zone_groups as zg
    e = dict(emitter_kind=["slab"] * 3, slab_mass_kwh_per_k=[3.0, 1.0, 1.0], slab_transfer_kw_per_k=[1.0] * 3)
    return zg.serialize_zone_groups(tuple(replace(zg.ZoneGroupSpec(f"g{i}", f"Label {i}", rooms=(f"climate.r{i}",), sensor_entity=f"sensor.g{i}",
        adjacency=((f"g{i + 1}", 0.05),) if i < 2 else ()), **{k: v[i] for k, v in e.items()}) for i in range(3)))
HYB = {"hybrid_source_enabled": True, "hybrid_source_cost": 0.6, "hybrid_source_capacity_kw": 6.0, "hybrid_source_hold_temp": 40.0, "mixing_valve_mode": "smart_read", "buffer_tank_temp_entity": "sensor.buffer"}
X = {
 "groups": lambda: {"heat_loss_coefficient": 0.2, "zone_groups": groups()},
 "cop": {**FLAGS, "heat_pump_cop_entity": "sensor.cop", "heat_pump_supply_temp_entity": "sensor.supply"},
 # each group's calling is known and its history's verdict given, so its own split folds
 "ownsplit": lambda: {**FLAGS, "heat_loss_coefficient": 0.2, "zone_groups": groups(), "room_temperature_entities": [f"climate.r{i}" for i in range(3)]},
 "hybrid": {**FLAGS, **HYB},
 "hybridflag": {**FLAGS, **HYB, "hybrid_source_availability_entity": "binary_sensor.boiler", "heat_pump_thermal_power_entity": "sensor.heat"},
 "valve": {**FLAGS, "mixing_valve_mode": "smart_read", "buffer_tank_temp_entity": "sensor.buffer", "heat_pump_thermal_power_entity": "sensor.heat"},
 "twovalve": {**FLAGS, **TWO, "mixing_valve_mode": "manual", "lower_floor_temp_entity": "sensor.lower", "buffer_tank_temp_entity": "sensor.buffer"},
 "write": {**FLAGS, "mixing_valve_mode": "smart_write", "mixing_valve_write_entity": "number.valve", "buffer_tank_temp_entity": "sensor.buffer"},
 "wood": {**FLAGS, "wood_furnace_enabled": True, "wood_tank_top_entity": "sensor.buffer", "wood_tank_volume": 750, "dhw_enabled": True, "dhw_temp_entity": "sensor.dhw", "heat_pump_thermal_power_entity": "sensor.heat"},
 "combi": {**FLAGS, "dhw_enabled": True, "dhw_combi_tank_enabled": True, "mixing_valve_mode": "smart_read", "buffer_tank_temp_entity": "sensor.buffer"},
 "curve": {**FLAGS, "heat_curve_displace_entity": "number.curve", "heat_pump_supply_temp_entity": "sensor.supply"},
 "freq": {**FLAGS, "compressor_freq_entity": "number.freq", "freq_control_mode": "control", "compressor_freq_min_hz": 20, "compressor_freq_max_hz": 90},
 "extheat": {**FLAGS, "external_heat_detection_enabled": True, "external_heat_entity": "binary_sensor.stove"},
 "roomsource": {**FLAGS, "room_source_a_kind": "stove", "room_source_a_zone": "both", "room_source_a_power_entity": "sensor.stove_kw", "room_source_a_rated_kw": 4.0},
 "nocool": {**FLAGS, "no_cooling_circuit": True},
 "plain": {},
 "flags": FLAGS,
 "heat": {**FLAGS, "heat_pump_thermal_power_entity": "sensor.heat", "heat_pump_supply_temp_entity": "sensor.supply", "buffer_tank_temp_entity": "sensor.buffer"},
 "two": {**FLAGS, **TWO, "lower_floor_temp_entity": "sensor.lower", "buffer_tank_temp_entity": "sensor.buffer"},
 "twoblind": {**TWO},
 "counter": {**FLAGS, "heat_pump_heat_energy_entity": "sensor.heat_kwh", "heat_pump_energy_entity": "sensor.hp_kwh"},
 "nopower": {"heat_pump_power_entity": None},
 "dhw": {**FLAGS, "dhw_enabled": True, "dhw_temp_entity": "sensor.dhw", "heat_pump_thermal_power_entity": "sensor.heat"},
}[name]
X = X() if callable(X) else X
cfg = {k: v for k, v in {**S, **X}.items() if v is not None}
rnd = random.Random(7); t = datetime(2026, 1, 5, tzinfo=timezone.utc); dt_mod.freeze(t)
if name == "ownsplit": room_record.report_of = lambda c: {"groups": {f"g{i}": {"verdict": "separable"} for i in range(3)}}
hass, entry = FakeHass(), FakeEntry(data=cfg)
c = HeatPumpOptimizerCoordinator(hass, entry); c._snapshots_loaded = True
L = getattr(c, "_learned", None)
g = lambda new, old: getattr(L, new) if L is not None else getattr(c, old)
STORE = L.store if L is not None else c._thermal_learning_store
saves = []; _save = STORE.async_save
async def counted(doc): saves.append({k: v for k, v in doc.items() if k != "updated_at"}); return await _save(doc)
STORE.async_save = counted
payload = lambda: L.payload() if L is not None else c._thermal_learning_payload()
run = asyncio.run
def seen():
    p = {k: v for k, v in payload().items() if k != "updated_at"}
    return json.dumps([p, repr(c._ctx._thermal_params), dict(c._learner_freezes), repr(c._ctx._current_state), c._learning_view(), len(saves), saves[-1:], repr(hybrid_source.observed(c)), L.freq_map.as_dict() if L is not None else c._freq_map.as_dict()], sort_keys=True, default=repr)
room, kwh, ekwh, buf, dhw = 21.0, 100.0, 50.0, 38.0, 50.0
snap = None; folds = {}
for i in range(N):
    dt_mod.freeze(t); h = (i * .25) % 24
    out = 2 + 5 * math.sin((h - 9) / 24 * 6.28) - 4 * (i // 192)
    asked = 3.0 if (h < 6 or 12 < h < 16) else 1.0 if h < 20 else 0.0
    drawn = max(0.0, asked * (1.05 + rnd.uniform(-.08, .08))); heat = drawn * 3.1
    sun = max(0.0, 400 * math.sin((h - 8) / 8 * 3.14)) if 8 < h < 16 else 0.0
    room += .25 * (heat + sun / 400 - .16 * (room - out)) / 9.0; room = min(max(room, 17), 24) + rnd.uniform(-.02, .02)
    kwh += heat * .25; ekwh += drawn * .25; buf += .6 if asked else -.12; buf = min(buf, 45); dhw = dhw - .1 if dhw > 42 else 52.0
    for e, v, u in (("indoor", room, "°C"), ("lower", room - .8, "°C"), ("outdoor", out, "°C"), ("hp_power", drawn, "kW"), ("solar", sun, "W/m²"), ("heat", heat, "kW"),
                    ("supply", 30 + 8 * (asked > 0), "°C"), ("buffer", buf, "°C"), ("dhw", dhw, "°C"), ("cop", 3.1 + rnd.uniform(-.1, .1), ""), ("g0", room, "°C"), ("g1", room - .5, "°C"), ("g2", room - .9, "°C"), ("heat_kwh", kwh, "kWh"), ("hp_kwh", ekwh, "kWh")):
        if i % 97 == 50 and e == "outdoor": hass.states.set("sensor.outdoor", FakeState("unavailable", last_updated=t)); continue
        hass.states.set("sensor." + e, FakeState(f"{v:.3f}", last_updated=t, unit=u))
    for j in range(3): hass.states.set(f"climate.r{j}", FakeState("heat", last_updated=t, attributes={"hvac_action": "heating" if asked else "idle", "current_temperature": room - .4 * j}))
    hass.states.set("binary_sensor.boiler", FakeState("on" if (i // 8) % 3 == 0 else "off", last_updated=t))
    hass.states.set("binary_sensor.stove", FakeState("on" if 17 < h < 21 else "off", last_updated=t))
    hass.states.set("sensor.stove_kw", FakeState("3.0" if 17 < h < 21 else "0.0", last_updated=t, unit="kW"))
    hass.states.set("number.freq", FakeState(f"{20 + 14 * drawn:.1f}", last_updated=t, unit="Hz"))
    for e, v in (("number.curve", "0"), ("number.valve", "21")): hass.states.set(e, FakeState(v, last_updated=t))
    c._prices = [{"starts_at": (t.replace(hour=0, minute=0) + timedelta(hours=k)).isoformat(), "total": 1 + .1 * (k % 4)} for k in range(48)]
    c._weather_forecast = [{"datetime": (t.replace(minute=0) + timedelta(hours=k)).isoformat(), "temperature": out, "wind_speed": 3.0} for k in range(48)]
    run(c._update_current_state())
    c._current_action = {"power": asked, "dhw_power": 0.0, "mode": "comfort"}
    folds["settled"] = folds.get("settled", 0) + (hybrid_source.observed(c).settled is not None); print("settled", hybrid_source.observed(c).settled)
    c._record_accuracy()  # settles the pending interval, folds, opens the next one
    if i == 300: v = L.vent_cusum if L is not None else c._vent_cusum; v.tripped, v.last_fed = True, t - timedelta(days=30)  # a latch nothing feeds
    run(c._async_watch_learning_drift())
    if i in (120, 260): plan = run(c.async_run_optimization()); print("plan", plan, c._solve_failures, re.sub(r"solve_time_ms=[\d.]+", "", repr(c._optimization_result))); solved = c._optimization_result is not None
    if i % 32 == 31: entry.runtime_data = c; print("diag", json.dumps(run(diagnostics.async_get_config_entry_diagnostics(hass, entry)), sort_keys=True, default=repr))
    ob = hybrid_source.observed(c); folds["hybrid"] = folds.get("hybrid", 0) + (ob.interval is not None); folds["hybrid_kwh"] = round(folds.get("hybrid_kwh", 0) + (ob.interval or (0,))[0], 2)
    folds["peak_kw"] = round(max(folds.get("peak_kw", 0), *(c._optimization_result.power_schedule if i in (120, 260) else (0,))), 1)
    if i == N // 3: snap = c._learner_snapshot_payloads()
    if i == N // 2: c._apply_learner_payloads(json.loads(json.dumps(snap, default=repr)))
    if i == N // 2 + 20: run(c.async_update_thermal_params({"house_heat_loss_coefficient": 0.17, "buffer_cooling_rate": .4}))
    if i == N // 2 + 90: run(c.async_reset_heat_loss_learners())
    if "--fault" in sys.argv and i == N // 4: (setattr(L, "house_heat_loss_samples", g("house_heat_loss_samples", "_house_heat_loss_samples") + 1) if L is not None else setattr(c, "_house_heat_loss_samples", c._house_heat_loss_samples + 1))
    for k in ("house_heat_loss_samples", "buffer_cooling_samples", "cop_samples"):
        v = g(k, "_" + k); folds[k] = max(folds.get(k, 0), v)
    folds["aperture"] = max(folds.get("aperture", 0), g("solar_aperture", "_solar_aperture")["n"]); folds["splits"] = max(folds.get("splits", 0), sum(x.samples for x in g("splits", "_splits").values())); folds["base"] = max(folds.get("base", 0), len(g("cop_baseline", "_cop_baseline")))
    folds["flow"] = max(folds.get("flow", 0), g("flow_bias", "_flow_bias").samples); folds["cap"] = max(folds.get("cap", 0), len(g("capacity_envelope", "_capacity_envelope")))
    print(i, seen()); folds["groups"] = {k: v.samples for k, v in g("splits", "_splits").items() if v.samples > folds.get("groups", {}).get(k, 0)} or folds.get("groups", {}); t += timedelta(minutes=15)
run(L.async_save() if L is not None else c._async_save_thermal_learning())
c2 = HeatPumpOptimizerCoordinator(hass, entry); L2 = getattr(c2, "_learned", None)
doc = {**payload(), "freq_fallback": True, "snow_accum_cm": 4.0, "immersion_events": ["2026-01-05T00:00:00+00:00"]}
async def load(): return doc
st = L2.store if L2 is not None else c2._thermal_learning_store
st.async_load = load
run(L2.async_load() if L2 is not None else c2._async_load_thermal_learning())
p2 = L2.payload() if L2 is not None else c2._thermal_learning_payload(); p2.pop("updated_at"); print("reload", json.dumps(p2, sort_keys=True, default=repr))
print(name, {**folds, 'saves': len(saves), 'freq': len(g('freq_map', '_freq_map').buckets), 'plan': solved}, file=sys.stderr)
