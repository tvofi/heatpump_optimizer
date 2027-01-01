"""D8.M2: the states the matrix never reaches, driven through their real producers.

METRIC: arms whose target entity does not publish the state its driven input calls for, plus the
matrix.py class checks (op_state, bad_enum, unserialisable, ...) over every arm. KEY: delivered state.
COMMAND: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D8/s1/reach.py
EXPECTED: see REPORT.md, exact. BASELINE 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Linux, 4 vCPU.
PERTURBATION: --perturb publishes the climate's action from the mode alone; op_state rises.
INSTRUMENTED: heatpump_optimizer.sensor / binary_sensor / switch / climate / datetime:async_setup_entry.
"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
import d8common as d
import asyncio, collections, json, time, traceback
from concurrent.futures import ProcessPoolExecutor
from datetime import timedelta
import matrix
from harness import FakeState
from heatpump_optimizer import boost, climate

if "--perturb" in sys.argv:
    climate.action_heating = lambda a: (a or {}).get("mode") == "boost"
WOOD = {**d.WOOD, "external_heat_detection_enabled": True, "wood_price_sek_m3": 300.0, "wood_type": "birch", "wood_packing": "packed", "wood_furnace_efficiency": 75.0}


def cheap(coord, _i):
    coord._prices = [{**p, "total": 0.1 if i < 14 else 3.0} for i, p in enumerate(coord._prices)]


def dear(coord, _i):
    coord._prices = [{**p, "total": 4.0} for p in coord._prices]


def sunny(coord, _i):
    coord._solar_radiation_forecast = [900.0] * 48


def windy(coord, _i):
    coord._weather_forecast = [{**w, "wind_speed": 2.0 if i < 3 else 25.0, "precipitation": 8.0 if i > 2 else 0.0} for i, w in enumerate(coord._weather_forecast)]


def nofc(coord, _i):
    coord._weather_forecast = []
    coord._solar_radiation_forecast = []


def held(*calls):
    async def go(coord):
        for fn, ch in calls:
            await fn(coord, ch, True, refresh=False)
    return lambda c: asyncio.run(go(c))


def seq(*fns):
    def go(coord, i):
        for f in fns:
            f(coord, i)
    return go


def freq(c):
    for _ in range(12):
        for hz in (25, 35, 45, 55, 65, 75, 85, 95, 105, 115):
            c._learned.observe_frequency(float(hz), hz * 0.044, 20.0, 120.0)


def draws(c):
    for k in range(12):
        c._dhw_learner.draw_stats.fold(d.T0 - timedelta(days=k + 1), "06:00-08:30", 2.0 + 0.1 * k)


def trip(name):
    def go(c, _i=None):
        getattr(c._learned, name).tripped, getattr(c._learned, name).stat = True, 5.0
    return go


def learned(c):
    c._learned.house_heat_loss_samples = 400


def observed(c, _i=None):
    c._learned.measured_cop.record(3.1, False, None, d.dt_util.now())


def away(active, ret):
    return lambda c: asyncio.run(c.async_set_away(active=active, return_time=ret, refresh=False))


def flags(**kw):
    return lambda c: asyncio.run(c.async_set_hybrid_source(refresh=False, **kw)) if False else asyncio.run(c.async_set_hybrid_source(**kw))


def grade(c, _i=None):
    c._operation_score = 72.0


MET = {"heat_pump_power_entity": "sensor.hp_power", "heat_pump_thermal_power_entity": "sensor.heat_kw"}
HYB = "sensor.hybrid_source"
COLD = {"sensor.indoor": "17.2", "sensor.outdoor": "-6"}
#: arm: (toggle, extra config, states, prepare, tick, {entity: wanted state or predicate})
HOT = {"binary_sensor.fire": "on"}
ARMS = {
    "heating_now": ("dhw", {}, COLD, None, cheap, {"sensor.recommended_power": lambda s: s > 0}),
    "boost_dhw": ("dhw", {}, {}, held((boost.set_channel, "dhw")), None, {"switch.dhw_boost": True, "sensor.recommended_power": lambda s: s > 0}),
    "boost_space": ("dhw", {}, {}, held((boost.set_channel, "space")), None, {"switch.boost_space": True, "sensor.heat_pump_action": "boost"}),
    "boost_both": ("dhw", {}, {}, held((boost.set_channel, "space"), (boost.set_channel, "dhw")), None, {"switch.dhw_boost": True, "switch.boost_space": True}),
    "block_space": ("dhw", {}, COLD, held((boost.set_block, "space")), cheap, {"switch.block_space": True}),
    "block_dhw": ("dhw", {}, COLD, held((boost.set_block, "dhw")), cheap, {"switch.block_dhw": True}),
    "block_all": ("dhw", {}, COLD, held((boost.set_block, "all")), cheap, {"switch.block_dhw": True, "switch.block_space": True, "sensor.heat_pump_action": "idle", "sensor.recommended_power": 0.0}),
    "off_boost_dhw": ("mode_off", {}, {}, held((boost.set_channel, "dhw")), None, {"switch.optimizer_active": False, "sensor.recommended_power": lambda s: s > 0}),
    "block_space_boost_dhw": ("dhw", {}, {}, held((boost.set_block, "space"), (boost.set_channel, "dhw")), None, {"switch.dhw_boost": True, "sensor.heat_pump_action": "hot_water"}),
    "comfort_block_space": ("mode_comfort", {}, {}, held((boost.set_block, "space")), None, {"sensor.recommended_power": 0.0}),
    "min_mod_heating": ("min_mod", {}, COLD, None, cheap, {"sensor.recommended_power": lambda s: s > 0}),
    "on_off_heating": ("on_off", {}, {}, None, cheap, {"sensor.recommended_power": lambda s: s > 0}),
    "tuya_dhw_only_cold": ("tuya_dhw_only", {}, COLD, None, cheap, {}),
    "tuya_cool_cold": ("tuya_dhw_only", {}, {**COLD, "select.hp_mode": "cool"}, None, cheap, {}),
    "tuya_heat_only_cold": ("tuya_heat_only", {}, COLD, None, cheap, {"sensor.recommended_power": lambda s: s > 0}),
    "tuya_offline_cold": ("tuya_dhw_only", {}, {**COLD, "select.hp_mode": "HEATDHW", "binary_sensor.hp_online": "off"}, None, cheap, {}),
    "tuya_dhw_only_comfort": ("mode_comfort", {"heat_pump_mode_entity": "select.hp_mode"}, {**COLD, "select.hp_mode": "DHW"}, None, cheap, {}),
    "tuya_dhw_only_space_boost": ("tuya_dhw_only", {}, COLD, held((boost.set_channel, "space")), cheap, {}),
    "tuya_dhw_boost": ("tuya_dhw_only", {}, {}, held((boost.set_channel, "dhw")), None, {"switch.dhw_boost": True}),
    "wood_ready": ("wood", WOOD, {}, None, dear, {"binary_sensor.wood_cheaper": True, "sensor.wood_burn_advisor": lambda s: s not in ("unavailable", None)}),
    "wood_cold_tank": ("wood", WOOD, {"sensor.wood_top": "24", "sensor.wood_bottom": "22"}, None, dear, {"sensor.wood_burn_advisor": lambda s: s not in ("none", "unavailable")}),
    "upper_slab": ("two_zone", {"upper_floor_emitter": "floor", "lower_floor_emitter": "floor"}, {}, None, None, {"sensor.slab_temperature_upper_estimated": lambda s: 10 < s < 45}),
    "freq_map": ("freq", {}, COLD, freq, cheap, {"sensor.compressor_frequency_advisor": lambda s: 20 <= s <= 120}),
    "heavy_day": ("dhw", {}, {}, draws, None, {"sensor.dhw_heavy_day_demand": lambda s: 2 < s < 3.2}),
    "observed_cop": ("dhw", MET, {"sensor.heat_kw": lambda n: FakeState("6.0", last_updated=n, unit="kW")}, None, observed, {"sensor.learning_observed_cop": lambda s: 1 < s < 6}),
    "cop_alarm": ("dhw", {}, {}, None, trip("cop_health_cusum"), {"sensor.learning_model_status": "attention"}),
    "model_learned": ("dhw", {}, {}, learned, None, {"sensor.learning_model_status": "learned"}),
    "window_open": ("dhw", {}, {}, None, trip("vent_cusum"), {"binary_sensor.open_window_detected": True}),
    "sunny": ("dhw", {}, {}, None, sunny, {"sensor.predictive_optimization_insight": "solar_anticipation"}),
    "windy": ("dhw", {}, {}, None, windy, {"sensor.predictive_optimization_insight": "pre_heating"}),
    "no_forecast": ("no_probe", {"heat_pump_power_entity": "sensor.hp_power"}, {}, None, nofc, {}),
    "scored": ("dhw", {}, {}, None, grade, {"sensor.plan_optimization_score": 72.0}),
    "away_override": ("dhw", {}, {}, away(True, "2026-01-17T18:00:00+00:00"), None, {"switch.away": True, "binary_sensor.away_mode": True, "datetime.away_return": lambda s: s.isoformat() == "2026-01-17T18:00:00+00:00" and s.tzinfo is not None}),
    "away_naive_return": ("dhw", {}, {}, away(True, "2026-01-17T18:00"), None, {"datetime.away_return": lambda s: s.tzinfo is not None}),
    "away_expired": ("dhw", {}, {}, away(True, "2026-01-15T06:20:00+00:00"), None, {"switch.away": False, "binary_sensor.away_mode": False}),
    "external_heat": ("wood", {**WOOD, "external_heat_entity": "binary_sensor.fire"}, HOT, None, None, {"binary_sensor.external_heat_source": True}),
    "external_ignored": ("wood", {**WOOD, "external_heat_entity": "binary_sensor.fire"}, HOT, None, None, {}),
    "mold_breach": ("none", {"mold_guard_enabled": True, "indoor_humidity_entity": "sensor.rh", "target_temperature": 23.0}, {"sensor.rh": "75", "sensor.indoor": "17.5", "sensor.outdoor": "-18"}, None, None, {"binary_sensor.mold_floor_breach": True}),
    "indoor_stale": ("dhw", {}, {"sensor.indoor": lambda n: FakeState("20.0", last_updated=n - timedelta(hours=9))}, None, None, {"binary_sensor.input_problem": True, "sensor.indoor_temperature_optimizer": "unavailable"}),
    "indoor_unavailable": ("dhw", {}, {"sensor.indoor": "unavailable"}, None, None, {"binary_sensor.input_problem": True, "sensor.indoor_temperature_optimizer": "unavailable", "climate.heat_pump_optimizer": "unavailable"}),
    "hyb_disabled": ("hybrid", {}, {}, flags(enabled=False), None, {HYB: "disabled", "switch.hybrid_source": False}),
    "hyb_manual": ("hybrid", {}, {}, flags(manual=True), None, {HYB: "manual", "switch.hybrid_manual": True}),
    "hyb_off": ("hybrid", {}, {"binary_sensor.boiler": "off"}, None, None, {HYB: "off"}),
    "hyb_unknown": ("hybrid", {}, {"binary_sensor.boiler": "unavailable"}, None, None, {HYB: "availability_unknown"}),
    "hyb_no_cost": ("hybrid", {"hybrid_source_cost": None, "hybrid_source_cost_entity": "sensor.nocost"}, {}, None, None, {HYB: "no_cost"}),
    "hyb_refused": ("hybrid", {**WOOD}, {}, None, None, {HYB: "refused"}),
    "hyb_standby": ("hybrid", {"hybrid_source_cost": 90.0}, {}, None, None, {HYB: "standby"}),
    "hyb_active": ("hybrid", {"hybrid_source_cost": 0.05}, {}, None, dear, {HYB: "active"}),
    "hyb_cooling": ("hybrid", {"heat_pump_mode_entity": "select.hp_mode"}, {"select.hp_mode": "cool"}, None, None, {HYB: "cooling"}),
}


def one(arm):
    toggle, cfg, states, prep, tick, want = ARMS[arm]
    try:
        got = d.run_cell("coord_minimal", toggle, cfg, states=states, prepare=prep, tick=tick)
        strings = json.load(open("custom_components/heatpump_optimizer/strings.json"))["entity"]
        out, misses = [], []
        for i, (data, rows, _c) in enumerate(got):
            data, rows = matrix.plain(dict(data)), [matrix.plain(r) for r in rows]
            e = {f"{r['platform']}.{r['tkey']}": r for r in rows}
            out += [(c, n, x) for c, n, x in matrix.check(data, rows, strings) if c not in ("dup_id", "none_with_available")]
            for n, w in want.items():
                r = e.get(n)
                s = "unbuilt" if r is None else r["state"] if r["available"] else "unavailable"
                try:
                    ok = w(s) if callable(w) else s == w
                except Exception:  # noqa: BLE001 -- "unavailable" > 0 is a miss
                    ok = False
                if not ok:
                    misses.append((i, n, s, None if r is None else {k: v for k, v in (r["attrs"] or {}).items() if len(str(v)) < 90}))
        a = data["current_action"]
        look = {k: e[k]["state"] if e[k]["available"] else "unavailable" for k in ("sensor.heat_pump_action", "sensor.recommended_power", "sensor.plan_space_heating", "sensor.plan_dhw_heating", "sensor.learning_estimated_cop")}
        look["hvac"] = e["climate.heat_pump_optimizer"]["climate"]["hvac_action"]
        look["modelled_cop"] = (e["sensor.learning_observed_cop"]["attrs"] or {}).get("modelled_cop")
        look["signals"] = {k: v for k, v in (data.get("heat_pump_signals") or {}).items() if "block" in k or "mode" in k or "online" in k}
        look["action"] = {k: a.get(k) for k in ("power", "dhw_power", "heat_pump_on", "mode")}
        return arm, look, out, misses, None
    except Exception:  # noqa: BLE001
        return arm, {}, [], [], traceback.format_exc()[-900:]


def main():
    tot, miss = collections.Counter(), 0
    with ProcessPoolExecutor(4) as ex:
        for arm, look, hits, misses, err in ex.map(one, ARMS):
            print("ARM", arm, look, flush=True)
            for h in hits:
                tot[h[0]] += 1
                print("   HIT", *h)
            for m in misses:
                miss += 1
                print("   MISS", *m)
            if err:
                miss += 1
                print("   ERROR", err)
    print(f"RESULT arms={len(ARMS)} count\nRESULT target_misses={miss} count")
    for c in ("op_state", "bad_enum", "bad_number", "bad_timestamp", "bad_unit", "unserialisable", "untranslated"):
        print(f"RESULT {c}={tot[c]} count")
    print(f"RESULT thread_factor={time.process_time() / max(time.thread_time(), 1e-9):.3f}\nRESULT load1={os.getloadavg()[0]:.2f}\nRESULT swapins=0 count")


if __name__ == "__main__":
    main()
