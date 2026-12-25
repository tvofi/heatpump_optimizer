"""One install's learner cycles on ROOT's real coordinator, every cycle's learned state as a line.
usage: bits.py ROOT INSTALL [CYCLES] [--fault]   compare two ROOTs' outputs with cmp; the solver is not run."""
import asyncio, json, math, sys, random
from datetime import datetime, timedelta, timezone
root, name = sys.argv[1], sys.argv[2]
N = int(sys.argv[3]) if len(sys.argv) > 3 else 480
sys.path[:0] = [root + "/tests/hastub", root + "/tests", root + "/custom_components"]
from harness import FakeEntry, FakeHass, FakeState
from homeassistant.util import dt as dt_mod
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator
import heatpump_optimizer.coordinator as cm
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
X = {
 "groups": lambda: {"heat_loss_coefficient": 0.2, "zone_groups": groups()},
 "cop": {**FLAGS, "heat_pump_cop_entity": "sensor.cop", "heat_pump_supply_temp_entity": "sensor.supply"},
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
    return json.dumps([p, repr(c._ctx._thermal_params), dict(c._learner_freezes), repr(c._ctx._current_state), c._learning_view(), len(saves), saves[-1:]], sort_keys=True, default=repr)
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
    run(c._update_current_state())
    c._current_action = {"power": asked, "dhw_power": 0.0, "mode": "comfort"}
    if i % 3 == 0: (L.fold_flow_lift((asked, 0.0)) if L is not None else cm._fold_flow_lift(c, (asked, 0.0)))
    if i == N // 3: snap = c._learner_snapshot_payloads()
    if i == N // 2: c._apply_learner_payloads(json.loads(json.dumps(snap, default=repr)))
    if i == N // 2 + 20: run(c.async_update_thermal_params({"house_heat_loss_coefficient": 0.17, "buffer_cooling_rate": .4}))
    if i == N // 2 + 90: run(c.async_reset_heat_loss_learners())
    if "--fault" in sys.argv and i == N // 4: (setattr(L, "house_heat_loss_samples", g("house_heat_loss_samples", "_house_heat_loss_samples") + 1) if L is not None else setattr(c, "_house_heat_loss_samples", c._house_heat_loss_samples + 1))
    for k in ("house_heat_loss_samples", "buffer_cooling_samples", "cop_samples"):
        v = g(k, "_" + k); folds[k] = max(folds.get(k, 0), v)
    folds["aperture"] = max(folds.get("aperture", 0), g("solar_aperture", "_solar_aperture")["n"]); folds["splits"] = max(folds.get("splits", 0), sum(x.samples for x in g("splits", "_splits").values())); folds["base"] = max(folds.get("base", 0), len(g("cop_baseline", "_cop_baseline")))
    folds["flow"] = max(folds.get("flow", 0), g("flow_bias", "_flow_bias").samples); folds["cap"] = max(folds.get("cap", 0), len(g("capacity_envelope", "_capacity_envelope")))
    print(i, seen()); t += timedelta(minutes=15)
run(L.async_save() if L is not None else c._async_save_thermal_learning())
c2 = HeatPumpOptimizerCoordinator(hass, entry); L2 = getattr(c2, "_learned", None)
doc = {**payload(), "freq_fallback": True, "snow_accum_cm": 4.0, "immersion_events": ["2026-01-05T00:00:00+00:00"]}
async def load(): return doc
st = L2.store if L2 is not None else c2._thermal_learning_store
st.async_load = load
run(L2.async_load() if L2 is not None else c2._async_load_thermal_learning())
p2 = L2.payload() if L2 is not None else c2._thermal_learning_payload(); p2.pop("updated_at"); print("reload", json.dumps(p2, sort_keys=True, default=repr))
print(name, {**folds, 'saves': len(saves)}, file=sys.stderr)
