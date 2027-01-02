"""The null control of R13-SEAM-HOLD-LEDGER: every command a house is sent, over one life of the integration.

Metric: houses whose commands in a phase differ from those a second tree recorded (``moved``), out of the product of the
axes below. A house is set up for real and driven through a heating, a hot-water, a split and an idle step, a plan gone
stale, a reload, Off, On again and a disable; each call the phase makes is kept as (entity or topic, value sent).
Key: the delivered service calls, as a multiset per phase; what each entity reads at the end beside them.
Run from the root of the tree under test, first where the record is made:
  PYTHONPATH=tests/hastub python3 dev/audit/harnesses/r13_hold_ledger.py --record FILE
  PYTHONPATH=tests/hastub python3 dev/audit/harnesses/r13_hold_ledger.py --compare FILE
Expected against the tree before the group: moved=0, and ``written`` above zero in every phase but the reload (the control
that the phases reach the writers). --perturb loses one restore and must move houses.
"""
import os
import sys

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
sys.path[:0] = [os.path.join(os.getcwd(), "tests"), os.path.join(os.getcwd(), "custom_components")]
import asyncio  # noqa: E402
import collections  # noqa: E402
import itertools  # noqa: E402
import json  # noqa: E402
import logging  # noqa: E402
from datetime import timedelta  # noqa: E402

logging.disable(logging.CRITICAL)
from harness import FakeEntry, FakeState, ha_setup_entry, ha_unload_entry  # noqa: E402
import plants as P  # noqa: E402
import heatpump_optimizer as integ  # noqa: E402
from heatpump_optimizer import off_restore  # noqa: E402
from heatpump_optimizer.const import MODE_AUTO, MODE_OFF  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402

T0 = P._R11AR_T0
FLAG = "binary_sensor.hp_night_mode_frequency_reduction_active"
NIGHT = {"number.hp_night_mode_start_hour": "21", "number.hp_night_mode_start_minute": "0",
         "number.hp_night_mode_end_hour": "5", "number.hp_night_mode_end_minute": "0"}
AXES = {
    "zones": ({}, {"two_zone_mode": "on"}),
    "emitter": ({"emitter_type": "radiators"}, {"emitter_type": "floor_heating"}),
    "tank": ({}, {"buffer_tank_volume": 300}, {"dhw_enabled": False}),
    "valve": ({"mixing_valve_mode": "none"}, {"mixing_valve_mode": "smart_write"}),
    "pump": ({}, {"heat_pump_mode_entity": None}, {"space_setpoint_entity": None, "dhw_setpoint_entity": None}),
    "curve": ({}, {"heat_curve_target_kind": "persistent"}, {"heat_curve_displace_entity": None, "ecl110_displace_set_topic": None, "ecl110_command_topic": None}),
    "quiet": ({}, {"heat_pump_capacity_limited_entity": "switch.hp_silent", "quiet_silent_windows": "05:00-08:00"},
              {"heat_pump_capacity_limited_entity": FLAG, "quiet_silent_windows": "22:00-06:00"}),
    "duty": ({}, {"pump_duty_mode": "observe"}),
}


def plant(over, n):
    dt_util.freeze(T0)
    hass = P._r11ar_hass()
    hass.states.set("sensor.dhw", FakeState("44.0", unit="°C"))
    for e in ("switch.space_pump", "switch.hp_silent", FLAG):
        hass.states.set(e, FakeState("on" if "pump" in e and "silent" not in e else "off"))
    for e, v in NIGHT.items():
        hass.states.set(e, FakeState(v, attributes={"min": 0, "max": 59 if e.endswith("minute") else 23}))
    hour = T0.replace(minute=0)
    hass.states.set("sensor.prices", FakeState("0.5", attributes={"raw_today": [
        {"start": (hour + timedelta(hours=h)).isoformat(), "value": 0.5} for h in range(48)]}))
    cfg = {**P._r11ar_config(), "price_source": "entity", "price_entity": "sensor.prices", "dhw_enabled": True,
           "dhw_temp_entity": "sensor.dhw", "space_circulation_pump_entity": "switch.space_pump", **over}
    return hass, FakeEntry(data={k: v for k, v in cfg.items() if v is not None}, entry_id=f"house_{n}")


def sent(calls):
    """The calls as (target, service, value), sorted: the order inside a phase is not compared."""
    out = []
    for _domain, service, data in calls:
        data = data or {}
        value = next((data[k] for k in ("value", "temperature", "option", "payload") if k in data), None)
        out.append([str(data.get("entity_id") or data.get("topic")), service, str(value)])
    return sorted(out)


async def one_pass(c, duties, minute, stale=False):
    dt_util.freeze(T0 + timedelta(minutes=minute))
    c._mode, c._optimization_result = MODE_AUTO, P._r11ar_plan(duties, start=T0 + timedelta(minutes=15 * (minute // 15)))
    c._current_action = {"heat_pump_on": duties[0] != "-", "displace_value": 2.0, "valve_target": 20.0}
    P.learners_of(c).freq_map.recommend = lambda *_a, **_k: 45.0
    c._freq_last_write = None
    await P._r11ar_cycle(c, minute)
    if stale:
        c._last_optimization = dt_util.now() - timedelta(hours=10)
        calls = P._r11ar_settle(c.hass)
        await c._apply_action()
        return calls + P._r11ar_settle(c.hass)
    return P._r11ar_settle(c.hass)


async def life(hass, entry):
    out = {}
    await ha_setup_entry(integ, hass, entry)
    P._r11ar_settle(hass)
    c = entry.runtime_data
    await c._legionella.async_load()
    for name, duties, minute in (("heat", "ssssssss", 2), ("tank", "dddddddd", 17), ("both", "bbbbbbbb", 32), ("idle", "--------", 47)):
        out[name] = sent(await one_pass(c, duties, minute))
    out["heat again"] = sent(await one_pass(c, "ssssssss", 62))
    out["stale"] = sent(await one_pass(c, "--------", 77, stale=True))
    out["fresh"] = sent(await one_pass(c, "ssssssss", 92))
    await ha_unload_entry(integ, hass, entry)
    await ha_setup_entry(integ, hass, entry)
    c = entry.runtime_data
    out["reload"] = sent(P._r11ar_settle(hass))
    out["plan after it"] = sent(await one_pass(c, "ssssssss", 107))
    await c.async_set_mode(MODE_OFF, refresh=False)
    calls = P._r11ar_settle(hass)
    await P._r11ar_cycle(c, 122, post=True)
    out["off"] = sent(calls + P._r11ar_settle(hass))
    out["on again"] = sent(await one_pass(c, "ssssssss", 137))
    entry.disabled_by = "user"
    await ha_unload_entry(integ, hass, entry)
    out["disable"] = sent(P._r11ar_settle(hass))
    out["reads"] = sorted([e, str(s.state), str(s.attributes.get("temperature"))] for e, s in hass.states._states.items()
                          if e.startswith(("select.", "number.", "switch.", "climate.")))
    return out


def houses():
    for picks in itertools.product(*(range(len(v)) for v in AXES.values())):
        over = {}
        for (_name, options), pick in zip(AXES.items(), picks):
            over |= options[pick]
        yield "-".join(map(str, picks)), over


def main():
    if "--perturb" in sys.argv:
        real = off_restore.async_mode_change

        async def lost(hass, entry, config, old, new):
            hass.states.get("number.dhw_set").state = "unavailable"
            return await real(hass, entry, config, old, new)
        off_restore.async_mode_change = lost
    got, phases = {}, collections.Counter()
    for n, (name, over) in enumerate(houses()):
        try:
            got[name] = asyncio.run(life(*plant(over, n)))
        finally:
            dt_util.freeze(None)
        phases.update({phase: len(rows) for phase, rows in got[name].items()})
    path = sys.argv[sys.argv.index("--record" if "--record" in sys.argv else "--compare") + 1]
    print("   written per phase:", dict(phases))
    print(f"RESULT houses={len(got)} houses")
    if "--record" in sys.argv:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(got, f)
        return
    with open(path, encoding="utf-8") as f:
        base = json.load(f)
    moved = {(name, phase) for name in got for phase in got[name] if got[name][phase] != base.get(name, {}).get(phase)}
    shown = collections.defaultdict(list)
    for name, phase in sorted(moved):
        a, b = (collections.Counter(map(tuple, t[name][phase])) for t in (base, got))
        shown[phase, str(sorted((a - b).elements())), str(sorted((b - a).elements()))].append(name)
    for (phase, gone, new), names in sorted(shown.items(), key=lambda kv: -len(kv[1])):
        print(f"   {phase}: {len(names)} houses, first {names[0]}; only before {gone}; only now {new}")
    print(f"RESULT moved={len({name for name, _phase in moved})} houses")


if __name__ == "__main__":
    main()
