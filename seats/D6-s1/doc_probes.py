#!/usr/bin/env python3
"""Statements of README.md, docs/configuration.md, ROADMAP.md and RELEASE_NOTES.md that production contradicts when driven.

Metric: per document, the number of listed statements whose stated value differs from the value production delivers.
Key: the delivered value (a flag, a written option, a price vector, a raised issue id), never the text of the document.
Run: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s1/doc_probes.py [--perturb NAME]
--perturb NAME applies, in memory, the production change that would make statement NAME true; its document's count falls by one.
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; exact; cloud box B1, 4 cores.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import asyncio, json, re, sys, time
import numpy as np
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
from unittest import mock
sys.path[:0] = ["tests", "custom_components"]
from harness import FakeEntry, FakeHass, FakeState
from heatpump_optimizer import config_flow as cf, const, coordinator, debugger, duty_ledger, inputs, pump_arbiter, pump_mode, rooms, modbus_prefill, settings_index, setup_check, setup_page, zone_answers
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator
from heatpump_optimizer.entry_config import EntryConfig
from heatpump_optimizer.thermal_model import duty_cycle_realizable, InstallCapability, ThermalModel, ThermalParameters, ThermalState, WeatherSeries

PERT = sys.argv[sys.argv.index("--perturb") + 1] if "--perturb" in sys.argv else None
PROBES = []


def probe(doc, name, line):
    def deco(fn):
        PROBES.append((doc, name, line, fn))
        return fn
    return deco


LEARNERS = ("solar_aperture_learning_enabled", "internal_gains_learning_enabled", "comfort_learning_enabled", "curve_learning_enabled")


@probe("README.md", "learners", "57-61")
def learners():
    """'The solar aperture, internal gains, revealed comfort preference, heat-curve correction are all estimated from your own house.'"""
    cfg = EntryConfig.from_mapping(dict.fromkeys(LEARNERS, True) if PERT == "learners" else {})
    off = [k for k in LEARNERS if not getattr(cfg, k)]
    return bool(off), f"{len(off)} of 4 off on a default install: {', '.join(off)}"


def _notice_missing(key_words):
    titles = [v["title"].lower() for v in json.load(open("custom_components/heatpump_optimizer/translations/en.json"))["issues"].values()]
    if PERT in ("return_shared", "return_hot"):
        titles += ["the pump return and the floor loop return are the same sensor"] if PERT == "return_shared" else [
            "the floor return sensor reads far warmer than any floor loop"]
    return not any(key_words in t for t in titles)


@probe("README.md", "return_shared", "1032")
def return_shared():
    """Repair notice 'The pump return and the floor loop return are the same sensor'."""
    m = _notice_missing("the pump return and the floor loop return are the same sensor")
    return m, f"shipped issue titles carrying it: {0 if m else 1}"


@probe("README.md", "return_hot", "1033")
def return_hot():
    """Repair notice 'The floor return sensor reads far warmer than any floor loop'."""
    m = _notice_missing("the floor return sensor reads far warmer than any floor loop")
    return m, f"shipped issue titles carrying it: {0 if m else 1}"


@probe("README.md", "cycle_above", "1012")
def cycle_above():
    """'the cycle never writes above the disinfection temperature you chose'."""
    par = ThermalParameters(dhw_enabled=True, dhw_setpoint=65.0, dhw_legionella_temp=60.0)
    capped = property(lambda self: float(self.dhw_legionella_temp)) if PERT == "cycle_above" else ThermalParameters.dhw_cycle_temp
    with mock.patch.object(ThermalParameters, "dhw_cycle_temp", capped):
        got = float(par.dhw_cycle_temp)
    return got > 60.0, f"chosen 60 C, charge limit 65 C: cycle set-point {got:g} C"


def _setup_check_writes():
    hass, entry = FakeHass(), FakeEntry(data={"heat_pump_max_power": 5.0})
    wrote = []
    hass.config_entries.async_update_entry = lambda e, **kw: wrote.append(kw)
    item = mock.Mock(key="heat_pump_max_power", why_refused="", measured=6.5)
    flow = SimpleNamespace(hass=hass, _entry=entry)

    async def menu(*_a, **_k):
        return {}
    with mock.patch.object(settings_index, "parent_menu", menu):
        ctx = mock.patch.object(hass.config_entries, "async_update_entry", lambda *a, **k: None) if PERT in (
            "check_readonly", "check_readonly_cfg") else mock.patch.object(setup_page, "APPLY_STEP", setup_page.APPLY_STEP)
        with ctx:
            asyncio.run(setup_page._confirm_apply(flow, (), lambda given, cur: ({}, given), item.key, (item,), dict(entry.data)))
    return wrote


@probe("README.md", "check_readonly", "892")
def check_readonly():
    """'three read-only pages (system overview, setup check, and all settings as text)'."""
    w = _setup_check_writes()
    return bool(w), f"confirming a suggested figure wrote options {w}"


@probe("docs/configuration.md", "check_readonly_cfg", "386-388")
def check_readonly_cfg():
    """'Four of the pages save nothing - ... Set-up check ... are read-only'."""
    return check_readonly()


@probe("docs/configuration.md", "dhw_day_bit", "727")
def dhw_day_bit():
    """'only while the DHW schedule (02C7H) has a day set' - bit 0 is no day (modbus_prefill._DAY_BITS)."""
    raw = 0 if PERT == "dhw_day_bit" else 1
    days = bin(raw & modbus_prefill._DAY_BITS).count("1")
    row = lambda v: ("sensor.x", str(v), 1.0)
    got = modbus_prefill.infer({"r711": row(raw), "r712": row(6 * 256), "r713": row(8 * 256 + 30)}, {}).get(const.CONF_DHW_WINDOWS)
    return days == 0 and got is not None, f"days set={days}, suggested window={got!r}"


@probe("docs/configuration.md", "quick_order", "150")
def quick_order():
    """'After Quick setup ... this screen reads the heat pump's own entities' - and line 30 states the other order."""
    flow = cf.HeatPumpOptimizerConfigFlow()
    flow.hass, flow.context, flow._quick_path = FakeHass(), {"source": "user"}, PERT == "quick_order"
    first = asyncio.run(flow.async_step_quick_setup(None))["step_id"]
    return first == "device_prefill", f"first screen of Quick setup={first}"


@probe("docs/configuration.md", "page_isolation", "391")
def page_isolation():
    """'Each page saves on its own, so changing one setting never touches another page's values.'"""
    stored = {const.CONF_BUILDING_PRESET_ENABLED: True, const.CONF_HOUSE_HEAT_LOSS_COEFFICIENT: 0.15}
    flat = {const.CONF_HOUSE_HEAT_LOSS_COEFFICIENT: 0.2}
    hold = mock.patch.object(cf, "_disarm_preset_on_derived_edit", lambda saved, stored: None) if PERT == "page_isolation" else mock.patch.object(cf, "PERT", 0, create=True)
    with hold:
        errors, saved = cf._thermal_check(flat, stored)
    owner = {r.key: r.step for r in cf._OPTION_FIELDS}
    other = {k: v for k, v in saved.items() if k not in flat and owner.get(k) != "thermal_model"}
    return not errors and bool(other), f"saving the heat loss on thermal_model also writes {[(owner.get(k), k, v) for k, v in other.items()]}"


@probe("docs/configuration.md", "self_tests", "2187")
def self_tests():
    """'five self-tests then run once in the background'."""
    names = []

    async def capture(tests, _budget):
        names.extend(n for n, _ in tests)
        return {}

    async def save():
        return None
    obj = SimpleNamespace(rows=[], _entry_id="e", _hass=None, final=True, started_at=None, async_save=save)
    with mock.patch.object(debugger, "run_self_tests", capture):
        asyncio.run(debugger.DebugCollector._async_finish(obj, SimpleNamespace(accuracy=None, data={}), None))
    if PERT == "self_tests":
        names.remove("setup")
    return len(names) != 5, f"{len(names)} self-tests run: {names}"


@probe("docs/configuration.md", "trace_text", "2154-2190")
def trace_text():
    """'the only text kept is an on/off or selector state; anything else is left blank'."""
    words = frozenset() if PERT == "trace_text" else debugger._TRACE_WORDS
    with mock.patch.object(debugger, "_TRACE_WORDS", words):
        kept = [w for w in ("unavailable", "unknown") if debugger.trace_cell("sensor.tank", w) == w]
    return bool(kept), f"text kept from a plain sensor: {kept}"


@probe("docs/configuration.md", "fee_bound", "1767")
def fee_bound():
    """'A rate must be zero or above and at most 10 per kWh.'"""
    from heatpump_optimizer import grid_fee
    with mock.patch.object(grid_fee, "money_scale", (lambda _c=None: 1.0) if PERT == "fee_bound" else grid_fee.money_scale):
        got = {c: float(grid_fee.fee_bound(c)) for c in ("SEK", "EUR", "HUF")}
    return any(v != 10.0 for v in got.values()), f"largest accepted rate per kWh: {got}"


@probe("docs/configuration.md", "potable", "1360")
def potable():
    """Drinking water held inside the tank: 'It adds to the store's heat capacity.'"""
    caps = []
    for litres in (0.0, 300.0):
        cfg = {"dhw_enabled": True, "combi_store": "tank_in_tank", "mixing_valve_mode": "manual", "buffer_tank_volume": 400.0,
               "dhw_tank_volume": 200.0, "combi_potable_volume_l": litres}
        if PERT == "potable":  # the production change that would make it true: the litres join the upper part
            cfg["dhw_tank_volume"] += litres
        par = ThermalParameters.from_config(cfg)
        assert par.one_store and par.combi_potable_volume_l == litres, "the store or the setting was not taken"
        caps.append(float(par.dhw_store.capacity_kwh_per_c) + float(par.buffer_tank_thermal_mass))
    return caps[0] == caps[1], f"store capacity at 0 L: {caps[0]:.4f} kWh/C, at 300 L: {caps[1]:.4f} kWh/C"


@probe("docs/configuration.md", "rooms_only", "1332")
def rooms_only():
    """'the plan uses the rooms only with the setting below' (Let a cold room raise the planned minimum, off here)."""
    now = datetime(2026, 1, 5, tzinfo=timezone.utc)
    indoor = inputs.InputReading(key="indoor_temp_entity", entity_id=None)
    seen = []
    made = (lambda readings, two_zone, fallback_c: fallback_c) if PERT == "rooms_only" else rooms.house_c
    with mock.patch.object(rooms, "house_c", made):
        for c in (17.0, 23.0):
            readings = [rooms.RoomReading(f"sensor.r{i}", c) for i in range(3)]
            seen.append(coordinator.house_level(indoor, readings, None, False, now, 21.0))
    return seen[0] != seen[1], f"start temperature of the plan without an indoor sensor: rooms at 17 C -> {seen[0]:g}, rooms at 23 C -> {seen[1]:g}"


@probe("docs/configuration.md", "observe_writes", "1216")
def observe_writes():
    """'**Observe** writes nothing.'"""
    cfg = {"tibber_token": "x", "weather_entity": "weather.home", "heat_pump_switch_entity": "switch.hp", "pump_duty_mode": "observe"}
    coord, sent = HeatPumpOptimizerCoordinator(FakeHass({"switch.hp": FakeState("off")}), FakeEntry(data=cfg)), []

    async def send(_hass, entity, on):
        sent.append((entity, on))

    async def nothing(*_a, **_k):
        return None
    quiet = mock.patch.object(pump_arbiter, "write_supply", nothing) if PERT == "observe_writes" else mock.patch.object(pump_arbiter, "PERT", 0, create=True)
    with mock.patch.object(pump_arbiter, "_send_supply", send), quiet:
        asyncio.run(coord._write_supply(True))
    return bool(sent), f"switch writes of a planned on under Observe: {sent}"


@probe("docs/configuration.md", "experiment_row", "1086-1092")
def experiment_row():
    """'a system-identification experiment ... all get the fallback row' (the baseline, None)."""
    inp = mock.Mock(mode="auto", action={"mode": "system_identification", "power": 2.0})
    with mock.patch.object(pump_arbiter, "_sweep_tank_cold", lambda _inp: False):
        if PERT == "experiment_row":
            with mock.patch.object(pump_arbiter, "_experiment_duty", lambda *_a: None):
                duty = pump_arbiter._planned_duty(None, inp, datetime(2026, 1, 5, tzinfo=timezone.utc))
        else:
            duty = pump_arbiter._planned_duty(None, inp, datetime(2026, 1, 5, tzinfo=timezone.utc))
    return duty is not None, f"duty served during the experiment: {duty!r} (the fallback row is None)"


@probe("docs/configuration.md", "both_reads_dhw", "1226")
def both_reads_dhw():
    """'a Heating + DHW run reads as hot water' (mode select alone, no tank rise)."""
    seen, inp = {}, mock.Mock(measured_power_kw=2.0)
    state = SimpleNamespace(state="Heating + DHW", attributes={"options": ["Heating", "DHW (Hot Water)", "Heating + DHW"]})
    read = (lambda _m: pump_mode.MODE_DHW) if PERT == "both_reads_dhw" else pump_mode.resolve
    with mock.patch.multiple(pump_arbiter, _slot_state=lambda *_a: state, _reader=lambda *_a: None, _entities=lambda _c: {"dhw_setpoint": None, "mode": "select.hp"},
                             reads_back=lambda *_a: True, ran_kw=lambda _i: 0.5, _dhw_start_below_c=lambda _i: None), \
            mock.patch.object(pump_arbiter.pump_signals, "read_duty", lambda _r: (None,)), mock.patch.object(pump_mode, "resolve", read), \
            mock.patch.object(duty_ledger, "observe", lambda *_a, **kw: seen.update(kw)):
        resolved = pump_mode.resolve(state.state)
        pump_arbiter._observe(mock.Mock(), inp, "both", datetime(2026, 1, 5, tzinfo=timezone.utc))
    row = {"measured": True, "ran": seen["ran"], "dhw_mode": bool(seen["dhw_mode"]), "dhw_read": seen["dhw_mode"] is not None, "dhw_echo": seen["dhw_echo"]}
    got = duty_ledger._actual(row, False, "both")
    return got != "dhw", f"a run with the select at {resolved!r} is booked as {got!r}"


@probe("docs/configuration.md", "switch_alone", "1489")
def switch_alone():
    """'**Automatic** counts a power switch plus a setpoint with no frequency entity as on/off, anything else as modulating.'"""
    cfg = {"heat_pump_switch_entity": "switch.hp"}
    law = InstallCapability.can_duty_cycle
    made = (lambda self: law(self) or self.writes == frozenset({"switch"})) if PERT == "switch_alone" else law
    with mock.patch.object(InstallCapability, "can_duty_cycle", made):
        modulating = bool(duty_cycle_realizable(cfg))
    return not modulating, f"a power switch with no set-point and no frequency entity reads as {'modulating' if modulating else 'on/off'}"


@probe("docs/configuration.md", "solar_ratio", "1602")
def solar_ratio():
    """'Upper floor area ratio ... Splits the solar gain between the floors.'"""
    gains = []
    for ratio in (0.1, 0.9):
        cfg = {"two_zone_mode": "on", "upper_floor_area_ratio": ratio}
        if PERT == "solar_ratio":  # the production change that would make it true: the split follows the ratio
            cfg["solar_upper_fraction"] = ratio
        model = ThermalModel(ThermalParameters.from_config(cfg))
        sun, dark = (model.simulate_step(ThermalState(), 0.0, 0.0, solar_radiation=w, dt_hours=1.0) for w in (600.0, 0.0))
        gains.append((sun.upper_floor_temperature - dark.upper_floor_temperature, sun.lower_floor_temperature - dark.lower_floor_temperature))
    (u1, l1), (u9, l9) = gains
    return abs(u9 - u1) < 1e-3, f"solar rise upstairs/downstairs at ratio 0.1: {u1:.4f}/{l1:.4f} K, at 0.9: {u9:.4f}/{l9:.4f} K"


def _buffer_loss_effect(two_zone):
    """K by which the planned buffer level after 24 h falls when its cooling rate is raised tenfold, no valve."""
    ends, flat = [], np.zeros(96)
    held = ThermalParameters.buffer_tank_heat_loss_coefficient
    for rate in (0.3, 3.0):
        par = ThermalParameters(two_zone_enabled=two_zone, mixing_valve_mode="none", buffer_tank_volume=500.0, buffer_cooling_rate=rate)
        # the production change that would make the sentence true: no loss outside two zones
        made = property(lambda self: held.fget(self) if self.two_zone_enabled else 0.0) if PERT == "zones_only" else held
        with mock.patch.object(ThermalParameters, "buffer_tank_heat_loss_coefficient", made):
            track = ThermalModel(par).simulate_trajectory(
                ThermalState(buffer_tank_temperature=45.0), flat + 2.0, WeatherSeries(outdoor_temps=flat), dt_hours=0.25)[4]
        ends.append(float(track[-1]))
    return ends[0] - ends[1]


@probe("topology.py", "zones_only", "800")
def zones_only():
    """Setup overview, No mixing valve: 'with a standing loss modelled for two zones only'."""
    one, two = _buffer_loss_effect(False), _buffer_loss_effect(True)
    return one > 0.05, f"buffer level lost to a tenfold cooling rate over 24 h: one zone {one:.3f} K, two zones {two:.3f} K"


@probe("RELEASE_NOTES.md", "fee_gap", "326")
def fee_gap():
    """v11.0.8 (and still): grid fee entity unavailable -> 'no price is formed until it reads again'."""
    cfg = {"tibber_token": "x", "weather_entity": "weather.home", "grid_fee_mode": "entity", "grid_fee_entity": "sensor.fee", "grid_fee_fixed": 0.25}
    coord = HeatPumpOptimizerCoordinator(FakeHass({}), FakeEntry(data=cfg))
    now = datetime(2026, 1, 5, tzinfo=timezone.utc)
    steps = [now + timedelta(minutes=15 * i) for i in range(4)]
    from heatpump_optimizer.grid_fee import GridFeeSchedule
    if PERT == "fee_gap":
        with mock.patch.object(GridFeeSchedule, "fee_vector", lambda self, s, v=None: np.full(len(s), np.nan)):
            vec = coord._fee_series(steps)
    else:
        vec = coord._fee_series(steps)
    finite = [float(x) for x in vec if x == x]
    return bool(finite), f"plan fee vector with the entity absent={finite}, published fee={coord._current_grid_fee(now)}"


@probe("ROADMAP.md", "group_cap", "11-14")
def group_cap():
    """'a house can have as many as it needs'."""
    zones = [{"label": f"z{i}", "emitter": "none", "rooms": [], "floor_area": 10, "comfort_day": 20} for i in range(33)]
    with mock.patch.object(zone_answers, "ZONE_GROUPS_MAX", 10 ** 6 if PERT == "group_cap" else zone_answers.ZONE_GROUPS_MAX):
        try:
            zone_answers.suggested_answers(zones, {})
            why = "accepted"
        except ValueError as err:
            why = str(err)
        except Exception as err:
            why = f"past the cap ({type(err).__name__})"
    return "1 to 32" in why, why


if __name__ == "__main__":
    t0, c0 = time.process_time(), time.thread_time()
    counts = {}
    for doc, name, line, fn in PROBES:
        false, got = fn()
        counts[doc] = counts.get(doc, 0) + bool(false)
        print("CONTRADICTED" if false else "HOLDS", doc, line, name, got, sep="\t", flush=True)
    for doc, n in counts.items():
        print(f"RESULT {re.sub(r'[^A-Za-z]+', '_', doc)}_contradicted={n} count")
    print(f"RESULT thread_factor={(time.process_time() - t0) / max(time.thread_time() - c0, 1e-9):.2f} ratio")
    print(f"RESULT load1={os.getloadavg()[0]:.2f} load")
    print("RESULT swapins=" + next(l.split()[1] for l in open("/proc/vmstat") if l.startswith("pswpin")) + " count")
