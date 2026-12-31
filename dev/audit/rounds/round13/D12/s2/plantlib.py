"""Shared builder for the D12-s2 harnesses: one house, any subset of the config axes, driven through the
real async_setup_entry and one solving refresh. Not a harness itself (prints nothing).
The HTTP double answers the two network sources (Tibber GraphQL, Open-Meteo) at the session seam, so every
production line past async_get_clientsession runs."""
import os
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_k, "1")
import asyncio, itertools, logging, math, sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
ROOT = Path.cwd()
for p in (str(ROOT/"tests"), str(ROOT/"custom_components")):
    if p not in sys.path: sys.path.insert(0, p)
import harness
from harness import FakeEntry, FakeHass, FakeState, ha_setup_entry
import heatpump_optimizer as integration
from heatpump_optimizer import const, coordinator as cmod, open_meteo as ommod
from homeassistant.util import dt as dt_util
import profiles

START = datetime(2026, 1, 15, 0, 0, tzinfo=timezone.utc)
C = lambda name: getattr(const, name)
T_FROM_C = {"°C": lambda c: c, "C": lambda c: c, "degC": lambda c: c, "K": lambda c: c+273.15,
            "°F": lambda c: c*9/5+32, "F": lambda c: c*9/5+32, "degF": lambda c: c*9/5+32}
# entity key -> (domain, kind, value in base unit)
E = {
 "CONF_INDOOR_TEMP_ENTITY": ("sensor","t",21.0), "CONF_OUTDOOR_TEMP_ENTITY": ("sensor","t",-4.0),
 "CONF_LOWER_FLOOR_TEMP_ENTITY": ("sensor","t",20.5), "CONF_FLOOR_RETURN_TEMP_ENTITY": ("sensor","t",27.0),
 "CONF_DHW_TEMP_ENTITY": ("sensor","t",49.0), "CONF_BUFFER_TANK_TEMP_ENTITY": ("sensor","t",38.0),
 "CONF_DHW_INLET_ENTITY": ("sensor","t",8.0), "CONF_BUFFER_ROOM_TEMP_ENTITY": ("sensor","t",18.0),
 "CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY": ("sensor","t",38.0), "CONF_HEAT_PUMP_RETURN_TEMP_ENTITY": ("sensor","t",32.0),
 "CONF_VALVE_OUTLET_TEMP_ENTITY": ("sensor","t",34.0), "CONF_WOOD_TANK_TOP_ENTITY": ("sensor","t",55.0),
 "CONF_WOOD_TANK_BOTTOM_ENTITY": ("sensor","t",40.0), "CONF_MIXING_VALVE_TARGET_ENTITY": ("sensor","t",21.0),
 "CONF_HOUSE_SUPPLY_TEMP_ENTITY": ("sensor","t",34.0), "CONF_HOUSE_RETURN_TEMP_ENTITY": ("sensor","t",29.0),
 "CONF_SPACE_SETPOINT_LOW_LIMIT_ENTITY": ("sensor","t",18.0), "CONF_SPACE_SETPOINT_HIGH_LIMIT_ENTITY": ("sensor","t",24.0),
 "CONF_ROOM_SOURCE_A_SURFACE_ENTITY": ("sensor","t",30.0), "CONF_ROOM_SOURCE_B_SURFACE_ENTITY": ("sensor","t",30.0),
 "CONF_POWER_ENTITY": ("sensor","p",1.4), "CONF_HOUSE_POWER_ENTITY": ("sensor","p",2.4),
 "CONF_PV_PRODUCTION_ENTITY": ("sensor","p",0.0), "CONF_THERMAL_POWER_ENTITY": ("sensor","p",4.5),
 "CONF_ROOM_SOURCE_A_POWER_ENTITY": ("sensor","p",0.0), "CONF_ROOM_SOURCE_B_POWER_ENTITY": ("sensor","p",0.0),
 "CONF_ENERGY_ENTITY": ("sensor","e",5000.0), "CONF_HEAT_ENERGY_ENTITY": ("sensor","e",16000.0),
 "CONF_FLOW_METER_ENTITY": ("sensor","f",0.18), "CONF_HOUSE_FLOW_METER_ENTITY": ("sensor","f",0.2),
 "CONF_SOLAR_RADIATION_ENTITY": ("sensor","W/m²",0.0), "CONF_INDOOR_HUMIDITY_ENTITY": ("sensor","%",40.0),
 "CONF_COP_ENTITY": ("sensor","",3.2), "CONF_COMPRESSOR_FREQ_ENTITY": ("number","Hz",45.0),
 "CONF_PRICE_ENTITY": ("sensor","price",1.0), "CONF_GRID_FEE_ENTITY": ("sensor","SEK/kWh",0.3),
 "CONF_PV_EXPORT_PRICE_ENTITY": ("sensor","SEK/kWh",0.4), "CONF_HYBRID_SOURCE_COST_ENTITY": ("sensor","SEK/kWh",0.9),
 "CONF_PV_FORECAST_ENTITIES": ("sensor","pvf",0.0), "CONF_SCENARIO_ENTITY": ("sensor","",0.0),
 "CONF_HEAT_PUMP_MODE_ENTITY": ("select","s","heating"), "CONF_HEAT_PUMP_DUTY_ENTITY": ("sensor","s","heating"),
 "CONF_SPACE_SETPOINT_ENTITY": ("number","sp",21.0), "CONF_DHW_SETPOINT_ENTITY": ("number","sp",50.0),
 "CONF_SPACE_HYSTERESIS_ENTITY": ("number","K",2.0), "CONF_DHW_HYSTERESIS_ENTITY": ("number","K",5.0),
 "CONF_HEAT_CURVE_DISPLACE_ENTITY": ("number","sp",0.0), "CONF_MIXING_VALVE_WRITE_ENTITY": ("number","sp",21.0),
 "CONF_HEAT_PUMP_SWITCH_ENTITY": ("switch","s","on"), "CONF_VVC_PUMP_ENTITY": ("switch","s","off"),
 "CONF_SPACE_PUMP_ENTITY": ("switch","s","on"), "CONF_DHW_DISINFECTION_SWITCH_ENTITY": ("switch","s","off"),
 "CONF_UPPER_FAN_ENTITY": ("switch","s","off"), "CONF_LOWER_FAN_ENTITY": ("switch","s","off"),
 "CONF_HEAT_PUMP_ONLINE_ENTITY": ("binary_sensor","s","on"), "CONF_AWAY_PRESENCE_ENTITY": ("person","s","home"),
 "CONF_HOLIDAY_CALENDAR_ENTITY": ("calendar","s","off"),
 "CONF_HYBRID_SOURCE_AVAILABILITY_ENTITY": ("binary_sensor","s","on"),
}
for _n in ("CONF_HEAT_PUMP_DEFROST_ENTITY","CONF_HEAT_PUMP_FAULT_ENTITY","CONF_HEAT_PUMP_BACKUP_HEATER_ENTITY",
           "CONF_HEAT_PUMP_DHW_BOOSTER_ENTITY","CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY","CONF_EXTERNAL_HEAT_ENTITY",
           "CONF_ROOM_SOURCE_A_FLAG_ENTITY","CONF_ROOM_SOURCE_B_FLAG_ENTITY"):
    E[_n] = ("binary_sensor","s","off")

def eid(name): return f"{E[name][0]}.{C(name).removesuffix('_entity').removesuffix('_entities')}"

def price_series(shape):
    """[(start, value)] hourly from the profile's own day list, repeated per day."""
    out = []
    for i in range(2):
        day = profiles.prices(shape, (START+timedelta(days=i)).replace(tzinfo=None))
        for h in range(24): out.append((START+timedelta(days=i, hours=h), float(day[4*h])))
    return out

HOLD_VALUES = None
class Resp:
    def __init__(self, status, payload): self.status, self._p = status, payload
    async def json(self, content_type=None): return self._p
    async def text(self): return str(self._p)
    async def __aenter__(self): return self
    async def __aexit__(self, *a): return False

class Session:
    """fault: None, 'http500', 'http401', 'raise', 'errors', 'empty', 'hourly_only'."""
    def __init__(self, shape="winter_typical", tibber_fault=None, om_fault=None, ghi=300.0, homes=None, gfun=None):
        self.homes, self.gfun = homes, gfun
        self.shape, self.tf, self.of, self.ghi, self.posts, self.gets = shape, tibber_fault, om_fault, ghi, [], []
    def post(self, url, data=None, headers=None, timeout=None, **k):
        self.posts.append((url, data, dict(headers or {})))
        q = "QUARTER" in str(data)
        if self.tf == "raise": raise OSError("connect failed")
        if self.tf and self.tf.startswith("http"): return Resp(int(self.tf[4:]), {})
        if self.tf == "errors" or (self.tf == "hourly_only" and q): return Resp(200, {"errors":[{"message":"x"}]})
        if self.tf == "empty": return Resp(200, {"data":{"viewer":{"homes":[]}}})
        ser = price_series(self.shape)
        n = 4 if q else 1
        r = lambda s: [{"total": v, "startsAt": (t+timedelta(minutes=15*j)).isoformat(), "level":"NORMAL"} for t, v in s for j in range(n)]
        live = {"currentSubscription":{"priceInfo":{"current": r(ser[:1])[0], "today": r(ser[:24]), "tomorrow": r(ser[24:])}}}
        homes = [live if h == "live" else {"currentSubscription": None} for h in (self.homes or ["live"])]
        return Resp(200, {"data":{"viewer":{"homes":homes}}})
    def get(self, url, params=None, timeout=None, **k):
        self.gets.append((url, dict(params or {})))
        if self.of == "raise": raise OSError("connect failed")
        if self.of and self.of.startswith("http"): return Resp(int(self.of[4:]), {})
        if self.of == "errors": return Resp(200, {"error": True, "reason": "x"})
        sun = self.gfun or (lambda t: max(0.0, self.ghi*math.sin(math.pi*((t.hour+t.minute/60)-8)/8)) if 8 <= t.hour < 16 else 0.0)
        H = [START+timedelta(hours=i) for i in range(72)]; Q = [START+timedelta(minutes=15*i) for i in range(288)]
        f = lambda t: t.strftime("%Y-%m-%dT%H:%M")
        if "satellite" in url:
            P = [START-timedelta(hours=24-i) for i in range(24)]
            return Resp(200, {"hourly":{"time":[f(t) for t in P],"shortwave_radiation":[sun(t) for t in P]}})
        return Resp(200, {"minutely_15":{"time":[f(t) for t in Q],"shortwave_radiation":[sun(t) for t in Q]},
            "hourly":{"time":[f(t) for t in H],"shortwave_radiation":[sun(t) for t in H],
                      "relative_humidity_2m":[80.0]*72,"snowfall":[0.0]*72}})

UNITS = dict(temperature_unit="°C", power_unit="kW", flow_unit="kg/s", energy_unit="kWh")

def state_for(name, units, shape, dead=False, value=None):
    dom, kind, v = E[name]; v = v if value is None else value; u = {**UNITS, **units}; lu = dt_util.utcnow()
    if dead: return FakeState("unavailable", last_updated=lu)
    if kind == "s": return FakeState(v, last_updated=lu, attributes={"options":["heating","dhw","off"]})
    if kind == "t": return FakeState(repr(round(T_FROM_C[u["temperature_unit"]](v), 6)), unit=u["temperature_unit"], last_updated=lu, attributes={"device_class":"temperature"})
    if kind == "sp": return FakeState(str(v), unit="°C", last_updated=lu, attributes={"min":-10,"max":65,"step":0.5})
    if kind == "p": return FakeState(repr(v/const.POWER_UNIT_TO_KW[u["power_unit"]]), unit=u["power_unit"], last_updated=lu, attributes={"device_class":"power"})
    if kind == "e": return FakeState(repr(v/const.ENERGY_UNIT_TO_KWH[u["energy_unit"]]), unit=u["energy_unit"], last_updated=lu, attributes={"device_class":"energy","state_class":"total_increasing"})
    if kind == "f": return FakeState(repr(v/const.FLOW_UNIT_TO_KG_S[u["flow_unit"]]), unit=u["flow_unit"], last_updated=lu, attributes={"device_class":"volume_flow_rate"})
    if kind == "price":
        ser = price_series(shape); r = lambda s: [{"start":t.isoformat(),"end":(t+timedelta(hours=1)).isoformat(),"value":x} for t, x in s]
        return FakeState(str(ser[0][1]), unit="SEK/kWh", last_updated=lu, attributes={"raw_today":r(ser[:24]),"raw_tomorrow":r(ser[24:])})
    if kind == "pvf":
        return FakeState("0", last_updated=lu, attributes={"detailedForecast":[{"period_start":(START+timedelta(minutes=30*i)).isoformat(),"pv_estimate":max(0.0,3*math.sin(math.pi*(i%48-16)/16)) if 16<=i%48<=32 else 0.0} for i in range(96)]})
    return FakeState(str(v), unit=kind or None, last_updated=lu)

def make_hass(config, names, *, units={}, shape="winter_typical", climate="winter_cold", language="en", dead=(), extra_states=None):
    hass = FakeHass()
    for n in names: hass.states.set(eid(n), state_for(n, units, shape, dead=n in dead))
    for k, v in (extra_states or {}).items(): hass.states.set(k, v)
    hass.config.language = language
    hass.fired = []; hass.bus.async_fire = lambda event, data=None, *a, **k: hass.fired.append((event, data))
    hass.config.latitude, hass.config.longitude = 59.3, 18.1
    hass.states.set("weather.home", FakeState("cloudy", last_updated=dt_util.utcnow(), attributes={"temperature":-4.0,"temperature_unit":"°C","wind_speed_unit":"m/s","precipitation_unit":"mm"}))
    fc = []
    for i in range(2):
        t, w, r, g = profiles.weather(climate, (START+timedelta(days=i)).replace(tzinfo=None))
        for h in range(24):
            fc.append({"datetime":(START+timedelta(days=i, hours=h)).isoformat(),"temperature":float(t[4*h]),"wind_speed":float(w[4*h]),
                       "precipitation":float(r[4*h]),"humidity":80.0,"solar_irradiance":float(g[4*h])})
    if "CONF_OUTDOOR_TEMP_ENTITY" in names and "CONF_OUTDOOR_TEMP_ENTITY" not in dead:
        hass.states.set(eid("CONF_OUTDOOR_TEMP_ENTITY"), state_for("CONF_OUTDOOR_TEMP_ENTITY", units, shape, value=fc[6]["temperature"]))
    async def forecasts(call): return {"weather.home":{"forecast":[dict(r) for r in fc]}}
    hass.services.async_register("weather","get_forecasts",forecasts)
    return hass

_IDS = itertools.count(1)
LOG_LEVEL = logging.WARNING
class Capture(logging.Handler):
    def __init__(self): super().__init__(LOG_LEVEL); self.rows = []
    def emit(self, r): self.rows.append((r.levelname, r.name.rsplit(".",1)[-1], r.getMessage()[:300], bool(r.exc_info)))

PLATFORMS = ("sensor","binary_sensor","climate","switch","number","button","select","datetime","time","text")

async def _drive(hass, entry, mode=None, steps=0, tick=None):
    out = {"stage":"setup"}
    ok = await ha_setup_entry(integration, hass, entry)
    c = entry.runtime_data; out.update(ok=ok, light=c.data, coord=c, stage="refresh")
    if mode: await c.async_set_mode(mode, refresh=False)
    await c.async_refresh()
    for k in range(steps):
        dt_util.freeze(START + timedelta(hours=6, minutes=30*(k+1)))
        if tick: tick(hass, k+1)
        await c.async_refresh()
    out.update(success=c.last_update_success, error=c.last_exception if hasattr(c,"last_exception") else None, data=c.data,
               result=c._optimization_result, stage="entities")
    ents, bad, values = 0, [], {}
    import importlib
    for pf in PLATFORMS:
        try: m = importlib.import_module(f"heatpump_optimizer.{pf}")
        except ModuleNotFoundError: continue
        added = []
        await m.async_setup_entry(hass, entry, lambda es, *a, **k: added.extend(es))
        for e in added:
            ents += 1
            e.hass = hass
            for prop in ("available","native_value","is_on","current_option","extra_state_attributes","current_temperature","target_temperature","hvac_mode"):
                if not hasattr(type(e), prop): continue
                try: values[f"{pf}.{type(e).__name__}.{getattr(e, '_attr_translation_key', '')}.{prop}"] = getattr(e, prop)
                except Exception as err: bad.append((pf, type(e).__name__, prop, repr(err)[:160]))
    out.update(entities=ents, entity_errors=bad, values=values, stage="done")
    return out

def run(config, names, *, session=None, options=None, mode=None, steps=0, tick=None, hold_mapped=False, on_entry=None, **kw):
    """One install, set up and solved once. Returns a dict; an exception is returned under 'exc', never raised."""
    dt_util.DEFAULT_TIME_ZONE = timezone.utc
    now = START + timedelta(hours=6); dt_util.freeze(now)
    session = session or Session(kw.get("shape","winter_typical"), gfun=lambda t, g=profiles.weather(kw.get("climate","winter_cold"), START.replace(tzinfo=None))[3]: float(g[4*t.hour]))
    saved = {}
    for m in (cmod, ommod):
        saved[m] = getattr(m, "async_get_clientsession", None)
        if saved[m] is not None: m.async_get_clientsession = lambda hass, verify_ssl=True: session
    cap = Capture(); lg = logging.getLogger("heatpump_optimizer"); lg.addHandler(cap); lg.propagate = False
    cfg = dict(config)
    for n in names: cfg[C(n)] = [eid(n)] if n == "CONF_PV_FORECAST_ENTITIES" else eid(n)
    hass = make_hass(cfg, names, **kw); entry = FakeEntry(data=cfg, options=options, entry_id=f"r13s2_{next(_IDS)}")  # the stub's Store outlives an install under one id
    if on_entry: on_entry(entry)
    if hold_mapped:  # a house where every entity the entry maps exists: one with no state yet gets its slot's reading
        for n in E:
            for e in (lambda v: v if isinstance(v, list) else [v] if v else [])(entry.data.get(C(n))):
                if hass.states.get(e) is None: hass.states.set(e, state_for(n, kw.get("units") or {}, kw.get("shape", "winter_typical"), value=(HOLD_VALUES or {}).get(n)))
    out = {}
    try: out = asyncio.run(_drive(hass, entry, mode, steps, tick))
    except Exception as err:
        import traceback
        out = {"exc": repr(err)[:300], "tb": traceback.format_exc()[-1500:], "success": False}
    finally:
        dt_util.freeze(None); lg.removeHandler(cap)
        for m, f in saved.items():
            if f is not None: m.async_get_clientsession = f
    from homeassistant.helpers import issue_registry as ir
    reg = ir.async_get(hass); out.update(issues=[k[1] if isinstance(k, tuple) else str(k) for k in getattr(reg, "issues", {})])
    out.update(hass=hass, entry=entry, logs=cap.rows, session=session)
    return out

BASE = {"tibber_token":"tok", "weather_entity":"weather.home", "target_temperature":21.0, "min_temperature":19.0, "max_temperature":23.0, "price_source":"tibber"}
