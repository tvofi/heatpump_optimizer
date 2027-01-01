"""D6-s10 s5: Finnish UI sentences and docs/architecture.md sentences of /root/work/s5.txt."""
import asyncio, contextlib, json, logging, os, sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace as NS

import numpy as np
import probelib
from probelib import check

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, "dev/audit/harnesses", "tests"]
_n = len(probelib.CHECKS)
import b5, b6  # noqa: E402,E401  reuse already-verified check functions
OLD, probelib.CHECKS[_n:] = probelib.CHECKS[_n:], []
_m = len(probelib.CHECKS)
import b2  # noqa: E402
B2, probelib.CHECKS[_m:] = probelib.CHECKS[_m:], []
import r12_d6_coordinator_claims as H  # noqa: E402
from harness import FakeEntry, FakeHass, FakeState  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402
from homeassistant.config_entries import ConfigEntryState  # noqa: E402
import heatpump_optimizer as pkg  # noqa: E402  the copy the harness builds coordinators from
from heatpump_optimizer import (  # noqa: E402
    accuracy, assistant_flow, boost, const as c, coordinator as co, debugger, dhw_schedule as ds, emitters,
    manual_plan, presets, quiet_windows, repairs, services as svc, setup_check, setup_history, setup_page,
    snapshots, thermal_model as tm,
)
logging.disable(logging.CRITICAL)
NOW = H.NOW
run = asyncio.run
ROOT = Path(c.__file__).parent
FI = json.loads((ROOT / "translations" / "fi.json").read_text())
FID = "translations/fi.json#"
A = "docs/architecture.md#"


def reuse(uid, unit, fact, pool=None):
    got = [(f, k, fn) for u, f, k, fn in (pool or OLD) if u == unit and f == fact]
    assert got, (unit, fact)
    f, k, fn = got[0]
    check(uid, f, fn, kind=k)


@contextlib.contextmanager
def frozen():
    z = dt_util.DEFAULT_TIME_ZONE
    dt_util.DEFAULT_TIME_ZONE = timezone.utc
    dt_util.freeze(NOW)
    try:
        yield
    finally:
        dt_util.freeze(None)
        dt_util.DEFAULT_TIME_ZONE = z


@contextlib.contextmanager
def patched(obj, **kw):
    old = {k: getattr(obj, k) for k in kw}
    for k, v in kw.items():
        setattr(obj, k, v)
    try:
        yield
    finally:
        for k, v in old.items():
            setattr(obj, k, v)


def call(hass, name, data):
    return run(hass.services.async_call(c.DOMAIN, name, dict(data), blocking=True, return_response=True))


def seed(preset="dhw", over=None, states=None, solve=False):
    hass, entry, coord = H._seed_coordinator(preset, over, states)
    svc.async_register_services(hass)
    if solve:
        run(coord._update_current_state())
        coord.data = run(coord._async_update_data())
    return hass, entry, coord


def two(preset="dhw", states=None):
    hass, e1, c1 = H._seed_coordinator(preset, None, states)
    _h, e2, _c = H._seed_coordinator(preset)
    e2.entry_id = e1.entry_id + "_b"
    c2 = co.HeatPumpOptimizerCoordinator(hass, e2)
    e2.runtime_data = c2
    hass.config_entries.entries.append(e2)
    svc.async_register_services(hass)
    return hass, [e1, e2]


# ---------------- set-up check ----------------
def ev(**kw):
    return setup_check.Evidence(**{"c": {}, "entity": {}, **kw})


def arr(v, n=40):
    return np.full(n, float(v))


def ev_power(kw):
    return ev(kw=arr(kw), max_kw=5.0, heater_unseen=False, entity={"power": "sensor.p"})


def ev_same_sensor(other="sensor.a"):
    return ev(entity={"buffer": "sensor.a", "hot_water": other})


def ev_same_water(d):
    return ev(c={"loop_return": arr(35), "pump_return": arr(35 + d), "indoor": arr(20)},
              entity={"loop_return": "sensor.l", "pump_return": "sensor.r"}, kw=arr(2.0), cooling=arr(0.0), apart_return=True)


def ev_tank(t):
    return ev(c={"hot_water": arr(t)}, entity={"hot_water": "sensor.t"}, hot_water_min_c=45.0, tank_kept=np.ones(40, bool))


def repairs_run(hass, entry, evidence):
    async def fake(_h, _e):
        return evidence
    with patched(setup_history, async_evidence=fake):
        run(setup_history.async_repairs(hass, entry))
    return setup_history._raised(hass, entry.entry_id)


def page_rows(evidence):
    async def fake(_h, _e):
        return evidence, setup_check_live
    flow = NS(hass=FakeHass(), _entry=FakeEntry(), _current={})
    flow.async_show_form = lambda **k: k
    step = setup_page.check_step((), (), lambda *a: ({}, {}))
    with patched(setup_history, async_check_inputs=fake):
        shown = run(step(flow))["description_placeholders"]
    return "\n".join(str(v) for v in shown.values())


setup_check_live = setup_history.LiveFigures()


def lifecycle(bad, good, rule):
    h, e = FakeHass(), FakeEntry(entry_id="sc_" + rule)
    first = {k for k in repairs_run(h, e, bad)}
    assert any(rule == v.rule and v.key in first for v in setup_check.review(bad)), (rule, first)
    mine = {v.key for v in setup_check.review(bad) if v.rule == rule}
    after = repairs_run(h, e, good)
    return not (mine & after)


def shows_all(bad):
    text = page_rows(bad)
    verdicts = setup_check.review(bad)
    return len(verdicts) > 1 and sum(1 for ln in text.splitlines() if ln.startswith("- ")) >= len(verdicts)


SC = (("b2ad6f892a.5", "power", ev_power(7), ev_power(5), None),
      ("b2ad6f892a.6", "same_sensor", ev_same_sensor(), ev_same_sensor("sensor.b"), "404332f15f.6"),
      ("b2ad6f892a.7", "same_water", ev_same_water(0.3), ev_same_water(5), "404332f15f.7"),
      ("b2ad6f892a.8", "tank_level", ev_tank(25), ev_tank(44), "404332f15f.8"))
for uid, rule, bad, good, nothing in SC:
    check(FID + uid, f"{rule}: the options page lists a row for every verdict", lambda bad=bad: shows_all(bad))
    check(FID + uid, f"{rule}: the repair is cleared once the readings fit", lambda b=bad, g=good, r=rule: lifecycle(b, g, r))
    if rule != "same_sensor":
        check(FID + uid, f"{rule}: the repair is cleared once the entry it reads is changed",
              lambda b=bad, r=rule: lifecycle(b, ev(c=b.c, entity={k: v + "_new" for k, v in b.entity.items()}, **(
                  {"kw": None, "max_kw": 5.0} if r == "power" else {})), r))
    else:
        check(FID + uid, f"{rule}: the repair is cleared once the entry it reads is changed",
              lambda b=bad, r=rule: lifecycle(b, ev_same_sensor("sensor.z"), r))
    if nothing:
        def _untouched(bad=bad, rule=rule):
            h, e = FakeHass(), FakeEntry(data={"a": 1}, entry_id="n_" + rule)
            raised = repairs_run(h, e, bad)
            return bool(raised) and dict(e.data) == {"a": 1} and not e.options
        check(FID + nothing, f"{rule}: raising the notice writes nothing to the entry", _untouched)


def _tank_value():
    h = np.r_[np.full(30, 25.0), np.full(30, 60.0)]
    kept = np.r_[np.ones(30, bool), np.zeros(30, bool)]
    v = next(setup_check.tank_level(ev(c={"hot_water": h}, entity={}, hot_water_min_c=45.0, tank_kept=kept)))
    return v.state == "question" and v.value == -20.0


check(FID + "292ef45351", "value is the median tank-minus-minimum over the asked hours only", _tank_value)


def _loop_optional():
    h, e, _c = seed()
    key = next(k for k, r in setup_check.ROLES.items() if r == "loop_return")
    call(h, "assign_entity", {"key": key, "entity_id": ""})
    return e.options[key] is None


check(FID + "f152b4510d", "the loop sensor field can be left empty (cleared)", _loop_optional)

# ---------------- repair fix flows ----------------
check(FID + "acb727c017", "an unknown emitter kind is planned as radiators, its size ignored",
      lambda: bool(_unknown_emitter()))


def _unknown_emitter():
    def params(kind, size):
        rows = [{"kind": kind, "size": size}] if size else [{"kind": kind}]
        return tm.ThermalParameters.from_config({c.CONF_ZONE_EMITTERS: {"house": rows}, c.CONF_LOWER_EMITTER: "radiators"})
    base = params("radiators", None)
    unk = params("fancy", 12.0)
    return emitters.unknown_kinds({c.CONF_ZONE_EMITTERS: {"house": [{"kind": "fancy", "size": 12.0}]}}) and unk == base


reuse(FID + "cbe4dcff3a", "O/building/§/combi/dd/combi_store", "layered: lower part not warmed; not-clearly-different share warms it", B2)
reuse(FID + "cbe4dcff3a", "issues/combi_store_layered/fix_flow/step/confirm/D", "until answered the store is planned as layered")


def _labels_match():
    text = FI["issues"]["combi_store_layered"]["fix_flow"]["step"]["confirm"]["data_description"]["combi_store"]
    opts = {}
    def walk(n):
        if isinstance(n, dict):
            for k, v in n.items():
                if k == "combi_store" and isinstance(v, dict) and "options" in v:
                    opts.update(v["options"])
                walk(v)
    walk(FI.get("selector", {}))
    walk(FI["issues"]["combi_store_layered"])
    return opts[c.COMBI_STORE_LAYERED] in text and opts[c.COMBI_STORE_UNIFORM] in text


check(FID + "241dd7fe94", "the selector carries the two labels the help quotes", _labels_match)


def _combi_invalid():
    def err(v):
        f = repairs.CombiStoreRepairFlow()
        f.hass, f.data = FakeHass(), {}
        f.async_show_form = lambda **k: k
        f.async_create_entry = lambda **k: {"done": 1}
        with patched(repairs.scenario_offer, target_hpo_entry=lambda h, d: NS(entry_id="e", data={}, options={})):
            return run(f.async_step_confirm({c.CONF_COMBI_STORE: v})).get("errors")
    f = repairs.CombiStoreRepairFlow()
    f.hass, f.data = FakeHass(), {}
    f.async_show_form = lambda **k: k
    with patched(repairs.scenario_offer, target_hpo_entry=lambda h, d: NS(entry_id="e", data={}, options={})):
        schema = run(f.async_step_confirm(None))["data_schema"]
    offered = next(iter(schema.schema.values())).config["options"]
    return err("zzz") == {c.CONF_COMBI_STORE: "combi_store_invalid"} and len(offered) == 3


check(FID + "86b2435f96", "a value outside the three types is refused with this error", _combi_invalid)


def _plan24():
    from heatpump_optimizer import sensor
    h, e, co_ = seed(solve=True)
    r = co_._optimization_result
    ents = []
    run(sensor.async_setup_entry(h, e, lambda new, *a: ents.extend(new)))
    s = next(x for x in ents if getattr(x, "_attr_translation_key", None) == "plan_space_heating")
    stamps = [datetime.fromisoformat(x["t"]) for x in s.extra_state_attributes["forecast"]]
    return co_._opt_config.horizon_hours == 24 and all(NOW - timedelta(hours=1) <= t < NOW + timedelta(hours=25) for t in stamps)


def _plan24_wrap():
    with frozen():
        return _plan24()


check(FID + "02d8c5fba4", "the space-heating plan sensor covers the next 24 h", _plan24_wrap)

# ---------------- actions ----------------


def _manual_run():
    got = []

    async def fake(coord):
        got.append(coord)
    h, e, co_ = seed("minimal")
    with patched(svc, async_optimize_now=fake):
        call(h, "run_optimization", {})
    return got == [co_]


check(FID + "f0f9405c44", "the action runs the optimization now", _manual_run)
reuse(FID + "213403af02", "services/set_away/D", "at least one of active/return_time required")
reuse(FID + "213403af02", "services/set_away/D", "turning off clears the return time")
reuse(FID + "213403af02", "services/set_away/return_time/D", "time set while off is stored without turning away on")
check(FID + "213403af02", "active true turns the override on", lambda: b5._away([{"active": True}]).override_active is True)
reuse(FID + "b440d318cd", "services/set_away/return_time/D", "empty clears; omitted keeps")


def boosts(data_list, entries):
    async def press(coord, write, **k):
        write.close() if hasattr(write, "close") else None
    seen = []
    h, es = two()
    real = boost.set_channel

    def setter(coord, channel, active, **kw):
        seen.append((coord.entry.entry_id, channel, active, kw.get("extend")))
        return None
    with patched(boost, set_channel=setter, press=press):
        for d in data_list:
            call(h, "set_boost", {**d, **({"entry_id": es[0].entry_id} if entries == "one" else {})})
    return seen, es


def _boost_ops():
    seen, es = boosts([{"channel": "dhw"}, {"channel": "space", "extend": 30}, {"channel": "dhw", "active": False}], "one")
    return [(x[1], x[2], x[3]) for x in seen] == [("dhw", True, None), ("space", True, timedelta(minutes=30)), ("dhw", False, None)] \
        and {x[0] for x in seen} == {es[0].entry_id}


check(FID + "d693561dde", "starts, extends and stops the dhw or space boost of the named pump", _boost_ops)
check(FID + "d693561dde", "acts on one heat pump (no entry_id, two pumps)", lambda: len({x[0] for x in boosts([{"channel": "space"}], "all")[0]}) == 1)


def _eight():
    st = boost.BoostState()
    st.set("dhw", True, NOW, duration=timedelta(minutes=480))
    for i in range(1, 12):
        st.extend("dhw", NOW + timedelta(minutes=30 * i), timedelta(minutes=480))
    return st.until["dhw"] - NOW == timedelta(hours=8) and boost.length_refused(timedelta(minutes=481))


check(FID + "64eda87307", "repeated extensions stop at start + 8 h", _eight)
reuse(FID + "c164dda09e", "services/set_boost/channel/D", "dhw/space accepted; all needs block true")
reuse(FID + "030a1b603c", "services/set_boost/extend/D", "not together with a duration")


def _block():
    def press(data):
        st = boost.BoostState()
        got = []

        async def p(coord, write, **k):
            pass

        def blk(coord, channel, active, **kw):
            got.append((channel, kw["duration"]))

        h, e, _c = seed("dhw")
        with patched(boost, set_block=blk, press=p):
            call(h, "set_boost", data)
        return got
    st = boost.BoostState()
    chans = []
    for ch in (boost.CHANNEL_ALL,):
        st.set(ch, True, NOW, block=True, duration=timedelta(minutes=45)) if False else None
    one = press({"channel": "space", "block": True})
    every = press({"channel": "all", "block": True, "duration": 45})
    return one == [("space", timedelta(hours=2))] and boost.BLOCK_HOURS == 2 and every == [("all", timedelta(minutes=45))]


check(FID + "8c2c8649e2", "single block is 2 h; channel all takes the given duration", _block)


def _block_all():
    got = []

    async def p(coord, write, **k):
        await write
    h, e, co_ = seed("dhw")
    with frozen(), patched(boost, press=p):
        call(h, "set_boost", {"channel": "all", "block": True, "duration": 45})
        st = boost.held_for(co_)
        blocked = set(st.blocked)
        call(h, "set_boost", {"channel": "all", "block": True, "extend": 15})
    return blocked == {"space", "dhw"}


check(FID + "8c2c8649e2", "channel all blocks the space and hot-water channels together", _block_all)


def _cool_block():
    st = boost.BoostState()
    st.set(boost.CHANNEL_SPACE, True, NOW, block=True, duration=timedelta(minutes=45))
    st.set(boost.CHANNEL_DHW, True, NOW, block=True, duration=timedelta(minutes=45))
    return boost.supply_link(st, None, cooling=True, switch_on=True, now=NOW) is False


def _cool_unswitched():
    from heatpump_optimizer import pump_arbiter, switch
    with patched(pump_arbiter, cooling_mode=lambda i, *a: object(), supply_switch=lambda i: None):
        return not switch._cooling_unswitched(NS())


check(FID + "8c2c8649e2", "with a supply switch, a full block switches a cooling pump off", _cool_block)
check(FID + "8c2c8649e2", "channel all stops cooling also on a pump with no readable supply switch", _cool_unswitched)
check(FID + "8c2c8649e2", "duration 15..480 bounds apply",
      lambda: boost.length_refused(timedelta(minutes=14)) and boost.length_refused(timedelta(minutes=481)) and not boost.length_refused(timedelta(minutes=15)))


def _mode():
    got = []

    async def sm(self, mode, **k):
        got.append(mode)
    h, e, _c = seed("minimal")
    with patched(co.HeatPumpOptimizerCoordinator, async_set_mode=sm):
        call(h, "set_mode", {"mode": "economy"})
    return got == ["economy"]


check(FID + "246bb6690e", "set_mode sets the coordinator's mode", _mode)

# ---------------- thermal parameters ----------------


def P(**kw):
    return tm.ThermalParameters.from_config(kw)


def step(p, *, room=20.0, slab=20.0, out=0.0, power=0.0, dt=0.05):
    m = tm.ThermalModel(p)
    s = tm.ThermalState(room_temperature=room, slab_temperature=slab, outdoor_temperature=out)
    return m.simulate_step(s, power, out, 0.0, 0.0, 0.0, dt)


def _mass_unit():
    # slab 10 K above the room, room = outdoor: dT_room * C_room / dt = k * 10
    p = P(house_thermal_mass=10.0, slab_heat_transfer=0.5, internal_gains=0.0)
    base = step(p, slab=20.0, out=20.0).room_temperature
    hot = step(p, slab=30.0, out=20.0).room_temperature
    return abs((hot - base) * 10.0 / 0.05 - 5.0) < 0.15


check(FID + "384d1aa291", "a 5 kW inflow raises a 10 kWh/°C house by 0.5 °C per hour", _mass_unit)


def _mass_slower():
    a = step(P(house_thermal_mass=5.0), out=-15.0, dt=1.0).room_temperature
    b = step(P(house_thermal_mass=40.0), out=-15.0, dt=1.0).room_temperature
    return 20.0 - a > 2 * (20.0 - b) > 0


check(FID + "92329b25ec", "a larger thermal mass cools more slowly", _mass_slower)


def _per_m2():
    r = presets.derive(presets.BuildingPreset(structure=presets.STRUCTURE_TIMBER_SLAB, heated_area_m2=100.0))
    r2 = presets.derive(presets.BuildingPreset(structure=presets.STRUCTURE_TIMBER_CRAWLSPACE, heated_area_m2=100.0))
    return r["house_thermal_mass"] == r2["house_thermal_mass"] == 2.0 and r["slab_thermal_mass"] > r2["slab_thermal_mass"] + 4


check(FID + "a3143a0091", "timber preset: 0.02 kWh/°C per m² house mass; heavy floor goes to slab_thermal_mass", _per_m2)


def _u_unit():
    m = tm.ThermalModel(P(house_heat_loss_coefficient=0.2))
    return abs(m.effective_heat_loss_coefficient(m.params.house_heat_loss_base) - 0.2) < 1e-9


check(FID + "3d282a3c5c", "the entered figure is the loss used in kW per °C", _u_unit)
check(FID + "e73bf0c389", "a smaller coefficient loses less heat",
      lambda: step(P(house_heat_loss_coefficient=0.05), out=-15.0, dt=1.0).room_temperature
      > step(P(house_heat_loss_coefficient=0.5), out=-15.0, dt=1.0).room_temperature)


def _slab_k():
    def flow(k):
        p = P(slab_heat_transfer=k, house_thermal_mass=10.0)
        return (step(p, slab=30.0, out=20.0).room_temperature - step(p, out=20.0).room_temperature) * 10.0 / 0.05
    return abs(flow(0.2) - 2.0) < 0.1 and abs(flow(0.8) - 8.0) < 0.4


check(FID + "a845119312", "heat from slab to room is coefficient (kW/°C) times their difference", _slab_k)
check(FID + "064f6cb8a0", "volume in litres sets the tank's thermal mass (200 l = 0.23 kWh/°C)",
      lambda: abs(P(dhw_tank_volume=200).dhw_tank_thermal_mass - 200 * 4.186 / 3600) < 0.003)
check(FID + "98b49485b3", "the entered value is the tank set-point the model charges to",
      lambda: P(dhw_setpoint=57, dhw_tank_volume=200).dhw_tank_setpoint == 57)


def _dhw_rate():
    p = P(dhw_cooling_rate=0.6, dhw_tank_volume=200)
    per_h = p.dhw_tank_heat_loss_coefficient * (45 - 20) / p.dhw_tank_thermal_mass
    return abs(per_h - 0.6) < 1e-6


check(FID + "40b9337f62", "the rate is the °C/h a 45 °C tank loses in 20 °C surroundings", _dhw_rate)


def _buf_rate():
    p = P(buffer_cooling_rate=0.8, buffer_tank_volume=200, mixing_valve_mode="manual")
    return abs(p.buffer_tank_heat_loss_coefficient * 25 / p.buffer_tank_thermal_mass - 0.8) < 1e-6


check(FID + "e2c78de829", "the rate is the °C/h lost at 25 °C above ambient", _buf_rate)
reuse(FID + "66994aad0f", "services/set_thermal_parameters/dhw_schedule_enabled/D", "schedule binds the windows only when on; off leaves no window restriction")
check(FID + "f69fa4b2cf", "comma-separated 24 h frames parse into the availability windows",
      lambda: [(w[0], w[1]) if isinstance(w, tuple) else (w.start, w.end) for w in ds.parse_windows("06:00-08:00, 17:00-22:00")] == [(6, 8), (17, 22)])
reuse(FID + "eb394ba3c7", "services/set_thermal_parameters/wind_sensitivity_factor/D", "0.15 means 15% more loss per m/s")
reuse(FID + "9daede0948", "services/set_thermal_parameters/wind_sensitivity_factor/D", "0.15 means 15% more loss per m/s")


def _rain():
    m = tm.ThermalModel(P(rain_heat_loss_multiplier=1.5))
    dry = m.effective_heat_loss_coefficient(1.0, 0.0, 0.0)
    return abs(m.effective_heat_loss_coefficient(1.0, 0.0, 2.0) / dry - 1.5) < 1e-9 and m.effective_heat_loss_coefficient(1.0, 0.0, 0.05) == dry


check(FID + "aced2ba9c1", "rain multiplies the loss by the factor", _rain)
reuse(FID + "f3fcd2cfc3", "services/set_thermal_parameters/ecl110_pid_time_constant_hours/D", "lower time constant reacts faster")

for suffix in ("", ".1", ".2"):
    u = FID + "37cff62348" + suffix
    reuse(u, "services/simulate_plan/silent_mode_power_fraction/D", "a measured silent ceiling replaces the fraction")
    reuse(u, "issues/quiet_silent_not_enforced/D", "raised with a non-switch control, not with a switch or without silent rows")
    check(u, "the pump's night schedule also counts as a control (no notice)",
          lambda: quiet_windows.silent_unenforceable({c.CONF_QUIET_SILENT_WINDOWS: "22:00-06:00"}, lambda e: None) is True
          and _gchv_counts())
    check(u, "the plan caps electrical power inside the silent rows", lambda: _silent_solve())


def _gchv_counts():
    usable = lambda **k: True
    with patched(quiet_windows, gchv_schedule_ready=lambda *a, **k: True, gchv_fits_pump=lambda *a: True):
        return not quiet_windows.silent_unenforceable({c.CONF_QUIET_SILENT_WINDOWS: "22:00-06:00"}, lambda e: None)


_CACHE = {}


def solved(key, over=None):
    if key not in _CACHE:
        with frozen():
            _CACHE[key] = seed("dhw", over, solve=True)[2]._optimization_result
    return _CACHE[key]


def _in(r, lo, hi):
    return np.array([lo <= t.hour < hi for t in r.timestamps])


def _silent_solve():
    base = solved("base")
    r = solved("silent", {c.CONF_QUIET_SILENT_WINDOWS: "00:00-04:00", c.CONF_SILENT_MODE_FRACTION: 0.6,
                          c.CONF_HEAT_PUMP_SWITCH_ENTITY: "switch.p", "heat_pump_capacity_limited_entity": "switch.q"})
    total = np.array(r.power_schedule) + np.array(r.dhw_power_schedule)
    base_total = np.array(base.power_schedule) + np.array(base.dhw_power_schedule)
    m = _in(r, 0, 4)
    return bool(base_total[m].max() > 3.01 and total[m].max() <= 0.6 * 5.0 + 1e-6)


for suffix in ("", ".1", ".2"):
    check(FID + "7a78491c66" + suffix, "an empty string stores no silent rows",
          lambda: svc._quiet_schedule_fields({"quiet_silent_windows": ""}).get("quiet_silent_windows") == ""
          and not quiet_windows.silent_rows(""))

OFF = {c.CONF_QUIET_OFF_WINDOWS: "00:00-04:00"}


def _off_nothing():
    base, r = solved("base"), solved("off", OFF)
    m = _in(r, 0, 4)
    return bool(sum(np.array(base.power_schedule)[m]) > 1 and sum(np.array(r.power_schedule)[m]) == 0
                and sum(np.array(r.dhw_power_schedule)[m]) == 0)


def _off_preheat():
    base, r = solved("base"), solved("off", OFF)
    first = next(i for i, t in enumerate(r.timestamps) if t.hour == 0)
    return bool(sum(r.power_schedule[:first]) > sum(base.power_schedule[:first]) + 0.5)


for suffix in ("", ".1", ".2"):
    check(FID + "90a93262cc" + suffix, "no space heating and no hot water planned inside an Off window", _off_nothing)
    check(FID + "6b9c72a817" + suffix, "the example 'weekend 23:00-07:00' parses as a quiet schedule",
          lambda: svc._quiet_schedule_fields({"quiet_off_windows": "weekend 23:00-07:00"}).get("quiet_off_windows", "").startswith("weekend"))
    check(FID + "c8d049404f" + suffix, "more space heating is planned before an Off window than without it", _off_preheat)

check(FID + "233077d1fd.2", "fraction 1.0 leaves the nameplate power as the cap",
      lambda: quiet_windows.silent_cap_kw({"silent_mode_power_fraction": 1.0}, lambda e: None, 5.0) is None)
check(FID + "81b78968aa", "1.0 caps nothing; leaving the field out prices the stored fraction", lambda: _frac())


def _frac():
    stored = {"silent_mode_power_fraction": 0.7}
    u = svc._quiet_schedule_fields({})
    return quiet_windows.silent_cap_kw({"silent_mode_power_fraction": 1.0}, lambda e: None, 5.0) is None \
        and "silent_mode_power_fraction" not in u \
        and quiet_windows.silent_cap_kw({**stored, **u}, lambda e: None, 5.0) == 3.5


# ---------------- entry_id ----------------


def thermal_two(data_extra):
    h, es = two()
    got = []

    async def sp(self, params, *a, **k):
        got.append(self.entry.entry_id)
    names = [n for n in dir(co.HeatPumpOptimizerCoordinator) if n.startswith("async_") and "thermal" in n]
    with patched(co.HeatPumpOptimizerCoordinator, **{n: sp for n in names}):
        call(h, "set_thermal_parameters", {"dhw_setpoint": 53, **({"entry_id": es[0].entry_id} if data_extra else {})})
    return got, es


def assign_two(data_extra):
    h, es = two(states={"sensor.x": "30"})
    es[1].data = {**es[1].data, "heat_pump_switch_entity": "switch.other", "indoor_temp_entity": "sensor.other"}
    call(h, "assign_entity", {"key": c.CONF_BUFFER_TANK_TEMP_ENTITY, "entity_id": "sensor.x",
                              **({"entry_id": es[0].entry_id} if data_extra else {})})
    return [e.entry_id for e in es if c.CONF_BUFFER_TANK_TEMP_ENTITY in e.options], es


def topo_two(data_extra):
    h, es = two()
    call(h, "apply_topology", {"positions": {"heat_pump": [1, 2]}, **({"entry_id": es[0].entry_id} if data_extra else {})})
    return [e.entry_id for e in es if c.CONF_TOPOLOGY_POSITIONS in e.options], es


for uid, fn in (("2184bd7cbc", thermal_two), ("2184bd7cbc.1", assign_two), ("2184bd7cbc.2", topo_two)):
    check(FID + uid, "entry_id restricts the change to that pump", lambda fn=fn: (lambda g, es: g == [es[0].entry_id])(*fn(True)))
for uid, fn in (("dbddba2de3.1", thermal_two), ("dbddba2de3.2", assign_two), ("dbddba2de3.3", topo_two)):
    check(FID + uid, "omitted entry_id applies to every pump", lambda fn=fn: (lambda g, es: sorted(g) == sorted(e.entry_id for e in es))(*fn(False)))

# ---------------- simulate / apply ----------------


def _simulate(data):
    with frozen():
        h, e, co_ = seed("dhw", solve=True)
        before = (dict(e.data), dict(e.options), list(co_._optimization_result.power_schedule))
        r = list(call(h, "simulate_plan", data)["results"].values())[0]
        return r, before == (dict(e.data), dict(e.options), list(co_._optimization_result.power_schedule))


_SIM = {}


def sim():
    if not _SIM:
        _SIM["r"] = _simulate({"target_temp": 23.0, "wood_type": "birch", "wood_packing": "loose", "wood_price_sek_m3": 900,
                               "wood_furnace_efficiency": 75, "wood_slots": [{"start": NOW.isoformat(), "end": (NOW + timedelta(hours=1)).isoformat(), "liters": 40}]})
    return _SIM["r"]


check(FID + "fa8b6a41cd", "a what-if is priced and the live plan and entry stay untouched", lambda: sim()[0]["simulated_cost"] > 0 and sim()[1])
check(FID + "b0c0d8655c", "answer carries simulated minus live-plan cost",
      lambda: abs(sim()[0]["cost_delta"] - (sim()[0]["simulated_cost"] - sim()[0]["baseline_cost"])) < 0.02)
check(FID + "e6026d9ae6", "target_temp changes what is priced", lambda: _simulate({"target_temp": 23.0})[0]["simulated_cost"] > _simulate({"target_temp": 19.0})[0]["simulated_cost"])
check(FID + "67f18d8efa", "dhw_setpoint lands on the shadow tank only",
      lambda: (lambda sc, sp, cfg, p: sp.dhw_setpoint == 60 and p.dhw_setpoint == 55.0)(*b5._scratch(dhw_setpoint=60)))
check(FID + "baa82e9772", "wood slots are priced and nothing is written to the entry", lambda: sim()[0]["wood_sek"] > 0 and sim()[1])
check(FID + "28c39caf8c", "efficiency in percent changes the what-if wood cost inversely",
      lambda: _wood_pct() and _wood(20) > _wood(90))


def _wood(eff):
    return _simulate({"wood_type": "birch", "wood_packing": "loose", "wood_price_sek_m3": 900, "wood_furnace_efficiency": eff,
                      "wood_slots": [{"start": NOW.isoformat(), "end": (NOW + timedelta(hours=3)).isoformat(), "liters": 100}]})[0]["simulated_cost"]


def _wood_pct():
    return not b5.valid("simulate_plan", {"wood_furnace_efficiency": 0.75}) and b5.valid("simulate_plan", {"wood_furnace_efficiency": 75})


def _night():
    from heatpump_optimizer import optimizer as o
    cfg = o.OptimizationConfig.from_mapping({"day_start_hour": 6, "day_end_hour": 20, "comfort_temp_day": 21.0, "comfort_temp_night": 18.0})
    t = cfg.comfort_target if hasattr(cfg, "comfort_target") else None
    from heatpump_optimizer import comfort_band
    f = getattr(cfg, "get_comfort_temp", None)
    return f(19.5) == 21.0 and f(20.0) == 18.0


for uid in ("8087c4e39d", "8087c4e39d.1"):
    check(FID + uid, "from day_end_hour the night temperature applies", _night)
reuse(FID + "c8bea0eaf9", "services/apply_schedule/D", "writes entry options")
check(FID + "f5b896708a", "comfort_temp_day is the target in the day, not at night",
      lambda: _day_target())


def _day_target():
    from heatpump_optimizer import optimizer as o
    cfg = o.OptimizationConfig.from_mapping({"day_start_hour": 6, "day_end_hour": 20, "comfort_temp_day": 22.5, "comfort_temp_night": 18.0})
    return cfg.get_comfort_temp(12.0) == 22.5 and cfg.get_comfort_temp(2.0) == 18.0


check(FID + "db57a1af74", "dhw_min_temperature is the floor the model requires inside windows",
      lambda: b5._dhwmin(47))

# ---------------- assign / topology ----------------


def _same_write():
    from heatpump_optimizer import setup_slots
    h, e, _c = seed(states={"sensor.x": "30"})
    call(h, "assign_entity", {"key": c.CONF_BUFFER_TANK_TEMP_ENTITY, "entity_id": "sensor.x"})
    return e.options[c.CONF_BUFFER_TANK_TEMP_ENTITY] == "sensor.x"


def _reloads(service, data):
    h, e, co_ = seed(states={"sensor.x": "30"})
    call(h, service, data)
    run(pkg.async_update_options(h, e))
    return h.config_entries.reloaded == [e.entry_id]


check(FID + "949aae4301", "after assign_entity the options listener reloads", lambda: _reloads("assign_entity", {"key": c.CONF_BUFFER_TANK_TEMP_ENTITY, "entity_id": "sensor.x"}))
check(FID + "949aae4301.1", "after apply_topology the options listener reloads", lambda: _reloads("apply_topology", {"positions": {"heat_pump": [1, 2]}}))
check(FID + "949aae4301.2", "after apply_schedule the options listener reloads", lambda: _reloads("apply_schedule", {"dhw_windows": "06:00-07:00"}))


def _manual_valve():
    def target(**kw):
        return tm.ThermalParameters.from_config({"mixing_valve_mode": "manual", "max_temperature": 23.0, **kw}).mixing_valve_target
    return target(mixing_valve_target=21.0) == 21.0


check(FID + "ae14d03244", "the entered set-point is the valve target with no target sensor", _manual_valve)
reuse(FID + "8ea1ffb536", "issues/valve_target_above_comfort/D", "target 0 means the top of the comfort band")
reuse(FID + "ed4c492a71", "services/apply_topology/positions/D", "positions stored as [x,y] floats")
check(FID + "ed4c492a71", "the chosen layout is stored",
      lambda: b5._apt_opts({"layout": _own_layout()}, "dhw")[c.CONF_TOPOLOGY_LAYOUT] == _own_layout())


def _own_layout():
    return tm.ThermalParameters.from_config(H.PRESETS["dhw"]).topology_layout


def _dhw_switch():
    from heatpump_optimizer import setup_slots, topology
    off = b5._apt_opts({"dhw": False}, "dhw")
    on = b5._apt_opts({"dhw": True}, "minimal")
    return off[c.CONF_DHW_ENABLED] is False and on[c.CONF_DHW_ENABLED] is True \
        and tm.ThermalParameters.from_config({**H.PRESETS["dhw"], **off}).dhw_enabled is False


check(FID + "f09b21fc70", "dhw true/false is stored and switches the modelled tank", _dhw_switch)
reuse(FID + "1c36cf2090.1", "services/apply_topology/wood/D", "true/false written to the wood switch; omit leaves it")


def _omit(key):
    assert key in svc._PLUMBING_ANSWERS
    return key not in b5._apt_opts({"positions": {"heat_pump": [1, 2]}}, "dhw")


check(FID + "2c254cd2e3", "omitted tank_coupling writes nothing", lambda: _omit("tank_coupling"))
check(FID + "2c254cd2e3.1", "omitted pump_inlet writes nothing", lambda: _omit("pump_inlet"))
reuse(FID + "8043cdbbeb", "services/apply_topology/dhw_exchanger/D", "coil or jacket; only for a separate tank")
check(FID + "c027fcc511", "omitted dhw_exchanger writes nothing", lambda: _omit("dhw_exchanger"))


def _apply_vs_sim():
    h, e, _c = seed()
    before = dict(e.options)
    call(h, "apply_schedule", {"comfort_temp_day": 22.0})
    return e.options != before and e.options["comfort_temp_day"] == 22.0 and sim()[1]


check(FID + "48f6ef66f7", "apply_schedule keeps the value; simulate_plan writes nothing", _apply_vs_sim)

# ---------------- manual plan ----------------


def applied(data):
    got = []

    async def ap(self, ov):
        got.append(ov)
        return {}
    h, e, _c = seed()
    with patched(co.HeatPumpOptimizerCoordinator, async_apply_manual_plan=ap):
        with frozen():
            call(h, "apply_manual_plan", data)
    return got[0], e


def _fixes():
    ov, e = applied({"space_slots": [{"start": NOW.isoformat(), "end": (NOW + timedelta(hours=1)).isoformat()}]})
    at = lambda h: ov.channel_pins("space", [NOW + timedelta(hours=h)])
    return at(0)[0] == manual_plan.PIN_ON and at(2)[0] == manual_plan.PIN_OFF and (at(21) is None or np.isnan(at(21)[0])) and not e.options


check(FID + "a2fe995256", "the slots are pinned on/off until expiry; no envelope setting is written", _fixes)


def _expiry():
    t = NOW + timedelta(hours=3)
    ov, _e = applied({"space_slots": [], "expires_at": t.isoformat()})
    return ov.expires_at == t and ov.state_at(t - timedelta(minutes=1), "auto") and ov.state_at(t + timedelta(minutes=1), "auto") is None


check(FID + "65d806b236", "the ISO time ends the override", _expiry)


def _default20():
    got = []
    for later in (0, 5):
        async def ap(self, ov):
            got.append(ov)
            return {}
        h, e, _c = seed()
        with patched(co.HeatPumpOptimizerCoordinator, async_apply_manual_plan=ap), frozen():
            dt_util.freeze(NOW + timedelta(hours=later))
            call(h, "apply_manual_plan", {"space_slots": []})
    return [o.expires_at for o in got] == [NOW + timedelta(hours=20), NOW + timedelta(hours=25)]


check(FID + "4fa8262bad", "default expiry is 20 h from each call", _default20)
check(FID + "3be25ef3af", "the 20 h window is shorter than the 24 h horizon",
      lambda: c.MANUAL_PLAN_WINDOW_HOURS < b5._horizon() == 24, kind="value")


# ---------------- snapshots ----------------


def snap(ring, at, bias=0.1, healthy=True, tag=1.0):
    ring.take(at, {"thermal_learning": {"house_heat_loss_scale": tag}}, {"temperature_bias": bias}, healthy)


def _latest_good():
    r = snapshots.SnapshotRing()
    snap(r, NOW - timedelta(days=28), tag=1.0)
    snap(r, NOW - timedelta(days=21), tag=1.1)
    snap(r, NOW - timedelta(days=14), healthy=False, tag=1.2)
    snap(r, NOW - timedelta(days=7), bias=2.0, tag=1.3)
    weekly = not r.due(NOW - timedelta(days=1)) and r.due(NOW)
    applied_to = []
    me = NS(_learned=NS(restore=lambda t: applied_to.append("thermal")), _dhw_learner=NS(apply_payload=lambda p: applied_to.append("dhw"), apply_draws=lambda p: applied_to.append("draws")),
            _price_learner=NS(adopt_model=lambda p: applied_to.append("price")), _comfort_learner=NS(configured_weight=5.0), _accuracy=None,
            _apply_comfort_weight=lambda: applied_to.append("comfort"), _ctx=NS(_config={}))
    from heatpump_optimizer import duty_switch, room_source
    with patched(co, without_swapped=lambda l, *a: l, learner_entities=lambda *a: (), _publish_params=lambda *a, **k: applied_to.append("defrost")), \
            patched(room_source, restore_learned=lambda *a: applied_to.append("room"), states_for=lambda s: None), \
            patched(duty_switch, restore_learned=lambda *a: applied_to.append("duty"), record_for=lambda s: None):
        co.HeatPumpOptimizerCoordinator._apply_learner_payloads(me, {k: {} for k in (
            "thermal_learning", "dhw_profile", "dhw_draws", "price_model", "comfort", "defrost", "room_source", "duty_switch")})
    return weekly and r.best_restore()["learners"]["thermal_learning"]["house_heat_loss_scale"] == 1.1 \
        and set(applied_to) == {"thermal", "dhw", "draws", "price", "comfort", "defrost", "room", "duty"}


check(FID + "30aa020f32", "newest healthy, in-band weekly snapshot restores every learner", _latest_good)


def _watchdog(healthy):
    with frozen():
        h, e, co_ = seed("minimal")
        ring = co_._snapshot_ring
        snap(ring, NOW - timedelta(days=10), tag=1.25)
        ring._bias_days, ring._streak_started = snapshots.BIAS_TRIP_DAYS - 1, (NOW - timedelta(days=4)).date().isoformat()
        ring._drift_inputs_healthy = True
        ring.due = lambda now: False
        co_._snapshots_loaded = True
        co_._learned.house_heat_loss_scale = 0.8
        co_._accuracy.temperature_bias = lambda *a: 2.0
        co_._inputs_unhealthy = lambda: None if healthy else "stale"
        run(co_._async_watch_learning_drift())
        return co_._learned.house_heat_loss_scale


check(FID + "141ef8f8e7", "drift alarm on healthy inputs restores by itself; on unhealthy inputs it does not",
      lambda: abs(_watchdog(True) - 1.25) < 1e-6 and abs(_watchdog(False) - 0.8) < 1e-6)


def _refit():
    def advice(alarm, days):
        from heatpump_optimizer import coordinator as cm
        got = []
        ring = NS(alarmed=alarm, best_restore=lambda: None)
        with patched(cm, heat_loss_refit=lambda *a, **k: got.append(1) or {"scale": 1.1}, _house_loss_terms=lambda p: (0.1, 5.0)):
            cm.restart_advice(ring, 1.0, None, NS(samples=[], evidence_since=None), 0.25)
        return bool(got)
    ok = advice(True, 3) and not advice(False, 3) and accuracy.REFIT_SETTLED_DAYS == 3
    h, e, co_ = seed("minimal")

    async def run_():
        co_._learned.house_heat_loss_scale = 1.0
        co_._learned.cop_samples = 7
        before = co_._learned.payload()
        with patched(co, model_restart_advice=lambda x: {"refit": {"scale": 1.2}}):
            call_ok = await co.async_adopt_heat_loss_refit(co_)
        after = co_._learned.payload()
        return call_ok and co_._learned.house_heat_loss_scale == 1.2 and after["cop_samples"] == before["cop_samples"]

    async def nop(*a, **k):
        return None
    co_.async_request_refresh = nop
    got = []

    async def adopt(x):
        got.append(1)
        return True
    with patched(svc, async_adopt_heat_loss_refit=adopt):
        call(h, "restore_learned_snapshot", {"source": "refit"})
    return ok and got == [1] and run(run_())


check(FID + "8929db9667", "source refit adopts only the heat-loss scale, offered while the alarm is raised", _refit)


def _refit_days():
    def refit(days):
        from heatpump_optimizer import accuracy as ac
        src = ac.heat_loss_refit
        return src
    from heatpump_optimizer.accuracy import REFIT_SETTLED_DAYS
    return REFIT_SETTLED_DAYS == 3.0


check(FID + "8929db9667", "three settled days of evidence are required", _refit_days, kind="value")


def factory(scope="both"):
    h, e, co_ = seed("dhw", {c.CONF_COMFORT_WEIGHT: 7.0})
    with frozen():
        ok = run(co.async_factory_reset(co_, scope))
    return h, e, co_, ok


def _undo():
    h, e, co_, ok = factory()
    ring = co_._snapshot_ring
    first = ok and ring.undo_target() is not None and "before_reset" in ring.undo_target()
    reset = c.CONF_COMFORT_WEIGHT not in {**e.data, **e.options}
    e.data, e.options = {**e.data, "indoor_temp_entity": "sensor.new"}, {k: v for k, v in e.options.items() if k != "indoor_temp_entity"}
    with frozen():
        run(co_.async_restore_learned_snapshot())
    m = {**e.data, **e.options}
    return first and reset and m.get(c.CONF_COMFORT_WEIGHT) == 7.0 and m["indoor_temp_entity"] == "sensor.new"


check(FID + "c60954903f", "restore after a factory reset returns settings, keeping current entities", _undo)


def _undo_until_weekly():
    h, e, co_, ok = factory()
    ring = co_._snapshot_ring
    a = "before_reset" in ring.undo_target()
    snap(ring, NOW + timedelta(days=8))
    return ok and a and "before_reset" not in (ring.undo_target() or {})


check(FID + "c60954903f", "only until the next weekly snapshot", _undo_until_weekly)
check(FID + "532f1efd4c", "reset takes an undo snapshot first; restore undoes it", _undo)
check(FID + "532f1efd4c", "only until the next weekly snapshot", _undo_until_weekly)


def _reload_after():
    h, e, co_, ok = factory()
    return ok and h.config_entries.unloaded == [e.entry_id] and h.config_entries.set_up == [e.entry_id]


def _replans():
    got = []

    async def refresh(self):
        got.append(1)
    h = FakeHass({"sensor.indoor": FakeState("21"), "sensor.outdoor": FakeState("0")})
    e = FakeEntry(data=dict(H.PRESETS["minimal"]), entry_id="replan")
    tasks = []
    e.async_create_background_task = lambda hass, coro, name=None: tasks.append(coro)
    h.config_entries.entries.append(e)
    async def first(self):
        return None
    with frozen(), patched(co.HeatPumpOptimizerCoordinator, async_request_refresh=refresh, async_config_entry_first_refresh=first):
        run(pkg.async_setup_entry(h, e))
        for t in tasks:
            if t.cr_code.co_name == "refresh":
                run(t)
            else:
                t.close()
    return got == [1]


check(FID + "22df9b31b6", "the reset unloads and sets the entry up again", _reload_after)
check(FID + "22df9b31b6", "setting up requests a plan at once", _replans)
reuse(FID + "3408527ab2.1", "services/factory_reset/D", "scope is settings, learners or both")


def _only_two():
    h, e, co_ = seed("dhw")
    ln = co_._learned
    ln.house_heat_loss_scale, ln.cop_samples = 1.4, 9
    weight = co_._comfort_learner.as_dict()
    before_dhw, before_defrost = co_._dhw_learner.payload(), co_._defrost.as_dict()
    asked = []

    async def refresh():
        asked.append(1)
    co_.async_request_refresh = refresh
    with frozen():
        call(h, "reset_heat_loss_learners", {})
    return (ln.house_heat_loss_scale, ln.cop_samples, co_._comfort_learner.as_dict()) == (1.0, 9, weight) \
        and co_._dhw_learner.payload() == before_dhw \
        and co_._defrost.as_dict() == before_defrost, asked


reuse(FID + "b82fe1af9f", "services/reset_heat_loss_learners/D", "resets the house heat loss scale and lower floor ratio only")
check(FID + "b82fe1af9f", "after the reset the house scale is 1.0; comfort, hot water, COP, defrost stay", lambda: _only_two()[0])
check(FID + "137ad93d19", "the reset action requests a new plan", lambda: _only_two()[1] == [1])


def _diag():
    from heatpump_optimizer import diagnosis as dg
    seen = []
    p = tm.ThermalParameters.from_config({})
    m = tm.ThermalModel(p)
    st = tm.ThermalState()
    planned = {"electrical_power": 2.0, "outdoor_temp": -5.0, "wind_speed": 2.0, "solar_radiation": 0.0, "external_heat_kw": 0.0}
    real = {"electrical_power": 0.5, "outdoor_temp": -15.0, "solar_radiation": 400.0}
    orig = dg._room_after

    def spy(model, state, inputs):
        seen.append(dict(inputs))
        return orig(model, state, inputs)
    st.room_temperature = 21.0
    base = orig(m, st, planned) if "dt_hours" in planned else None
    planned["dt_hours"] = real_dt = 1.0
    seen.clear()
    with patched(dg, _room_after=spy):
        r = dg.attribute(m, st, planned, real, 19.0)
    swaps = [{k for k in s if s[k] != planned.get(k)} for s in seen[1:]]
    return r, swaps


def _diag_one():
    r, swaps = _diag()
    return swaps == [{"electrical_power"}, {"outdoor_temp"}, {"solar_radiation"}] \
        and {"electrical_power", "outdoor_temp", "solar_radiation"} >= set(r["contributions"]) and len(r["contributions"]) >= 2


def _diag_left():
    r, _s = _diag()
    return abs(r["predicted"] + sum(r["contributions"].values()) + r["unexplained"] - r["actual"]) < 0.02


check(FID + "d680218863", "the residual is split by input with a contribution each", _diag_one)
check(FID + "65d20124a2", "each rerun swaps exactly one realised input (power, outdoor, solar) into the plan's", _diag_one)
check(FID + "65d20124a2", "the service diagnoses the last settled interval record", lambda: _diag_record())
check(FID + "3028b4b526", "what no swap explains is reported as unexplained", _diag_left)


def _diag_record():
    rec = object()
    return co._diagnose_payload(NS(_last_interval_record=rec, _thermal_params={}))[0] is rec


def _debug():
    ok = debugger.COLLECT_SPAN == timedelta(days=7)
    h, e, co_ = seed("minimal")
    on = call(h, "debug_collect", {"action": "start"})["debug"][e.entry_id]
    st = call(h, "debug_collect", {"action": "status"})["debug"][e.entry_id]
    from heatpump_optimizer import diagnostics

    class Col:
        async def async_bundle(self, *a):
            return {"marker": 1}
    with patched(debugger, collector_for=lambda x: Col(), capped=lambda b, *a: b):
        with frozen():
            d = run(diagnostics.async_get_config_entry_diagnostics(h, e))
    return ok and on["active"] and isinstance(st, dict) and d["debug"] == {"marker": 1}


check(FID + "5daa0170f8", "7-day collection, started/read by the action, carried by diagnostics", _debug)
check(FID + "8bcdd21706", "the status comes back in the service response",
      lambda: (lambda h, e, co_: call(h, "debug_collect", {"action": "status"})["debug"][e.entry_id]["active"] is False)(*seed("minimal")))
reuse(FID + "ff4243365d", "services/debug_collect/D", "actions are start, stop, status")


def _ai_entity():
    got = []

    async def ask(hass, entity, prompt, keys):
        got.append(entity)
        return '{"format": "hpo-suggest/1", "items": []}'
    h, e, _c = seed("minimal")
    with frozen(), patched(assistant_flow, async_answer_from_ai_task=ask):
        call(h, "suggest_settings", {"ai_task_entity": "ai_task.x"})
    return got == ["ai_task.x"]


def _exactly_one():
    def refused(d):
        h, e, _c = seed("minimal")
        try:
            call(h, "suggest_settings", d)
        except Exception as err:  # noqa: BLE001
            return getattr(err, "translation_key", None) == "assistant_one_source"
        return False
    return refused({}) and refused({"answer": "x", "ai_task_entity": "ai_task.x"})


check(FID + "580f9f2767", "the named AI Task entity is asked, with no answer given", _ai_entity)
check(FID + "8cb411caa9.1", "neither and both are refused", _exactly_one)

# ---------------- architecture.md ----------------
def arch(uid, line, fact):
    reuse(A + uid, f"architecture.md:{line}", fact)


arch("082a0fbb8e", 10, "the core knows nothing about HA: every module outside the module-level importers imports with homeassistant blocked")
for line, fact in ((58, "tibber -> coordinator: coordinator pulls prices"), (59, "weather -> coordinator: coordinator fetches the weather forecast"),
                   (60, "meteo -> coordinator: coordinator owns an OpenMeteoSolar"), (80, "arbiter -> pump: arbiter calls hass services"),
                   (62, "apply_manual_plan, simulate_plan, assign_entity are registered services")):
    arch("75367d47cf", line, fact)
arch("c8be7092ef", 29, "side effects: every service-calling module other than pure injected writers imports HA or receives hass")
arch("4ae126ec94", 94, "the coordinator reads the price entity itself")
arch("4ae126ec94", 96, "away.py reads the holiday calendar")
arch("095bd58b9e", 42, "pure-core modules import nothing from homeassistant, transitively")
check(A + "095bd58b9e", "the worker job takes and returns picklable plain data", lambda: _picklable())


def _picklable():
    import pickle
    r = solved("base")
    return pickle.loads(pickle.dumps(r)).power_schedule == r.power_schedule


def _simulator():
    m = tm.ThermalModel(tm.ThermalParameters.from_config({}))
    s = tm.ThermalState(room_temperature=20.0)
    on = m.simulate_step(s, 3.0, -5.0, 0.0, 0.0, 0.0, 2.0)
    off = m.simulate_step(s, 0.0, -5.0, 0.0, 0.0, 0.0, 2.0)
    return on.slab_temperature > off.slab_temperature and s.room_temperature == 20.0


check(A + "555aefbcce", "given a power and a duration the model returns the resulting temperatures", _simulator)
arch("239ffb7a94", 44, "HeatPumpOptimizer.optimize and DhwPlanner exist")


def _cold():
    with frozen():
        h, e, co_ = seed("dhw", states={"sensor.indoor": "5.0"}, solve=True)
        r = co_._optimization_result
        return bool(r.power_schedule) and str(r.status).lower() not in ("infeasible", "error", "failed") and sum(r.power_schedule) > 0


check(A + "be971a0258", "a house far below the comfort floor still gets a plan", _cold)
arch("d7d189c761", 512, "_publish_params builds a new parameter set, rebinds context and model; context frozen")






def _progress():
    from heatpump_optimizer import learner_progress as lp
    p = tm.ThermalParameters.from_config({})
    from heatpump_optimizer.entry_config import EntryConfig
    rows = lp.learner_progress_view(tm.ThermalState(), p, EntryConfig.from_mapping({}), [], NOW, (0, 0, 0), groups={"g1": (0, None)})
    return {"house", "lower", "solar"} <= set(rows) and len(rows) > 3 \
        and all({"phase", "progress", "waiting_for"} <= set(r) for r in rows.values())


check(A + "6a5297b619", "each thermal learner and zone group gets phase, progress, waiting_for", _progress)
# ---------------- tests/doc_claims.py ----------------
def dc():
    import doc_claims
    return doc_claims


def _every_count():
    d = dc()
    rows = lambda text: [r for r in d.prose_count_scan({"docs/architecture.md": text})[0] if r[5] != r[6]]
    return bool(rows("99 services")) and bool(rows("config_flow.py, 99 option pages")) and \
        bool(rows("Setup flow plus 99 option\npages")) and bool(rows("84 entities: 99 sensors, 6 binary sensors"))


check(A + "f467fbba3d", "a stale tree count is read wherever written (wrapped line, per-platform count)", _every_count)


def _wiring():
    d = dc()
    tree = {"docs/architecture.md", "custom_components/heatpump_optimizer/const.py"}

    def found(text):
        return d.doc_wiring_findings({"docs/architecture.md": text}, tree, lambda: {})[0]
    path = found("see `custom_components/heatpump_optimizer/nosuch.py`")
    kind = found("```mermaid\nnotadiagram\n```\n")
    typo = found("```mermaid\nflowchart TB\n a[\"A\"] --> wether\n wether --> a\n```\n")
    return bool(path) and bool(kind) and bool(typo)


check(A + "71b38813a2", "a missing path and an undeclared diagram node are both reported", _wiring)
