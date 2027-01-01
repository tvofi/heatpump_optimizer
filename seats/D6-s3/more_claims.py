#!/usr/bin/env python3
"""D6-s3 part 2: en.json sentences part 1 left undecided, decided by driving production.

Metric: false_en_json is the number of distinct sentences of en.json whose stated fact the named production symbol, driven
on the state the sentence covers, contradicts (for the COP sentence and the glazing sentence: together with the makers'
figures in SHEETS, found by web search 2027-01-01). Key: a sentence counts only while it stands verbatim in the file and
the delivered value contradicts it, so an honest text fix or a code fix lowers the count.

Run:  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s3/more_claims.py [--perturb] [name ...]
Expected (exact counts): see more_claims.log. --perturb patches the default heat loss to the preset's own figure for a
house built after 2005 and the COP reference point to -7 C; the two sentences stop being contradicted.
Leave-one-out for the knob: with any one cell dropped the setting is the strongest in at most 1 of 9 cells.
Baseline: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Machine: cloud box B3, 4 cores, Linux.
Walls (cpu_contention) are provisional.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import asyncio, importlib, json, multiprocessing as mp, sys, time, traceback
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime, timedelta
from pathlib import Path
from types import SimpleNamespace as N
sys.path[:0] = [".", "custom_components", "tests"]
import harness  # noqa: E402
import numpy as np  # noqa: E402
import golden  # noqa: E402
M = lambda n: importlib.import_module("custom_components.heatpump_optimizer." + n)
T, C, P = M("thermal_model"), M("const"), M("presets")
EN = "custom_components/heatpump_optimizer/translations/en.json"
PERTURB = "--perturb" in sys.argv
CELLS = [(p, w) for p in ("winter_typical", "winter_extreme", "winter_moderate", "shoulder", "flat") for w in ("winter_mild", "winter_cold")]
# COP at A7/W35, EN 14511, as the search results quote each maker's sheet or test report.
SHEETS = {"Bosch": 4.7, "Panasonic Aquarea": 4.74, "sheet on camdocs.camden.gov.uk": 4.82, "Stiebel Eltron WPL-A Premium": 5.42,
          "Bulex Genia Air Mono": 5.4, "Wolf a": 5.47, "Wolf b": 5.72, "Viessmann Vitocal 200-A (lowest of six)": 4.5, "KEYMARK example": 4.48}


def defaults_house():
    """The untouched defaults against the program's own building table."""
    loss = 0.55 * C.DEFAULT_HEATED_AREA / 1000 if PERTURB else T.ThermalParameters().heat_loss_coefficient
    table = {e: P.derive(P.BuildingPreset(era=e, lower_emitter="floor_heating" if "floor_heating" in P.EMITTERS else P.EMITTERS[0]))["house_heat_loss_coefficient"] for e in P.ERAS}
    worse = [e for e in ("1980_2005", "post_2005") if loss > table[e] * 1.05]
    return bool(worse), f"default {loss:.3f} kW/K on the default {C.DEFAULT_HEATED_AREA:.0f} m2; the building table gives {table}; leakier than {worse}"


def cop_sheet():
    m = T.ThermalModel(T.ThermalParameters(**({"cop_reference_temp": -7.0} if PERTURB else {})))
    p = m.params
    at = (p.cop_reference_temp, p.cop_flow_reference_temp)
    same = m._cop_law(7.0, None, 35.0) == p.cop_nominal
    out = {k: v for k, v in SHEETS.items() if not 3.0 <= v <= 4.0}
    return same and len(out) > len(SHEETS) / 2, f"the setting is the COP at {at[0]:.0f} C air / {at[1]:.0f} C water (model returns it there: {same}); {len(out)} of {len(SHEETS)} makers' A7/W35 figures lie outside 3 to 4: {min(SHEETS.values())} to {max(SHEETS.values())}"


def glazing():
    other = "0.6 is typical for modern triple glazing." in text()
    g = [float(np.sum(T.ThermalModel(T.ThermalParameters(solar_heat_gain_coefficient=k)).compute_solar_gain(500.0))) for k in (0.6, 0.3)]
    return other and abs(g[0] - g[1]) > 0.1, f"the settings page calls 0.6 typical of the same glazing; gain at 500 W/m2 {g[0]:.2f} kW against {g[1]:.2f} kW"


def _solve(price, weather, kw):
    b = golden.make(dhw=False, price_profile=price, weather_profile=weather, opt_overrides=kw)
    r = b["optimizer"].optimize(inputs=golden.solve_inputs(initial_state=b["state"], prices=b["prices"], outdoor_temps=b["outdoor"], wind_speeds=b["wind"],
        precipitation=b["rain"], solar_radiation=b["solar"], start_time=golden.START))
    return float(r.predicted_cost), float(np.mean(r.room_temp_trajectory)), float(np.sum(r.power_schedule)) * 0.25


def _grid(variants):
    jobs = [(p, w, kw) for p, w in CELLS for kw in variants]
    with ProcessPoolExecutor(4, mp_context=mp.get_context("fork")) as ex: got = list(ex.map(_solve, *zip(*jobs)))
    return [got[i * len(variants):(i + 1) * len(variants)] for i in range(len(CELLS))]


def knob():
    """Largest change of a day's cost and of the mean room temperature that one setting makes over its offered range."""
    sweep = {"comfort_weight": [{"comfort_weight": x} for x in (0.1, 5.0, 20.0)],
             "price_weight": [{"price_weight": x} for x in (0.1, 1.0, 10.0)],
             "comfort_temp_day+night": [{"comfort_temp_day": x, "comfort_temp_night": x - 1.5} for x in (18.0, 21.0, 23.0)]}
    flat = [kw for v in sweep.values() for kw in v]
    g = _grid(flat); res = {}
    for j, k in enumerate(sweep):
        a = np.array([row[3 * j:3 * j + 3] for row in g])
        res[k] = [np.ptp(a[:, :, 0], axis=1), np.ptp(a[:, :, 1], axis=1)]
    for k, v in res.items(): print(f"    {k}: cost spread per cell {np.round(v[0], 1).tolist()}, mean room spread {np.round(v[1], 2).tolist()}", flush=True)
    top = [sum(all(res["comfort_weight"][m][c] >= res[k][m][c] for k in res) and res["comfort_weight"][m][c] > 0 for c in range(len(CELLS))) for m in (0, 1)]
    med = {k: (round(float(np.median(v[0])), 1), round(float(np.median(v[1])), 2)) for k, v in res.items()}
    return max(top) < len(CELLS) / 2, f"swept over its offered range, this setting moves the day's cost most in {top[0]} of {len(CELLS)} price and weather cells and the mean room most in {top[1]}; median spread (cost, K): {med}"


def night():
    g = _grid([{"comfort_temp_day": 21.0, "comfort_temp_night": x} for x in (21.0, 20.0, 19.0)])
    s = [round(100 * (1 - r[2][0] / r[0][0]), 1) for r in g]
    return min(s) < 0 or float(np.median(s)) <= 0, f"cost saved by 19 C instead of 21 C at night, percent by cell (last two: flat price; 0.0 where the pump runs at full power all day): {s}"


def combi():
    """Hottest hot-water layer with a cycle due: two cold days, two mild days, and cold then mild."""
    base = dict(dhw_enabled=True, dhw_min_temp=45.0, dhw_setpoint=50.0, dhw_windows=[(6.0, 9.0), (17.0, 22.0)], dhw_daily_consumption=150.0, dhw_legionella_enabled=True,
                dhw_legionella_temp=60.0, mixing_valve_mode="smart_write", cop_flow_carnot=True, one_store=True, dhw_effectiveness=0.85, combi_potable_volume_l=40.0,
                buffer_tank_volume=270.0, dhw_tank_volume=270.0, max_electrical_power=3.0, heat_loss_coefficient=0.3)
    O = M("optimizer"); res = {}
    for name, air in {"cold": np.full(192, -22.0), "mild": np.full(192, 5.0), "cold then mild": np.r_[np.full(96, -22.0), np.full(96, 5.0)]}.items():
        prm = T.ThermalParameters(**base)
        st = T.ThermalState(room_temperature=20.0, slab_temperature=23.0, dhw_temperature=45.0, buffer_tank_temperature=40.0, outdoor_temperature=float(air[0]), dhw_hours_since_legionella=190.0)
        r = O.HeatPumpOptimizer(T.ThermalModel(prm), O.OptimizationConfig(horizon_hours=48.0)).optimize(inputs=golden.solve_inputs(initial_state=st, prices=np.full(192, 1.0),
            outdoor_temps=air, wind_speeds=np.zeros(192), precipitation=np.zeros(192), solar_radiation=np.zeros(192), start_time=golden.START))
        d = np.asarray(r.dhw_temp_trajectory); res[name] = (round(float(d[:97].max()), 1), round(float(d[97:].max()), 1), round(float(np.min(r.room_temp_trajectory)), 1))
    ok = res["cold"][0] < 59.5 <= res["mild"][0] and res["cold then mild"][1] >= 59.5
    return not ok, f"hottest water on day 1 / day 2 and coolest room, 60 C cycle due, 3 kW pump: {res}"


def _flat(arm):
    import homeassistant.util.dt as dt_mod
    import boost_drift_replay as B
    real = B.FakeEntry
    B.FakeEntry = lambda data: real(data={**data, "staleness_watchdog_enabled": arm != "dead, limit off"})
    st = B.start_state(); coord = st["coord"]; held = {}
    put = coord.hass.states.set
    def setter(eid, state, *a, **k):
        now = dt_mod.now()
        if eid == "sensor.indoor":
            if arm != "healthy" and now >= B.START + timedelta(days=3): state = held["s"]
            else: held["s"] = state
        return put(eid, state, *a, **k)
    coord.hass.states.set = setter
    out = []
    for i in range(6 * 48):
        B.cycle(st, i, "none")
        if i % 48 == 47: out.append(round(harness.learners_of(coord).house_heat_loss_scale, 3))
    L = harness.learners_of(coord); saved = json.loads(json.dumps(L.payload(), default=str))
    fresh = harness.learners_of(B.build_coord()); fresh.restore(saved)
    return arm, out, L.house_heat_loss_samples, round(fresh.house_heat_loss_scale, 3)


def flatline():
    with ProcessPoolExecutor(3, mp_context=mp.get_context("fork")) as ex: r = {a: v for a, *v in ex.map(_flat, ("healthy", "dead, limit off", "dead, limit on"))}
    off, on, ok = r["dead, limit off"], r["dead, limit on"], r["healthy"]
    moved = abs(off[0][-1] - ok[0][-1])
    return not (moved > 0.05 and off[2] == off[0][-1] and off[1] > on[1]), f"learned loss scale at each day's end (sensor dies after day 3), samples, scale after a restart: {r}"


def dead_battery():
    I = M("inputs"); now = datetime.fromisoformat("2026-01-15T12:00:00+00:00")
    hass = harness.FakeHass({"sensor.indoor": harness.FakeState("21.0", last_updated=now - timedelta(days=30), unit="°C")})
    r = {on: I.InputReader(hass, {"indoor_temp_entity": "sensor.indoor"}, enabled=on, now=lambda: now).read("indoor_temp_entity") for on in (False, True)}
    return not (r[False].ok and r[False].value == 21.0 and not r[True].ok), f"reading 30 days old: limit off ok={r[False].ok} value={r[False].value}; limit on problem={r[True].problem}"


def exchanger():
    d = []
    for kw in (1.0, 2.0, 3.0):
        m = T.ThermalModel(T.ThermalParameters(two_zone_enabled=False)); s = T.ThermalState(room_temperature=21.0, slab_temperature=22.0, outdoor_temperature=0.0)
        for _ in range(4 * 24 * 60): s = m.simulate_step(s, kw, 0.0, dt_hours=0.25)
        d.append(round(s.slab_temperature - s.room_temperature, 2))
    return not d[0] < d[1] < d[2], f"steady slab-to-room difference at 1 / 2 / 3 kW: {d} K"


def dwell():
    h = P._EMITTER_RESPONSE_HOURS
    r = P.response_hours(P.BuildingPreset(upper_emitter="radiators", lower_emitter="radiators"))
    return not 2.5 <= 1 / r <= 3.5, f"the program's own radiator response is {r} h, so 60 minutes is {1 / r:.1f} of them (floor: {max(h.values())} h)"


def insight():
    wear = {k: v for k, v in M("config_flow").__dict__.items() if k in ("CONF_WEAR_AUTOTUNE_ENABLED", "CONF_COMPRESSOR_REPLACEMENT_COST")}
    import boost_drift_replay as B
    def cost(**kw):
        real = B.FakeEntry; B.FakeEntry = lambda data: real(data={**data, **kw})
        try: return B.build_coord()._effective_cycling_cost()
        finally: B.FakeEntry = real
    r = {"none": cost(), "wear price only": cost(compressor_replacement_cost=50000.0), "tiles": cost(price_tiles_enabled=True),
         "autotune": cost(compressor_replacement_cost=50000.0, wear_autotune_enabled=True)}
    return not (r["autotune"] > r["none"] == r["wear price only"] == r["tiles"]), f"planned start cost by const.py's insight block (T6), one switch at a time: {r}"


def loop_warm():
    S = M("slab_seed"); sig = N(mode=N(dhw=False, space_heat=True), mode_observed=True, defrosting=None); d = []
    for read in (27.0, 32.0):  # the loop's own water, and the pump's 5 K warmer
        m = T.ThermalModel(T.ThermalParameters()); s = T.ThermalState(room_temperature=21.0, slab_temperature=25.0, outdoor_temperature=0.0)
        S.seed(m, s, read, sig); d.append(round(float(s.slab_temperature), 2))
    return not d[1] > d[0], f"slab the plan starts from with the loop reading 27 C: {d[0]} C, with water 5 K warmer: {d[1]} C"


def _burn(stop):
    while not stop.is_set(): sum(range(2000))


def cpu():
    import stress
    alone = float(np.median([stress.reference_solve()[0] for _ in range(7)])); stop = mp.Event()
    ps = [mp.Process(target=_burn, args=(stop,), daemon=True) for _ in range(12)]
    for p in ps: p.start()
    time.sleep(0.5); busy = float(np.median([stress.reference_solve()[0] for _ in range(7)])); stop.set()
    for p in ps: p.join()
    return busy < alone * 1.5, f"reference solve {alone:.0f} ms alone, {busy:.0f} ms beside twelve busy processes on four cores (provisional)"


def text():
    return json.dumps(json.loads(Path(EN).read_text(encoding="utf-8")), ensure_ascii=False)


CHECKS = {  # name: (sentence, symbol, check); "false" when the check says so
    "defaults_house": ("Default values work for a typical well-insulated Scandinavian house with slab floor heating.", "presets:derive", defaults_house),
    "cop_sheet": ("Check the data sheet; 3 to 4 is typical for air-to-water, 4 to 5 for ground source.", "thermal_model:ThermalModel._cop_law", cop_sheet),
    "glazing": ("Typical values: 0.3 (triple low-e) to 0.8 (single clear).", "thermal_model:ThermalModel.compute_solar_gain", glazing),
    "knob": ("The counterweight to the setting above, and the most effective knob you have.", "optimizer:HeatPumpOptimizer.optimize", knob),
    "night": ("Setting this a degree or two lower saves money and usually improves sleep.", "optimizer:HeatPumpOptimizer.optimize", night),
    "combi": ("In hard cold a tank that also heats the house can stay too cool", "optimizer:HeatPumpOptimizer.optimize", combi),
    "flatline": ("Left alone, the model learns from that flatline and the damage survives a restart.", "thermal_learning:ThermalLearning._async_learn_house", flatline),
    "dead_battery": ("A dead battery leaves a perfectly normal-looking value in place forever.", "inputs:InputReader.read", dead_battery),
    "exchanger": ("Larger heat flows need larger temperature differences across the heat exchangers.", "thermal_model:ThermalModel.simulate_step", exchanger),
    "dwell": ("60 minutes is about three response times of a radiator system", "presets:response_hours", dwell),
    "insight": ("This is the only insight feature that changes plans.", "coordinator:_effective_cycling_cost", insight),
    "loop_warm": ("Then the plan reads the loop as warmer than it is.", "slab_seed:seed", loop_warm),
    "cpu": ("Other heavy work on the same computer, or a slow memory card, can be the cause", "tests/stress:reference_solve", cpu),
}


def main():
    names = [a for a in sys.argv[1:] if a in CHECKS] or list(CHECKS)
    t0, c0, n, err, body = time.process_time(), time.thread_time(), 0, 0, text()
    for k in names:
        sentence, symbol, fn = CHECKS[k]
        try: bad, got = fn()
        except Exception as e:
            err += 1; print("ERROR", k, type(e).__name__, str(e)[:300], [(Path(x.filename).name, x.lineno) for x in traceback.extract_tb(e.__traceback__)][-3:], flush=True); continue
        stands = sentence in body; n += stands and bad
        print(f"{'FALSE' if stands and bad else 'ok   ' if stands else 'GONE '} en.json [{symbol}] \"{sentence[:90]}\" -- {got}", flush=True)
    cpu_s, thr = time.process_time() - t0, time.thread_time() - c0
    print(f"RESULT false_en_json={n} sentences\nRESULT errors={err} checks\nRESULT thread_factor={cpu_s / max(thr, 1e-9):.3f} ratio\nRESULT load1={os.getloadavg()[0]:.2f} load")
    print(f"RESULT swapins={next(int(l.split()[1]) for l in open('/proc/vmstat') if l.startswith('pswpin'))} pages")
    return 1 if err else 0


if __name__ == "__main__":
    sys.exit(main())
