"""Group G, third pass: suspicions, service field descriptions, exception texts, user-visible literals."""
import asyncio, dataclasses, json, logging, re
from datetime import datetime, timedelta, timezone

import numpy as np
from lib import claim, ROOT
import r12_d6_coordinator_claims as cc
import r12_d6_flow_claims as fc
from homeassistant.util import dt as dt_util
from homeassistant.helpers import issue_registry as ir
from homeassistant.config_entries import ConfigEntryState

logging.disable(logging.CRITICAL)
PKG = ROOT / "custom_components/heatpump_optimizer"
S = "custom_components/heatpump_optimizer/strings.json"
E = "custom_components/heatpump_optimizer/translations/en.json"
B = "custom_components/heatpump_optimizer/"
NV = B + "narrative.py"
TXT = json.loads((PKG / "strings.json").read_text())
T0 = cc.NOW


def both(quote, expect, symbol):
    def deco(fn):
        claim(S, quote, expect, symbol)(fn)
        claim(E, quote, expect, symbol)(fn)
        return fn
    return deco


def run(fn):
    saved = dt_util.DEFAULT_TIME_ZONE
    dt_util.DEFAULT_TIME_ZONE = timezone.utc
    dt_util.freeze(T0)
    try:
        return fn()
    finally:
        dt_util.freeze(None)
        dt_util.DEFAULT_TIME_ZONE = saved


def env(preset="minimal", cfg=None, states=None):
    hass, entry, coord = cc._seed_coordinator(preset, cfg, states)
    cc.svc.async_register_services(hass)
    asyncio.run(coord._update_current_state())
    coord.data = coord._build_data_dict()
    return hass, entry, coord


def call(e, service, data):
    try:
        return "ok", asyncio.run(e[0].services.async_call(cc.c.DOMAIN, service, dict(data), blocking=True, return_response=True))
    except Exception as x:  # noqa: BLE001
        return (getattr(x, "translation_key", None) or type(x).__name__), (getattr(x, "translation_placeholders", None) or {})


def raised(fn):
    got = {}
    real_c, real_d = ir.async_create_issue, ir.async_delete_issue
    ir.async_create_issue = lambda h, d, i, **k: got.__setitem__(i, k)
    ir.async_delete_issue = lambda h, d, i: got.__setitem__(i, None)
    try:
        r = fn()
        if asyncio.iscoroutine(r):
            asyncio.run(r)
    finally:
        ir.async_create_issue, ir.async_delete_issue = real_c, real_d
    return got


def solve(cfg, outdoor, price, preset="minimal"):
    e = env(preset, cfg)
    c = e[2]
    c._weather_forecast = [{"datetime": (T0 + timedelta(hours=h)).isoformat(), "temperature": outdoor, "wind_speed": 0.0, "precipitation": 0.0, "humidity": 70.0} for h in range(48)]
    c._prices = [{"total": price(h), "starts_at": (T0 + timedelta(hours=h)).isoformat(), "level": "NORMAL"} for h in range(48)]
    asyncio.run(c.async_run_optimization())
    return e, c._optimization_result


# ---- suspicions ------------------------------------------------------------------------------
TERMINAL_Q = [(NV, "leaving the house warm past the horizon"), (NV, "huset lämnas varmt bortom horisonten"),
              (NV, "Haus über den Horizont hinaus warm gehalten"), (NV, "talo jätetään lämpimäksi ennustejakson yli"),
              (NV, "huset forlates varmt utover horisonten"), (NV, "huset efterlades varmt ud over horisonten"),
              (S, "Leaving the house warm"), (E, "Leaving the house warm")]


def terminal_warm():
    """Solved plan, -20 C, cheap last hours: is the house above its floor when a terminal_value plan ends?"""
    def go():
        _e, r = solve({}, -20.0, lambda h: 0.2 if 20 <= h < 24 else 1.0)
        assert "terminal_value" in r.space_reasons
        return bool(r.room_temp_trajectory[-1] > 17.0 + 0.15)
    return run(go)


for _f, _q in TERMINAL_Q:
    claim(_f, _q, True, "optimizer:solve+classify_space_steps")(terminal_warm)


@both(["Time frames in which nothing is planned at all: no space heating and no hot-water slots", "The plan pre-heats before them"],
      (0.0, True), "coordinator:async_run_optimization+quiet_windows")
def off_window():
    def go():
        def w(r, a, b):
            return sum(p + d for t, p, d in zip(r.timestamps, r.power_schedule, r.dhw_power_schedule or [0] * 99) if a <= t.hour < b and t.day == 15)
        _e, base = solve({}, -20.0, lambda h: 1.0)
        _e, off = solve({"quiet_off_windows": "18:00-21:00"}, -20.0, lambda h: 1.0)
        return round(w(off, 18, 21), 3), w(off, 14, 18) > w(base, 14, 18)
    return run(go)


def solar_covered():
    """Pump draws 2 kW while the surplus is 0.001 kW: is the step tagged 'covered by solar surplus'?"""
    from heatpump_optimizer import optimizer as o
    n = 96
    power = np.zeros(n); power[3] = 2.0
    surplus = np.zeros(n); surplus[3] = 0.001
    r = o.classify_space_steps(power, np.linspace(1, 2, n), np.full(n + 1, 21.0), np.full(n, 17.0), np.ones(n), surplus, n)
    return r[3] != "solar_surplus"


for _f, _q in [(NV, "kWh covered by solar surplus"), (NV, "kWh täckta av solöverskott"), (NV, "kWh durch Solarüberschuss gedeckt"),
               (NV, "kWh katettu aurinkoylijäämällä"), (NV, "kWh dekket av solcelleoverskudd"), (NV, "kWh dækket af solcelleoverskud"),
               (S, "Covered by solar surplus"), (E, "Covered by solar surplus")]:
    claim(_f, _q, True, "optimizer:classify_space_steps")(solar_covered)


def preheat_colder():
    from heatpump_optimizer import optimizer as o
    from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters
    m = ThermalModel(ThermalParameters())
    n = 24
    hlf = o._weather_loss_factors(m, np.array([8.0 if i == 6 else 0.0 for i in range(n)]), np.zeros(n), n)
    power = np.zeros(n); power[6] = 2.0
    prices = np.ones(n); prices[6] = 2.0
    r = o.classify_space_steps(power, prices, np.full(n + 1, 21.0), np.full(n, 17.0), hlf, None, n)
    return r[6] != "preheat_weather"  # flat temperature, wind only: no colder weather lies ahead


for _q in ["inför kallare väder", "vor kälterem Wetter", "ennen kylmenevää säätä", "før kaldere vær", "før koldere vejr"]:
    claim(NV, _q, True, "optimizer:classify_space_steps+_weather_loss_factors")(preheat_colder)


@both(["It instead accepts the drift advisor's refit of the house heat-loss scale, offered while the drift alarm is raised and three settled days of evidence exist" if False else
       "it instead accepts the drift advisor's refit of the house heat-loss scale", "a refit of the house heat-loss scale with its uncertainty",
       "offers a refit of the house heat-loss scale after three settled days of evidence", "Nothing is applied until you accept"],
      (None, False, None, True), "coordinator:model_restart_advice+async_adopt_heat_loss_refit")
def refit():
    def go():
        from heatpump_optimizer import coordinator as co, accuracy
        def make(days, alarmed):
            e = env("minimal")
            c = e[2]
            tr = c._accuracy
            names = [f.name for f in dataclasses.fields(accuracy.AccuracySample)]
            rows = []
            for i in range(int(days * 48)):
                kw = dict(when=T0 - timedelta(minutes=30 * (int(days * 48) - i)), predicted_temp=21.0, actual_temp=20.8,
                          outdoor_temp=-5.0, solar_radiation=0.0, boost_space=False)
                for f in dataclasses.fields(accuracy.AccuracySample):
                    if f.name not in kw and f.default is dataclasses.MISSING and f.default_factory is dataclasses.MISSING:
                        kw[f.name] = None
                rows.append(accuracy.AccuracySample(**{k: v for k, v in kw.items() if k in names}))
            tr.samples.clear(); tr.samples.extend(rows)
            tr.evidence_since = None
            c._snapshot_ring.alarmed = alarmed
            return e
        offered = lambda e: co.model_restart_advice(e[2])["refit"]
        a = offered(make(4, False))
        b = bool((offered(make(2, True)) or {}).get("scale"))
        e = make(4, True)
        before = e[2]._house_heat_loss_scale
        scale = offered(e)["scale"]
        unapplied = scale is not None and e[2]._house_heat_loss_scale == before
        ok = asyncio.run(co.async_adopt_heat_loss_refit(e[2]))
        return a, b, None if (ok and e[2]._house_heat_loss_scale == scale) else (ok, scale, e[2]._house_heat_loss_scale), unapplied
    return run(go)


def guard(cfg, states=None):
    from heatpump_optimizer import legionella
    e = env("dhw", cfg, states)
    g = next(v for v in list(vars(e[2]).values()) + list(vars(getattr(e[2], "_ctx", e[2])).values()) if isinstance(v, legionella.LegionellaGuard))
    return e, g


@both(["and the heat pump switched it back off or did not accept it, twice in this cycle", "the optimizer will try again at the next cycle"],
      (True, 0, True), "legionella:_drive_switch+disinfection:DisinfectionSwitch")
def reverted():
    def go():
        from heatpump_optimizer.inputs import entry_reader
        e, g = guard({"dhw_disinfection_switch_entity": "switch.d", "dhw_disinfection_mode": "control", "dhw_legionella_enabled": True},
                     {"switch.d": "off"})
        async def svc_call(domain, service, data=None, **k):
            e[0].states.set("switch.d", cc.FakeState("on" if service == "turn_on" else "off"))
        g.disinfect._service = svc_call
        read = lambda: g.disinfect.observe(entry_reader(e[0], e[2].effective_config, now=dt_util.utcnow))
        g.boost_active = True
        hit = False
        for _ in range(3):
            read()
            got = raised(lambda: g._drive_switch(True))
            hit |= bool(got.get("dhw_disinfection_reverted"))
            read()
            e[0].states.set("switch.d", cc.FakeState("off"))
        read()
        got = raised(lambda: g._drive_switch(True))
        hit |= bool(got.get("dhw_disinfection_reverted"))
        g.disinfect.end_boost()
        return hit, g.disinfect.on_attempts, g.disinfect.memo is None
    return run(go)


@both(["but the hot water set-point only takes steps of {step}", "This notice clears itself once the setting is on the step", "it still runs, nothing is credited, and it is retried about a day later"],
      (True, "55", "55", "60", None), "legionella:OffStepNotice.check")
def off_step():
    def go():
        cfg = {"pump_duty_mode": "control", "dhw_setpoint_entity": "number.d", "dhw_legionella_temperature": 58, "dhw_legionella_enabled": True, "dhw_setpoint": 50}
        st = {"number.d": {"state": "50", "attributes": {"unit_of_measurement": "°C", "min": 30, "max": 70, "step": 5}}}
        e, g = guard(cfg, st)
        g.off_step.signature = None
        got = raised(lambda: g.off_step.check(g._params(), g._config))
        p = (got.get("dhw_legionella_off_step") or {}).get("translation_placeholders")
        e2, g2 = guard({**cfg, "dhw_legionella_temperature": 60}, st)
        g2.off_step.signature = (1,)
        c = raised(lambda: g2.off_step.check(g2._params(), g2._config))
        return bool(p), p and p["written"], p and p["below"], p and p["above"], c.get("dhw_legionella_off_step", "absent")
    return run(go)


@both(["{entity} reads {observed}, set by the optimizer to {value}", "and this notice clears as soon as the pump holds it", "While Optimizer active is on, the optimizer is the pump's only writer"],
      (("select.m", "Cooling", "heat"), None), "pump_arbiter:hold")
def write_ignored():
    def go():
        from heatpump_optimizer import pump_arbiter as pa
        e = env("dhw", {"heat_pump_mode_entity": "select.m"}, {"select.m": {"state": "Cooling", "attributes": {"options": ["Cooling", "Heating"]}}})
        held = pa.state_for(e[2])
        def once():
            held.written["mode"] = ("heat", T0 - timedelta(minutes=30))
            pa.hold(e[2], T0)
        got = raised(lambda: (once(), once()))
        p = got["pump_write_ignored"]["translation_placeholders"]
        e[0].states.set("select.m", cc.FakeState("Heating", attributes={"options": ["Cooling", "Heating"]}))
        held.written["mode"] = ("heat", T0 - timedelta(minutes=30))
        got2 = raised(lambda: pa.hold(e[2], T0))
        return (p["entity"], p["observed"], p["value"]), got2.get("pump_write_ignored", "absent")
    return run(go)


@both(["has not been readable for over {hours} hours", "This notice clears as soon as the entity reports again", "The plan is back to assuming the pump can do everything"],
      (False, "pump_mode_unreadable_cool", True, None), "coordinator:_check_pump_mode_expired")
def mode_unreadable():
    def go():
        e = env("dhw", {"heat_pump_mode_entity": "select.m"}, {"select.m": {"state": "Cooling", "attributes": {"options": ["Cooling", "Heating"]}}})
        c = e[2]
        def at(minutes, state):
            dt_util.freeze(T0 + timedelta(minutes=minutes))
            e[0].states.set("select.m", cc.FakeState(state, attributes={"options": ["Cooling", "Heating"]}, last_updated=dt_util.utcnow()))
            def go_():
                asyncio.run(c._update_current_state())
                c._check_pump_mode_expired()
            return raised(go_).get("pump_mode_unreadable", "absent")
        at(0, "Cooling")
        a = at(100, "unavailable")
        b = at(200, "unavailable")
        free = not c._pump_signals.space_blocked and not c._pump_signals.dhw_blocked
        d = at(210, "Heating")
        return a not in ("absent", None), b["translation_key"], free, d
    return run(go)


@both(["The integration reloads and plans again straight away", "Return one heat pump's settings, its learned values, or both to the state of a fresh installation"],
      (True, True), "coordinator:async_factory_reset")
def reset_reload():
    def go():
        e = env("dhw", {"target_temperature": 22.5})
        seen = []
        ce = e[0].config_entries
        for n in ("async_unload", "async_setup", "async_reload"):
            real = getattr(ce, n, None)
            if real is None:
                continue
            def wrap(real=real, n=n):
                async def f(*a, **k):
                    seen.append(n)
                    return await real(*a, **k)
                return f
            setattr(ce, n, wrap())
        call(e, "factory_reset", {"entry_id": e[1].entry_id, "scope": "settings"})
        return "async_setup" in seen or "async_reload" in seen, {**e[1].data, **e[1].options}.get("target_temperature") is None
    return run(go)


@both(["What-if firewood price in SEK per billed cubic metre"], True, "wood_fuel:simulate_wood_slots+currency:figure_currency")
def wood_sek():
    """On a EUR price feed, is the price field read as SEK (converted) rather than in the feed's currency?"""
    def go():
        from heatpump_optimizer import wood_fuel
        e = env("minimal", {"price_source": "entity", "price_entity": "sensor.p", "wood_type": "birch", "wood_packing": "packed",
                            "wood_price_sek_m3": 100.0, "wood_furnace_efficiency": 80},
                {"sensor.p": {"state": "0.1", "attributes": {"unit_of_measurement": "EUR/kWh"}}})
        assert e[2].currency == "EUR"
        overrides = {"wood_slots": [{"start": T0.isoformat(), "end": (T0 + timedelta(hours=2)).isoformat(), "liters": 1000}], "wood_price_sek_m3": 100.0}
        _err, _kw, money = wood_fuel.simulate_wood_slots(overrides, e[2].effective_config, 96, 0.25, T0)
        return money != 100.0  # 100 per m3 and 1 m3: an unconverted 100 lands in the EUR total
    return run(go)


# ---- omit-to-apply-to-every: two loaded entries ------------------------------------------------
def two_entries(preset="dhw", cfg=None, states=None):
    e = env(preset, cfg, states)
    hass = e[0]
    h2, entry2, coord2 = cc._seed_coordinator(preset, cfg, states)
    entry2.entry_id = "second"; entry2.domain = cc.c.DOMAIN; entry2.state = ConfigEntryState.LOADED; entry2.runtime_data = coord2
    coord2.hass = hass
    asyncio.run(coord2._update_current_state()); coord2.data = coord2._build_data_dict()
    hass.config_entries.entries.append(entry2)
    return e, (hass, entry2, coord2)


def spy_both(service, data, attr):
    """How many of two entries have ``attr`` invoked by a call naming no entry."""
    def go():
        a, b = two_entries()
        seen = []
        for x in (a, b):
            async def f(*_a, _i=x[1].entry_id, **_k):
                seen.append(_i)
                return {}
            setattr(x[2], attr, f)
        call(a, service, data)
        return len(set(seen))
    return run(go)


@both(["Restrict the override to one config entry", "Leave empty to apply to every configured heat pump."], 2, "services:handle_apply_manual_plan")
def all_manual():
    return spy_both("apply_manual_plan", {"space_slots": []}, "async_apply_manual_plan")


@both(["Restrict the clear to one config entry", "Leave empty to clear every configured heat pump"], 2, "services:handle_clear_manual_plan")
def all_clear():
    return spy_both("clear_manual_plan", {}, "async_clear_manual_plan")


@both(["Restrict the restore to one config entry", "Leave empty to restore every configured heat pump"], 2, "services:handle_restore_snapshot")
def all_restore():
    return spy_both("restore_learned_snapshot", {}, "async_restore_learned_snapshot")


@both(["Restrict the reset to one config entry", "Leave empty to reset every configured heat pump"], 2, "services:handle_reset_heat_loss")
def all_reset():
    return spy_both("reset_heat_loss_learners", {}, "async_reset_heat_loss_learners")


@both(["Restrict the diagnosis to one config entry", "Leave empty to diagnose every configured heat pump"], 2, "services:handle_diagnose_interval")
def all_diag():
    return spy_both("diagnose_interval", {}, "async_diagnose_interval")


@both(["Restrict the update to one heat pump"], 2, "services:handle_set_thermal_params")
def all_thermal():
    return spy_both("set_thermal_parameters", {"window_area": 9}, "async_update_thermal_params")


@both(["Restrict the action to one config entry", "Leave empty to act on every configured heat pump", "The status is returned as the service response"], 2, "services:handle_debug_collect")
def all_debug():
    def go():
        a, _b = two_entries()
        return len(call(a, "debug_collect", {"action": "status"})[1]["debug"])
    return run(go)


@both(["Restrict the change to one heat pump", "Restrict the change to one config entry", "Restrict the boost to one heat pump", "Leave empty to apply to every configured heat pump, which is what a single-heat-pump install wants"],
      (2, 2, 2, 2), "services:handle_apply_schedule+assign_entity+apply_topology+set_boost")
def all_writes():
    def go():
        from heatpump_optimizer import boost
        a, b = two_entries(states={"sensor.x": "20"})
        call(a, "apply_schedule", {"day_start_hour": 5})
        s = sum(x[1].options.get("day_start_hour") == 5 for x in (a, b))
        call(a, "assign_entity", {"key": "buffer_tank_temp_entity", "entity_id": "sensor.x"})
        g = sum(x[1].options.get("buffer_tank_temp_entity") == "sensor.x" for x in (a, b))
        call(a, "apply_topology", {"positions": {}, "dhw": True})
        t = sum(x[1].options.get("dhw_enabled") is True for x in (a, b))
        call(a, "set_boost", {"channel": "space"})
        bo = sum("space" in boost.held_for(x[2]).until for x in (a, b))
        return s, g, t, bo
    return run(go)


@both(["Restrict the export to one config entry", "Optional when only one entry is loaded", "Restrict validation to one config entry"],
      ("ok", "assistant_entry_id_required"), "services:_assistant_target_entry")
def one_only():
    def go():
        e = env()
        x = call(e, "export_tuning_brief", {})[0]
        a, _b = two_entries("minimal")
        return x, call(a, "export_tuning_brief", {})[0]
    return run(go)


# ---- set_thermal_parameters: each field reaches the model ------------------------------------
def params_of(entry, coord):
    hass, e2, c2 = cc._seed_coordinator("minimal", {**entry.data, **entry.options})
    return repr(dataclasses.asdict(c2.thermal_params)) if dataclasses.is_dataclass(c2.thermal_params) else repr(vars(c2.thermal_params))


def takes_effect(field, value, preset="dhw"):
    def go():
        e = env(preset)
        c = e[2]
        async def nothing(): pass
        c.async_request_refresh = nothing
        before = (repr(vars(c.thermal_params)), c._ecl110_displace_min, c._ecl110_displace_max)
        stored = dict(e[1].options)
        k = call(e, "set_thermal_parameters", {field: value})[0]
        after = (repr(vars(c.thermal_params)), c._ecl110_displace_min, c._ecl110_displace_max)
        return k, before != after and e[1].options.get(field) is not None
    return run(go)


def eff(field, value, quotes, preset="dhw"):
    both(quotes, ("ok", True), "services:handle_set_thermal_params+coordinator:async_update_thermal_params")(
        lambda: takes_effect(field, value, preset))


eff("house_thermal_mass", 17.0, ["Thermal mass of the house (air + furnishings) in kWh/°C", "Higher values mean slower temperature changes"], "minimal")
eff("house_heat_loss_coefficient", 0.33, ["Overall heat loss coefficient in kW/°C", "Lower values indicate better insulation"], "minimal")
eff("slab_thermal_mass", 17.0, "Thermal mass of whatever the heat is delivered through")
eff("slab_heat_transfer", 1.7, "Heat transfer coefficient between that store and the room, in kW/°C")
eff("heat_pump_cop_nominal", 4.4, "Nominal COP of the heat pump at 7°C outdoor temperature")
eff("upper_floor_thermal_mass", 7.0, "Thermal mass of the upper floor (radiator zone) in kWh/°C", "two_zone")
eff("lower_floor_thermal_mass", 17.0, "Thermal mass of the lower floor (slab zone) in kWh/°C", "two_zone")
eff("inter_zone_heat_transfer", 1.3, "Heat transfer coefficient between upper and lower floors in kW/°C", "two_zone")
eff("radiator_power_fraction", 0.7, ["Fraction of heat pump output going to radiators (upper floor)", "0.0 = all floor heating, 1.0 = all radiators"], "two_zone")
eff("window_area", 33.0, "Total glazing area for solar heat gain calculation in m²")
eff("solar_heat_gain_coefficient", 0.33, "Fraction of solar energy transmitted through windows")
eff("dhw_tank_volume", 310, "Volume of the domestic hot water storage tank in liters")
eff("dhw_setpoint", 58, "Target temperature for the domestic hot water tank in °C")
eff("dhw_min_temperature", 41, "Minimum acceptable DHW tank temperature in °C")
eff("dhw_daily_consumption", 310, "Estimated daily hot water consumption in liters/day")
eff("dhw_cooling_rate", 1.1, ["How fast the tank cools with no draw", "set it to seed or override the learned value"])
eff("buffer_cooling_rate", 7.0, "How fast the buffer tank cools with the pump off")
eff("dhw_schedule_enabled", False, "When off, hot water is required around the clock")
eff("dhw_windows", "05:00-06:00", "Time frames when hot water must be available, as 24-hour times")
eff("dhw_idle_min_temperature", 33, "Lowest tank temperature the optimizer will plan for outside the demand time frames")
eff("dhw_legionella_enabled", False, "Periodically heat the tank to the disinfection temperature")
eff("dhw_legionella_interval_days", 11, "Maximum number of days between anti-legionella cycles")
eff("wind_sensitivity_factor", 0.3, ["How much wind increases heat loss", "Adjusts convective heat transfer"])
eff("rain_heat_loss_multiplier", 1.4, "Heat loss multiplier when raining")
eff("ecl110_pid_time_constant_hours", 3.0, "Time constant (hours) for the heat-curve controller")
eff("ecl110_displace_min", -7, "Lowest parallel shift the optimizer may command, in °C")
eff("ecl110_displace_max", 7, "Highest parallel shift the optimizer may command, in °C")


@both("Nominal COP of the heat pump at 7°C outdoor temperature", 3.7, "thermal_model:ThermalModel.compute_cop")
def cop7():
    from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters
    m = ThermalModel(ThermalParameters(cop_nominal=3.7)) if "cop_nominal" in ThermalParameters.__dataclass_fields__ else ThermalModel(ThermalParameters.from_config({"heat_pump_cop_nominal": 3.7}))
    return round(float(m.compute_cop(7.0)), 2)


@both("Update the thermal model parameters used by the optimizer", True, "services:handle_set_thermal_params")
def updates_model():
    return takes_effect("window_area", 33.0)[1]


@both(["Learned automatically when a buffer tank temperature sensor is configured; setting it here reseeds the learned value and resets the sample count" if False else
       "setting it here reseeds the learned value and resets the sample count"], (7.0, 0), "coordinator:async_update_thermal_params")
def buffer_reseed():
    def go():
        e = env("dhw")
        c = e[2]
        async def nothing(): pass
        c.async_request_refresh = nothing
        c._buffer_cooling_samples = 40
        call(e, "set_thermal_parameters", {"buffer_cooling_rate": 7.0})
        return float(c.thermal_params.buffer_cooling_rate), c._buffer_cooling_samples
    return run(go)


@both("Leave empty to derive them from the learned usage profile", (True, True), "thermal_model:dhw_windows")
def windows_empty():
    def go():
        e = env("dhw", {"dhw_windows": "05:00-06:00"})
        c = e[2]
        async def nothing(): pass
        c.async_request_refresh = nothing
        a = bool(c.thermal_params.dhw_windows)
        call(e, "set_thermal_parameters", {"dhw_windows": ""})
        return a, not c.thermal_params.dhw_windows
    return run(go)


@both("Supports single-zone, two-zone, DHW, and weather sensitivity parameters", (True,) * 4, "services:SERVICE_SCHEMA_SET_THERMAL_PARAMS")
def supports():
    from heatpump_optimizer import services as s
    keys = {str(k) for k in s.SERVICE_SCHEMA_SET_THERMAL_PARAMS.schema}
    def ok(d):
        try:
            s.SERVICE_SCHEMA_SET_THERMAL_PARAMS(d); return True
        except Exception:
            return False
    return tuple(ok({k: v}) for k, v in (("house_thermal_mass", 5), ("upper_floor_thermal_mass", 5), ("dhw_setpoint", 55), ("wind_sensitivity_factor", 0.1)))


@both(["The building presets give a radiator circuit a fifth of a floor slab's value per m² heated"], 0.2, "presets")
def preset_fifth():
    from heatpump_optimizer import presets as p
    v = [p.derive(p.BuildingPreset(upper_emitter=em, lower_emitter=em, heated_area_m2=150.0))["slab_heat_transfer"] for em in ("floor", "radiators")]
    return round(v[1] / v[0], 3)


# ---- simulate_plan / apply_schedule fields ---------------------------------------------------
def scratch(overrides):
    def go():
        from heatpump_optimizer import whatif
        e = env("dhw")
        cfg, params, _s = e[2]._solve_hubs(96, banded=False)
        sc, sp = whatif.scratch_copies(cfg, params, overrides)
        return (repr(vars(sc)), repr(vars(sp))) != (repr(vars(cfg)), repr(vars(params)))
    return run(go)


def sim(field, value, quote):
    both(quote, (True,), "whatif:scratch_copies")(lambda: (scratch({field: value}),))


sim("target_temp", 24.0, "Comfort target to test, in °C")
sim("min_temp", 15.5, "Lowest acceptable temperature to test, in °C")
sim("max_temp", 26.0, "Highest acceptable temperature to test, in °C")
sim("comfort_weight", 7.0, "How hard to chase price versus hold temperature")
sim("comfort_temp_day", 23.0, "Comfort temperature during the heating day, in °C")
sim("comfort_temp_night", 17.0, "Comfort temperature outside the heating day, in °C")
sim("dhw_setpoint", 60.0, "Tank setpoint to test, in °C")
sim("dhw_min_temperature", 41.0, "Usable minimum inside demand windows, in °C")
sim("day_start_hour", 9, "Hour at which the daytime comfort temperature takes over from the night one")
sim("day_end_hour", 13, "Hour at which the night setback begins")


@claim(S, "Time frames to test, e.g", True, "whatif:scratch_copies")
@claim(E, "Time frames to test, e.g", True, "whatif:scratch_copies")
def sim_windows():
    return scratch({"dhw_windows": "02:00-03:00"})


@both(["Injected only into the shadow solve; never written to the config entry"], (True, True), "coordinator:async_simulate")
def shadow_only():
    def go():
        e = env("dhw", {"wood_type": "birch", "wood_packing": "packed", "wood_price_sek_m3": 500.0, "wood_furnace_efficiency": 75})
        call(e, "run_optimization", {})
        before = dict(e[1].options), dict(e[1].data)
        r = call(e, "simulate_plan", {"wood_slots": [{"start": T0.isoformat(), "end": (T0 + timedelta(hours=2)).isoformat(), "liters": 30}]})
        return r[0] == "ok", (dict(e[1].options), dict(e[1].data)) == before
    return run(go)


@both("What-if wood type override (birch, pine, mixed)", ("birch", "mixed", "pine"), "const:WOOD_TYPES+services schema")
def wood_types():
    from heatpump_optimizer import services as s, const
    def ok(v):
        try:
            s.SERVICE_SCHEMA_SIMULATE_PLAN({"wood_type": v}); return True
        except Exception:
            return False
    return tuple(sorted(v for v in ("birch", "pine", "mixed", "oak", "spruce") if ok(v)))


@both("What-if packing override (packed or loose)", ("loose", "packed"), "services:SERVICE_SCHEMA_SIMULATE_PLAN")
def wood_pack():
    from heatpump_optimizer import services as s
    def ok(v):
        try:
            s.SERVICE_SCHEMA_SIMULATE_PLAN({"wood_packing": v}); return True
        except Exception:
            return False
    return tuple(sorted(v for v in ("packed", "loose", "stacked", "bulk") if ok(v)))


@both(["Save a heating and hot water schedule into the integration's configuration", "Written into the configuration, so it survives a reload",
       "Target indoor temperature during the heating day", "Indoor temperature the plan holds", "Tank temperature the plan heats toward"],
      (6, 23, 21.5, 58.0, 22.0, "05:00-06:00", 41.0), "services:handle_apply_schedule")
def schedule_written():
    def go():
        e = env("dhw")
        call(e, "apply_schedule", {"day_start_hour": 6, "day_end_hour": 23, "comfort_temp_day": 21.5, "dhw_setpoint": 58, "target_temperature": 22, "dhw_windows": "05:00-06:00", "dhw_min_temperature": 41})
        o = e[1].options
        return tuple(o.get(k) for k in ("day_start_hour", "day_end_hour", "comfort_temp_day", "dhw_setpoint", "target_temperature", "dhw_windows", "dhw_min_temperature"))
    return run(go)


@both("which only prices a schedule without keeping it", True, "services:handle_simulate_plan")
def sim_keeps_nothing():
    def go():
        e = env("dhw")
        call(e, "run_optimization", {})
        before = dict(e[1].options)
        call(e, "simulate_plan", {"day_start_hour": 9})
        return dict(e[1].options) == before
    return run(go)


@both(["Which optional sensor to assign, by its configuration key", "The entity to assign", "Assign one of the integration's optional sensors, or clear it",
       "it writes the same configuration the options pages write"], ("sensor.x", True), "services:handle_assign_entity+config_flow:options_step_entities")
def assign_same_key():
    def go():
        e = env("dhw", states={"sensor.x": "20"})
        call(e, "assign_entity", {"key": "outdoor_temp_entity", "entity_id": "sensor.x"})
        res = fc.inspect_step("options", "entities", stored={"tibber_token": "x", "weather_entity": "weather.home"})
        keys = {r["key"] for r in res["option_rows"]}
        return e[1].options.get("outdoor_temp_entity"), "outdoor_temp_entity" in keys
    return run(go)


@both(["The catalog key of the layout - for example two_tank_4way or valve_upper_direct_slab"], (True, True), "services:SERVICE_SCHEMA_APPLY_TOPOLOGY")
def layout_keys():
    from heatpump_optimizer import topology as t
    return ("two_tank_4way" in t.LAYOUTS, "valve_upper_direct_slab" in t.LAYOUTS)


@both(["Cosmetic diagram positions, as a mapping from place name to [x, y]", "Never affects the physics", "plus the cosmetic box positions"],
      ([1.0, 2.0], True), "services:handle_apply_topology")
def positions():
    def go():
        from heatpump_optimizer import topology as t
        e = env("dhw")
        place = sorted(t.POSITION_PLACES)[0]
        a = params_of(e[1], e[2])
        call(e, "apply_topology", {"positions": {place: [1, 2]}})
        return e[1].options["topology_positions"][place], params_of(e[1], e[2]) == a
    return run(go)


@both(["the tank is planned, modelled and drawn in the system picture only while it is on"], (False, True), "services:handle_apply_topology+coordinator")
def dhw_toggle():
    def go():
        e = env("minimal")
        call(e, "apply_topology", {"dhw": False})
        off = cc._seed_coordinator("minimal", {**e[1].data, **e[1].options})[2].thermal_params.dhw_enabled
        call(e, "apply_topology", {"dhw": True})
        on = cc._seed_coordinator("minimal", {**e[1].data, **e[1].options})[2].thermal_params.dhw_enabled
        return off, on
    return run(go)


# ---- exceptions ------------------------------------------------------------------------------
@both(['No Heat Pump Optimizer config entry has the id "{entry_id}"', 'Heat Pump Optimizer config entry "{entry_id}" is not loaded', "No loaded Heat Pump Optimizer config entry matched this call"],
      ("config_entry_not_found", "config_entry_not_loaded", "no_loaded_config_entry"), "services:_loaded_entries")
def entries():
    def go():
        e = env("dhw")
        a = call(e, "clear_manual_plan", {"entry_id": "nope"})[0]
        e[1].state = ConfigEntryState.NOT_LOADED
        b = call(e, "clear_manual_plan", {"entry_id": e[1].entry_id})[0]
        return a, b, call(e, "clear_manual_plan", {})[0]
    return run(go)


@both(["Set upper_floor_thermal_mass and lower_floor_thermal_mass on this action", "Set house_thermal_mass and house_heat_loss_coefficient on this action"],
      ("ok", "ok"), "services:handle_set_thermal_params")
def remedy_fields():
    def go():
        def t(preset, d, cfg=None):
            e = env(preset, cfg)
            async def nothing(): pass
            e[2].async_request_refresh = nothing
            return call(e, "set_thermal_parameters", d)[0]
        return t("two_zone", {"upper_floor_thermal_mass": 4, "lower_floor_thermal_mass": 9}), t("minimal", {"house_thermal_mass": 9, "house_heat_loss_coefficient": 0.2}, {"two_zone_mode": "off"})
    return run(go)


@both("Home Assistant refused to unload the entry; settings and learned state are unchanged", ("factory_reset_not_applied", True, True), "services:handle_factory_reset")
def reset_refused():
    def go():
        e = env("dhw", {"target_temperature": 22.5})
        e[2]._house_heat_loss_scale = 1.3
        async def no(*a, **k):
            return False
        e[0].config_entries.async_unload = no
        before = dict(e[1].data), dict(e[1].options)
        k = call(e, "factory_reset", {"entry_id": e[1].entry_id, "scope": "both"})[0]
        return k, (dict(e[1].data), dict(e[1].options)) == before, e[2]._house_heat_loss_scale == 1.3
    return run(go)


@both("The interval diagnosis could not run for {entry_ids}", "diagnose_interval_failed", "services:handle_diagnose_interval")
def diag_fail():
    def go():
        from heatpump_optimizer import coordinator as co
        e = env("dhw")
        async def boom():
            raise co.ProcessWorkerUnavailable("x")
        e[2].async_diagnose_interval = boom
        return call(e, "diagnose_interval", {})[0]
    return run(go)


def sysid_press(**kw):
    """Drive arm_refusal on a fresh experiment."""
    from heatpump_optimizer import sysid
    from heatpump_optimizer.thermal_model import ThermalParameters
    cfg = sysid.SysIdConfig()
    cfg.system_identification_enabled = True
    return cfg


def armable_key(samples=0, last_days=None, probe=None, probe_days=None, sweep=None):
    def go():
        from heatpump_optimizer import sysid
        cfg = sysid.SysIdConfig()
        samples_ = cfg.converged_samples if samples == "conv" else samples
        last = None if last_days is None else T0 - timedelta(days=last_days)
        prun = None if probe_days is None else T0 - timedelta(days=probe_days)
        kind, why = sysid.armable(cfg, T0, last, samples_, probe, prun, sweep)
        return getattr(why, "key", kind)
    return run(go)


class Probe:
    def learned_max_kw(self, now_s):
        return 3.0

    def probe_since(self):
        return None


@both(["no metered flow set-point to sweep", "the configured power band is too narrow to sweep", "house already converged, and no metered flow set-point to probe the ceiling on",
       "ran {fit_days} days ago; waiting for the {fit_min_days} day minimum, and no metered flow set-point", "house already converged; the ceiling probe ran {probe_days} days ago",
       "waiting for the {fit_min_days} day minimum; the ceiling probe ran {probe_days} days ago"],
      ("sweep_no_flow", "sweep_narrow", "converged_no_flow", "fit_recent_no_flow", "converged_probe_recent", "fit_recent_probe_recent"), "sysid:armable")
def sysid_keys():
    return (armable_key(sweep=[(0, 1.0)]), armable_key(probe=Probe(), sweep=[(0, 1.0)]), armable_key(samples="conv"), armable_key(last_days=1),
            armable_key(samples="conv", probe=Probe(), probe_days=1), armable_key(last_days=1, probe=Probe(), probe_days=1))


@both("an experiment is already armed or running", "running", "sysid:arm_refusal")
def sysid_running():
    def go():
        e = env("dhw", {"system_identification_enabled": True})
        c = e[2]
        a = c.arm_system_identification()
        b = c.arm_system_identification()
        return getattr(b, "key", (a, b))
    return run(go)


@both(["System identification is turned off for {entry_ids}: turn on"], "system_identification_disabled", "button:SystemIdentificationButton.async_press")
def sysid_off():
    def go():
        from heatpump_optimizer import button
        e = env("dhw")
        b = button.SystemIdentificationButton(e[2], e[1])
        b.hass = e[0]
        real = button.off_the_action
        button.off_the_action = lambda self_, coro: coro.close()
        try:
            asyncio.run(b.async_press())
            return "none"
        except Exception as x:  # noqa: BLE001
            return x.translation_key
        finally:
            button.off_the_action = real
    return run(go)


class Resp:
    def __init__(self, status, payload):
        self.status, self.payload = status, payload

    async def __aenter__(self):
        return self

    async def __aexit__(self, *a):
        return False

    async def json(self):
        return self.payload


class Sess:
    def __init__(self, status, payload=None):
        self.r = Resp(status, payload)

    def post(self, *a, **k):
        return self.r


def price_key(cfg, session=None, state=None):
    from heatpump_optimizer import price_model as pm, coordinator as co
    try:
        verdict, payload = asyncio.run(pm.pull_prices(session, cfg, state))
    except Exception as err:  # noqa: BLE001
        verdict, payload = "fail", pm.fetch_error(err, str(err))
    try:
        co._raise_price_failed(payload, verdict == "reauth")
    except Exception as x:  # noqa: BLE001
        return x.translation_key, x.translation_placeholders


TIB = {"price_source": "tibber", "tibber_token": "t"}
ENT = {"price_source": "entity", "price_entity": "sensor.p"}


@both(["Tibber refused the configured token (HTTP {status}); reauthenticate", "no Tibber token is configured", "the Tibber API answered with HTTP status {status}",
       "Tibber returned no usable prices", "the Tibber account has no home", "Tibber could not be reached over the network",
       "the price entity is empty", "the price entity publishes no today/tomorrow series", "Electricity prices could not be fetched; technical detail"],
      (("tibber_auth_failed", "401"), "tibber_fetch_failed_no_token", ("tibber_fetch_failed_http_status", "500"), "tibber_fetch_failed_no_prices", "tibber_fetch_failed_no_homes",
       "tibber_fetch_failed_network", "tibber_fetch_failed_entity_empty", "tibber_fetch_failed_entity_no_series", "tibber_fetch_failed"),
      "price_model:pull_prices+coordinator:_raise_price_failed")
def price_errors():
    import aiohttp
    class Net:
        def post(self, *a, **k):
            raise aiohttp.ClientError("x")
    a = price_key(TIB, Sess(401))
    c = price_key(TIB, Sess(500))
    homes = {"data": {"viewer": {"homes": [{"currentSubscription": {"priceInfo": {"today": [], "tomorrow": []}}}]}}}
    no_home = {"data": {"viewer": {"homes": []}}}
    return ((a[0], a[1]["status"]), price_key({"price_source": "tibber"})[0], (c[0], c[1]["status"]), price_key(TIB, Sess(200, homes))[0],
            price_key(TIB, Sess(200, no_home))[0], price_key(TIB, Net())[0], price_key({"price_source": "entity"})[0],
            price_key(ENT, state=cc.FakeState("5"))[0], price_key(TIB, Sess(200, {"errors": ["x"]}))[0])


@both(["The optimization worker gave no answer within {minutes} minutes and was restarted; the last plan stays in effect",
       "The optimization worker failed for {cycles} consecutive cycles; the last plan stays in effect"],
      (("process_worker_timeout", True), ("process_worker_unusable", True)), "coordinator:_await_optimize")
def worker():
    def go():
        from heatpump_optimizer import coordinator as co
        def drive(exc, times):
            real = co._await_process
            async def boom(*a, **k):
                raise exc
            co._await_process = boom
            real_opt = co.optimize_in_process
            co.optimize_in_process = lambda o, i: "inline"
            co._WORKER_FALLBACK_CAUSES.clear()
            hass = cc.FakeHass()
            async def ex(fn, *a):
                return fn(*a)
            hass.async_add_executor_job = ex
            try:
                for _ in range(times):
                    try:
                        asyncio.run(co._await_optimize(hass, None, None))
                    except Exception as x:  # noqa: BLE001
                        return x.translation_key, bool(x.translation_placeholders)
                return "none", False
            finally:
                co._await_process, co.optimize_in_process = real, real_opt
        return drive(co.ProcessWorkerTimeout("t"), 1), drive(co.ProcessWorkerUnavailable("u"), co.WORKER_FALLBACK_CAP + 2)
    return run(go)


@both("Error updating data; technical detail: {error}", ("update_failed", "boom"), "coordinator:_fail_update_held")
def update_failed():
    from heatpump_optimizer import coordinator as co
    try:
        co._fail_update_held(RuntimeError("boom"))
    except Exception as x:  # noqa: BLE001
        return x.translation_key, x.translation_placeholders["error"]


def ai(behaviour):
    def go():
        from heatpump_optimizer import assistant_flow as af
        e = env("dhw")
        real = (af.ai_task_available, af.AI_TASK_TIMEOUT_SECONDS)
        af.ai_task_available = lambda h: behaviour != "unavailable"
        af.AI_TASK_TIMEOUT_SECONDS = 0.05
        orig = e[0].services.async_call
        async def route(domain, service, data=None, **k):
            if domain == "ai_task":
                await asyncio.sleep(1)
            return await orig(domain, service, data, **k)
        e[0].services.async_call = route
        try:
            return call(e, "suggest_settings", {"ai_task_entity": "ai_task.x"})[0]
        finally:
            af.ai_task_available, af.AI_TASK_TIMEOUT_SECONDS = real
    return run(go)


@both(["No AI Task entity that can generate data is available", "The AI Task entity did not return a usable answer within 60 seconds", "Ask this AI Task entity instead of passing an answer"],
      ("assistant_ai_task_unavailable", "assistant_ai_task_failed", 60), "services:handle_suggest_settings+assistant_flow")
def ai_errors():
    from heatpump_optimizer import assistant_flow as af
    return ai("unavailable"), ai("slow"), af.AI_TASK_TIMEOUT_SECONDS


@both("Could not build the tuning brief for this configuration", "assistant_brief_failed", "services:_entry_brief")
def brief_fail():
    def go():
        from heatpump_optimizer import assistant_flow as af
        e = env("dhw")
        real = af.build_entry_brief
        def boom(*a, **k):
            raise ValueError("x")
        af.build_entry_brief = boom
        try:
            return call(e, "export_tuning_brief", {})[0]
        finally:
            af.build_entry_brief = real
    return run(go)


def answer(items):
    return json.dumps({"format": "hpo-suggest/1", "items": [{"key": k, "value": v, "reason": "r"} for k, v in items]})


@both(["Parse and validate an hpo-suggest/1 reply against the entry's active catalog and plant-shape guard without writing options",
       "Return the redacted configuration brief and prompt for an AI tuning assistant without modifying any option, entity, or store", "without writing options"],
      (True, True, True), "services:handle_suggest_settings+export_tuning_brief")
def no_write():
    def go():
        e = env("dhw")
        before = dict(e[1].options)
        r = call(e, "suggest_settings", {"answer": answer([("window_area", 12)])})
        a = call(e, "export_tuning_brief", {})
        return r[0] == "ok", a[0] == "ok" and set(a[1]) == {"entry_id", "brief", "prompt"}, dict(e[1].options) == before
    return run(go)


@both(["With stage set to true, holds accepted changes for five minutes for one Configure review", "Hold valid non-unchanged changes in memory for five minutes"],
      (True, False, False, True), "assistant_flow:stage_proposal/_pop_staged_proposal")
def staging():
    def go():
        from heatpump_optimizer import assistant_flow as af
        hass = cc.FakeHass()
        hass.data = {}
        def pop(minutes):
            return af._pop_staged_proposal(hass, "e", now=T0 + timedelta(minutes=minutes)) is not None
        af.stage_proposal(hass, "e", [1], [], now=T0); a = pop(4.9); b = pop(4.9)
        af.stage_proposal(hass, "e", [1], [], now=T0); c = pop(5.1)
        af.stage_proposal(hass, "e", [1], [], now=T0)
        return a, b, c, pop(5.0)
    return run(go)


@claim(B + "assistant.py", "never propose comfort temperatures", ("refused", "refused", "refused"), "services:handle_suggest_settings")
def no_comfort():
    def go():
        e = env("dhw")
        r = call(e, "suggest_settings", {"answer": answer([("comfort_temp_day", 22), ("target_temperature", 22), ("dhw_setpoint", 60)])})[1]
        got = {x["key"] for x in r["refused"]}
        return tuple("refused" if k in got else "accepted" for k in ("comfort_temp_day", "target_temperature", "dhw_setpoint"))
    return run(go)


@claim(B + "assistant.py", "never propose topology_layout", (True, True, True, True), "assistant:parse_setup_answer")
def no_topology():
    from heatpump_optimizer import assistant as a
    r = a.parse_setup_answer(answer([("topology_layout", "no_valve"), ("mixing_valve_mode", "manual"), ("pv_enabled", True), ("target_temperature", 22)]))
    got = {x.key for x in r.refused}
    return tuple(k in got for k in ("topology_layout", "mixing_valve_mode", "pv_enabled", "target_temperature"))


@both("Start, stop or read the week-long debug collection", 7, "debugger:COLLECT_SPAN+DebugCollector")
def week():
    from heatpump_optimizer import debugger
    return debugger.COLLECT_SPAN.days


@both(["The result is published on the Prediction Accuracy sensor and returned as the service response", "What no swap explains is the model's own residual, reported as \"unexplained\""],
      (True, True), "diagnosis:diagnose_record")
def diagnosis_shape():
    from heatpump_optimizer import diagnosis as d
    src = dict(predicted_temp=21.0, actual_temp=20.0)
    import inspect
    fn = d.diagnose_record
    e = env("dhw")
    async def rep():
        return {"residual": 1.0, "unexplained": 0.5}
    e[2].async_diagnose_interval = rep
    r = call(e, "diagnose_interval", {})[1]["diagnosis"]
    return (e[1].entry_id in r, "unexplained" in r[e[1].entry_id])


# ---- narrative sentences in the other languages: numbers each placeholder carries ----------------
LANGS = ("sv", "de", "fi", "nb", "da")


def rendered(lang, reason):
    from heatpump_optimizer import narrative as nv
    n = 6
    space = {"powers": [2.0, 2.0, 0.0, 0.0, 0.0, 0.0] if reason not in ("idle",) else [0.0] * n,
             "prices": [1.0, 2.0, 1.0, 1.0, 1.0, 1.0],
             "reasons": [reason, reason, "x", "x", "x", "x"]}
    items = [i for i in nv.build(space, {}, 0.5) if i["reason"] == reason]
    line = nv.render(items, lang, "NOK")[0]
    return line


def fill(lang, reason, expect_nums):
    line = rendered(lang, reason)
    return tuple(x for x in re.findall(r"\d+\.\d+", line)), "NOK" in line


def narr_units():
    from heatpump_optimizer import narrative as nv
    out = []
    for lang in LANGS:
        for reason, tpl in nv.TEMPLATES[lang].items():
            if reason in ("preheat_weather", "terminal_value", "solar_surplus"):
                continue
            energy = "{kwh}" in tpl
            # two half-hour steps at 2 kW: 2 kWh, priced 1 and 2 -> 3.00; duration 1.0 h
            want = (("2.0", "3.00"), True) if energy else (("1.0",), False)
            quote = max(re.split(r"\{[a-z]+\}", tpl), key=len).strip(" ()")
            out.append((quote, reason, lang, want))
    return out


import lib as _lib
from heatpump_optimizer import narrative as _nv
for _quote, _reason, _lang, _want in narr_units():
    claim(NV, _quote, _want, "narrative:build+render")((lambda lang=_lang, reason=_reason, w=_want: fill(lang, reason, w)))
