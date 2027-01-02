"""A house run through the whole update cycle for some days, its sensors fed by a plant, and the heat the savings row books.

Run from the repository's root: PYTHONPATH=tests/hastub python3 cycle_loop.py SEASON PLANT SENSOR DAYS LEAD [key=value ...]
SEASON summer | winter (12 below) | mild (a winter day above zero) | shoulder.  SENSOR room | none (no room thermometer).  key=value: any setting of the entry.
PLANT  exact    the integration's own model, nothing else (the null control)
       windows  the same, but the room never above 24.5 degrees: windows are opened
       house    tests/house_plant.py, an independent house, up to 15 percent off the model in every part
       leaky / tight  the exact model with its heat loss 15 percent up / down
Every 30 minutes: sensors, prices and weather are set, one whole cycle runs, the plant draws what was commanded.
Beside it the same plant runs under a plain thermostat from the same start (the truth a saving is measured against), and
three ways to book the heat the house kept are compared with it:
  planned   what the row does today: the change the plan predicted for its own step
  measured  the change from one cycle's start state to the next one's
  idle      as planned, but while the thermostat buys no room heat only what the plan's own heating put in
"""
import asyncio, copy, logging, os, sys
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(v, "1")
sys.path[:0] = ["tests/hastub", "tests", "custom_components"]
from dataclasses import replace
from datetime import datetime, timedelta, timezone
import numpy as np
logging.disable(logging.CRITICAL)
import setup_outcomes as SO, house_plant as HP
from harness import FakeEntry, FakeHass, FakeState
from homeassistant.util import dt as dt_util
from profiles import house, prices, weather
from heatpump_optimizer import const as C, coordinator as cm, ledger as L, open_meteo, thermal_model as T
from heatpump_optimizer.optimizer import HeatPumpOptimizer
from heatpump_optimizer.valve_store import SecondSource

FED, LOG = [], []

SEASON, PLANT, SENSOR, DAYS, LEAD = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5])
EXTRA = {}
for a in sys.argv[6:]:
    k, v = a.split("=", 1)
    EXTRA[k] = {"true": True, "false": False}[v.lower()] if v.lower() in ("true", "false") else (float(v) if v.replace(".", "", 1).isdigit() else v)
CLIMATE, PRICE, START = {
    "summer": ("summer_warm", "summer_typical", datetime(2026, 7, 6, tzinfo=timezone.utc)),
    "winter": ("winter_cold", "winter_typical", datetime(2026, 1, 12, tzinfo=timezone.utc)),
    "mild": ("winter_mild", "winter_typical", datetime(2026, 1, 12, tzinfo=timezone.utc)),
    "shoulder": ("shoulder", "shoulder", datetime(2026, 4, 13, tzinfo=timezone.utc)),
}[SEASON]
CAP = 24.5
day0 = START.replace(tzinfo=None)
OUT, _w, _r, SUN = (np.asarray(x, float) for x in weather(CLIMATE, day0))
PX = np.asarray(prices(PRICE, day0), float)
two = bool(EXTRA.pop("two_zone", False))
GAS, UNREAD = EXTRA.pop("gas", 0.0), int(EXTRA.pop("unread", 0))  # gas=PRICE: a boiler in series on the valve; unread=N: its entity unavailable the first N half hours of a day
if GAS:
    EXTRA.update({C.CONF_HYBRID_SOURCE_ENABLED: True, C.CONF_HYBRID_SOURCE_COST: GAS, C.CONF_HYBRID_SOURCE_CAPACITY_KW: 8.0})
    if UNREAD:
        EXTRA[C.CONF_HYBRID_SOURCE_AVAILABILITY_ENTITY] = "binary_sensor.gas"
cfg = house(two_zone=two, dhw=True, **{C.CONF_WINDOW_AREA: C.DEFAULT_WINDOW_AREA, **EXTRA})
cfg.update({"tibber_token": "x", C.CONF_WEATHER_ENTITY: "weather.home", C.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
            C.CONF_DHW_TEMP_ENTITY: "sensor.tank", C.CONF_POWER_ENTITY: "sensor.power", C.CONF_BUFFER_TANK_TEMP_ENTITY: "sensor.buffer"})
if SENSOR in ("room",):
    cfg[C.CONF_INDOOR_TEMP_ENTITY] = "sensor.room"
    if two:
        cfg[C.CONF_LOWER_FLOOR_TEMP_ENTITY] = "sensor.lower"


TRACKS = (("room", "room_temperature"), ("slab", "slab_temperature"), ("upper", "upper_floor_temperature"), ("lower", "lower_floor_temperature"),
          ("dhw", "dhw_temperature"), ("buffer", "buffer_tank_temperature"))


def at(series, when):
    return float(series[int((when.hour + when.minute / 60.0) * 4) % 96])


def feeds(hass, now):
    hour = now.replace(minute=0, second=0, microsecond=0) - timedelta(hours=3)
    rows = [{"datetime": (t := hour + timedelta(hours=i)).isoformat(), "temperature": at(OUT, t), "wind_speed": 2.0, "precipitation": 0.0,
             "humidity": 70.0, "solar_irradiance": at(SUN, t)} for i in range(60)]

    async def forecast(call):
        return {"weather.home": {"forecast": rows}}
    hass.services.async_register("weather", "get_forecasts", forecast)
    hass.states.set("weather.home", FakeState("sunny", attributes={"temperature": at(OUT, now), "temperature_unit": "°C", "wind_speed": 2.0, "wind_speed_unit": "m/s"}))
    base = now.replace(minute=0, second=0, microsecond=0) - timedelta(hours=6)  # where the helper lays the first value
    return SO._FakeHttpSession(SO._tibber_payload(PX, now), *SO._open_meteo_payloads(np.roll(SUN[:96], -4 * base.hour), now, include_solar=True))


class Model:
    """The integration's own model as the house; its heat loss scaled, and windows opened above CAP."""
    def __init__(self, p, loss=1.0, cap=None):
        self.p = replace(p, heat_loss_coefficient=p.heat_loss_coefficient * loss, upper_floor_heat_loss=p.upper_floor_heat_loss * loss,
                         lower_floor_heat_loss=p.lower_floor_heat_loss * loss)
        self.m, self.cap = T.ThermalModel(self.p), cap
        self.s = T.ThermalState(room_temperature=21.0, slab_temperature=22.0, upper_floor_temperature=21.0, lower_floor_temperature=21.0,
                                dhw_temperature=52.0, dhw_hours_since_legionella=20.0, buffer_tank_temperature=35.0)

    def run(self, kw, water, now):
        for q in range(2):
            t = now + timedelta(minutes=15 * q)
            w = T.WeatherSeries(outdoor_temps=np.array([at(OUT, t)]), wind_speeds=np.array([2.0]), precipitation=np.array([0.0]), solar_radiation=np.array([at(SUN, t)]),
                                **({"second_source": SecondSource(capacity_kw=np.full(1, 8.0), design_spread_k=5.0)} if GAS and kw >= 0 else {}))
            got = self.m.simulate_trajectory_with_dhw(initial_state=self.s, space_power_schedule=np.array([kw]), dhw_power_schedule=np.array([water]),
                                                      weather=w, step_hours=np.array([t.hour + t.minute / 60.0]), dt_hours=0.25)
            if GAS:
                FED.append(float(np.sum(got[-2])) * 0.25 if got[-2] is not None else 0.0)
            self.s = self.opened(replace(self.s, **{f: float(getattr(got, x)[-1]) for x, f in TRACKS if getattr(got, x) is not None}))

    def opened(self, s):
        return s if self.cap is None else replace(s, **{f: min(getattr(s, f), self.cap) for f in ("room_temperature", "upper_floor_temperature", "lower_floor_temperature")})

    def state(self, now):
        return self.s


class Other:
    """tests/house_plant.py's house, which shares no equation with the model."""
    def __init__(self, p):
        self.h = HP.House(cfg, p, 1, 38.0 if SEASON in ("winter", "mild") else 24.0)

    def run(self, kw, water, now):
        for mn in range(30):
            t = now + timedelta(minutes=mn)
            self.h.minute(kw, water, 0.0, at(OUT, t), at(SUN, t), t.hour + t.minute / 60.0, 21.0)

    def state(self, now):
        return HP.measured(self.h, at(OUT, now))


def listened():
    """The product's own step, heard: each settled interval's thermostat room kW and heat, kWh."""
    own = cm.saving_house.settled

    def settled(house, opt, pending, closing, hours, *more):
        got = own(house, opt, pending, closing, hours, *more)
        if got.get("reference_house"):
            LOG.append((got["baseline_kw"] - float(pending.get("reference_dhw_kw") or 0.0), got["stored_kw_th"] * hours))
        return got
    cm.saving_house.settled = settled


async def main():
    if hasattr(cm, "saving_house"):
        listened()
    dt_util.freeze(START)
    hass = FakeHass()
    session = {"s": feeds(hass, START)}
    cm.async_get_clientsession = lambda _h, verify_ssl=True: session["s"]
    open_meteo.async_get_clientsession = lambda _h, verify_ssl=True: session["s"]
    cm._run_in_process = lambda fn, args, cancelled=None: fn(*args)
    hass.states.set("sensor.room", FakeState("21.0", unit="°C"))
    coord = cm.HeatPumpOptimizerCoordinator(hass, FakeEntry(data=dict(cfg)))
    await asyncio.gather(*getattr(hass, "_tasks", []))
    p = coord._thermal_params
    plant = Other(p) if PLANT in ("house",) else Model(p, {"leaky": 1.15, "tight": 1 / 1.15}.get(PLANT, 1.0), CAP if PLANT in ("windows",) else None)
    if isinstance(plant, Model):  # both houses start where a thermostat has held this one for three days
        held = HeatPumpOptimizer(T.ThermalModel(plant.p), coord._opt_config)
        for q in range(3 * 96):
            t = START + timedelta(minutes=15 * q)
            w1 = T.WeatherSeries(outdoor_temps=np.array([at(OUT, t)]), wind_speeds=np.array([2.0]), precipitation=np.array([0.0]), solar_radiation=np.array([at(SUN, t)]))
            end = held._compute_baseline_power(w1, plant.s, 0.25, start=plant.s)[1]
            plant.s = plant.opened(replace(end, dhw_temperature=plant.s.dhw_temperature))
    twins = [copy.deepcopy(plant)]
    seen = []
    orig = HeatPumpOptimizer.optimize

    def watch(self, *, inputs):
        r = orig(self, inputs=inputs)
        seen.append((float(self._stored_thermal_energy(inputs.state)), inputs.state, self, r))
        return r
    HeatPumpOptimizer.optimize = watch
    bases, base0 = [], HeatPumpOptimizer._compute_baseline_power

    def base(self, weather, initial_state, dt, comfort_targets=None, start=None, **more):
        got = base0(self, weather, initial_state, dt, comfort_targets, start=start, **more)
        bases.append((got[0], weather, comfort_targets))
        return got
    HeatPumpOptimizer._compute_baseline_power = base
    thermo, err = {"s": None, "opt": None}, {"base": 0.0, "true_kwh": 0.0, "base_kwh": 0.0, "planned": 0.0, "measured": 0.0, "idle": 0.0}
    fed = {"sun": 0.0, "out": 0.0, "true": []}
    month, kw, water, rooms, bought = f"{START:%Y-%m}", 0.0, 0.0, [], [0.0, 0.0]
    mark, first, truth, missing = None, None, None, 0
    for k in range(DAYS * 48 + 1):
        now = START + timedelta(minutes=30 * k)
        dt_util.freeze(now)
        session["s"] = feeds(hass, now)
        s = plant.state(now)
        for e, v, u in (("sensor.room", s.upper_floor_temperature if two else s.room_temperature, "°C"), ("sensor.lower", s.lower_floor_temperature, "°C"),
                        ("sensor.outdoor", at(OUT, now), "°C"), ("sensor.tank", s.dhw_temperature, "°C"), ("sensor.buffer", s.buffer_tank_temperature, "°C"),
                        ("sensor.power", kw + water, "kW")):
            hass.states.set(e, FakeState(f"{v:.3f}", unit=u))
        if UNREAD:
            hass.states.set("binary_sensor.gas", FakeState("unavailable" if k % 48 < UNREAD else "on"))
        n, nb = len(seen), len(bases)
        await coord._async_update_data()
        for _ in range(5):
            await asyncio.sleep(0)
        missing += len(seen) <= n
        line = {x: dict(coord._ledger.line(month, x)) for x in ("savings_stored", "savings_baseline", "savings_actual", "savings_comfort")}
        if k >= LEAD * 48 and mark is None:
            mark, first, truth = line, seen[-1][0], float(seen[-1][2]._stored_thermal_energy(s))
            ref0 = float(seen[-1][2]._stored_thermal_energy(thermo["s"])) if thermo["s"] is not None else truth
        act = coord._current_action
        kw, water = float(act.get("power") or 0.0), float(act.get("dhw_power") or 0.0)
        if k < DAYS * 48:
            if mark is not None:
                rooms.append(s.room_temperature)
                bought[0] += kw * 0.5
                bought[1] += water * 0.5
            plant.run(kw, water, now)
            if k % 24 in (23,):
                print(f"   .. {now:%d %H:%M}", {x: round(v, 2) for x, v in err.items()}, file=sys.stderr, flush=True)
            opt, start = seen[-1][2], seen[-1][1]
            power, w0, targets = bases[nb] if len(bases) > nb else bases[-1]
            booked_kw = float(power[0])
            if thermo["s"] is None:
                thermo["s"] = s
                thermo["opt"] = copy.copy(opt)
                thermo["opt"].model = T.ThermalModel(getattr(plant, "p", p))
            true_kw = 0.0
            if PLANT in ("house",):  # an independent twin, run by a plain thermostat that reads its rooms
                twin = thermo.setdefault("twin", None) or twins[0]
                was = twin.state(now)
                w1 = T.WeatherSeries(outdoor_temps=np.full(2, at(OUT, now)), wind_speeds=np.full(2, 2.0), precipitation=np.zeros(2), solar_radiation=np.full(2, at(SUN, now)))
                pw, _end = base0(opt, w1, was, 0.25, None if targets is None else np.asarray(targets)[:2], start=was)
                true_kw = float(np.mean(pw))
                twin.run(true_kw, 0.0, now)
                thermo["s"] = twin.state(now + timedelta(minutes=30))
            for q in range(0 if PLANT in ("house",) else 2):
                t = now + timedelta(minutes=15 * q)
                w1 = T.WeatherSeries(outdoor_temps=np.array([at(OUT, t)]), wind_speeds=np.array([2.0]), precipitation=np.array([0.0]), solar_radiation=np.array([at(SUN, t)]))
                pw, end = base0(thermo["opt"], w1, thermo["s"], 0.25, None if targets is None else np.asarray(targets)[q:q + 1], start=thermo["s"])
                true_kw += float(pw[0]) / 2
                thermo["s"] = plant.opened(end) if isinstance(plant, Model) else end
            fed["true"].append(true_kw)
            fed["sun"] = max(fed["sun"], abs(float(np.asarray(w0.solar_radiation, float)[0]) - at(SUN, now)))
            fed["out"] = max(fed["out"], abs(float(np.asarray(w0.outdoor_temps, float)[0]) - at(OUT, now)))
            if mark is not None:
                price = at(PX, now)
                err["base"] += (booked_kw - true_kw) * 0.5 * price
                err["base_kwh"] += booked_kw * 0.5
                err["true_kwh"] += true_kw * 0.5
                planned = float(act.get("stored_kw_th") or 0.0) * 0.5
                one = {f: float(np.asarray(getattr(w0, f), dtype=float)[0]) for f in ("outdoor_temps", "wind_speeds", "precipitation", "solar_radiation")}
                off = opt.model.simulate_step(start, 0.0, one["outdoor_temps"], one["wind_speeds"], one["precipitation"], one["solar_radiation"], 0.25)
                drift = (float(opt._stored_thermal_energy(off)) - float(opt._stored_thermal_energy(start))) * 2
                err["planned"] += planned
                err["idle"] += planned - drift if booked_kw <= 1e-6 else planned
    HeatPumpOptimizer.optimize = orig
    n = DAYS - LEAD
    booked = line["savings_stored"]["kwh"] - mark["savings_stored"]["kwh"]
    held = seen[-1][0] - first
    real = float(seen[-1][2]._stored_thermal_energy(plant.state(now))) - truth
    later = (START.replace(day=1) + timedelta(days=62)).replace(day=1)
    row = L.build_savings_row(coord._ledger, month, later)
    cop = coord._ledger.meta_mean(month, L.STEADY_COP_META) or 1.0
    act = {x: line["savings_actual"][x] - mark["savings_actual"][x] for x in ("kwh", "sek")}
    price = act["sek"] / act["kwh"] if act["kwh"] else 0.0
    kept = real - (float(seen[-1][2]._stored_thermal_energy(thermo["s"])) - ref0)  # the house's gain beyond the thermostat house's
    err["measured"] = held
    print(f"{SEASON} {PLANT} {SENSOR}{' two floors' if two else ''} {EXTRA or ''}: {n} days, room {min(rooms):.1f}..{max(rooms):.1f}, room heat bought {bought[0] / n:.1f} kWh/day, hot water {bought[1] / n:.1f}; cycles without a plan {missing}")
    print(f"   booked as heat kept {booked:+.1f} kWh; the integration's own start states rose {held:+.1f}; the plant {real:+.1f}   ({(booked - held) / n:+.1f} kWh a day never kept)")
    print(f"   the plan's weather beside the house's, largest gap in a step: sun {fed['sun']:.0f} W/m2, outdoors {fed['out']:.1f} K")
    print(f"   the thermostat's room heat: booked {err['base_kwh'] / n:.2f} kWh/day, a real one in this house {err['true_kwh'] / n:.2f}; error of the thermostat's bill {err['base'] / n:+.2f} a day")
    print(f"   paid {act['sek'] / n:.2f} a day at {price:.2f} per kWh, COP {cop:.2f}; kept beyond the thermostat house {kept:+.1f} kWh")
    for way in ("planned", "measured", "idle"):
        wrong = err["base"] + (err[way] - kept) / cop * price
        print(f"   {way:9s} books {err[way]:+7.1f} kWh: saving wrong by {wrong / n:+.2f} a day, {30 * wrong / n:+.0f} a month")
    print(f"   whole row: paid {row['actual_sek']:.2f}, saving {row['savings_sek']}, of it heat left in the house {row['stored_heat_sek']:.2f}, comfort {row['comfort_sek']:.2f}", flush=True)
    if "less_energy_sek" in row:
        print("   parts:", {k: row[k] for k in ("stored_heat_sek", "cheaper_hours_sek", "cooler_rooms_sek", "less_energy_sek")},
              "with the heat really kept:", {"stored_heat_sek": round(held / cop * price, 2)})
    log = LOG
    if log:  # the prototype: what it booked, beside the thermostat's own house (LEAD 0)
        room = sum(kw * 0.5 * at(PX, START + timedelta(minutes=30 * i)) for i, (kw, _s) in enumerate(log[:DAYS * 48]))
        true = sum(kw * 0.5 * at(PX, START + timedelta(minutes=30 * i)) for i, kw in enumerate(fed["true"][:DAYS * 48]))
        stored = sum(x for _kw, x in log[:DAYS * 48])
        off = room - true + (stored - kept) / cop * price
        print(f"   CARRIED: thermostat's room bill {room:.2f}, really {true:.2f}; heat beyond the thermostat's booked {stored:+.1f} kWh, really {kept:+.1f}; stated {row['savings_sek']}, truth {(row['savings_sek'] or 0.0) - off:.2f}, off {off:+.2f} = {off / DAYS:+.2f} a day")
        fuel = coord._ledger.line(month, L.FUEL_LINE_PREFIX + "hybrid")
        print(f"   gas booked {fuel['kwh']:.1f} kWh, burnt {sum(FED):.1f}; hours without a reading {(coord._ledger.months[month]['meta'].get('hybrid' + L.UNPRICED_META_SUFFIX) or {}).get('sum', 0.0)}; taught {coord._ledger.reference_house.get('taught')}")
    learned = coord._thermal_params
    print(f"   model at the end: loss {learned.heat_loss_coefficient:.4f} (start {p.heat_loss_coefficient:.4f}), window area {learned.window_area:.2f} (start {p.window_area:.2f})", flush=True)
    dt_util.freeze(None)


asyncio.run(main())
