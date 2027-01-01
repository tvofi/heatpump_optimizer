"""D16.M5 and D16.M6 evidence, the holds the operation read cannot witness: writers outside an arbiter pass. One
entity's service refuses, (a) while the plan writes it, (b) while Off gives it back; then it answers again.
Metrics: never_resumed, entities whose plan write does not land within 40 passes of the service answering;
not_returned, entities not at their baseline within 40 Off cycles of it answering; disinfection_stuck, states of the
disinfection switch (refused on, refused off, unreadable past the grace) with no path back.
Key: each entity's delivered state. No restart, option change or service call by a person.
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894, Linux x86_64 4-vCPU cloud box. Run from the export root:
  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s3/h11_refused_writes.py [--perturb]
Expected: never_resumed=0, not_returned=0, disinfection_stuck=0, refused_seen=targets; exact. --perturb: not_returned>0.
Hooks heatpump_optimizer.heat_curve:write_displace, write_persistent, publish_ecl110_topics; circulation:command;
coordinator:_command_frequency, _command_valve_target; pump_arbiter:switch_supply; off_restore:async_cycle; disinfection:release.
Perturbation, in memory: a failed restore is not tried again from the cycle (off_restore.async_cycle does nothing)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rig import *
from heatpump_optimizer import coordinator as cm

if "--perturb" in sys.argv:
    async def _nothing(*a, **k):
        return 0
    off_restore.async_cycle = _nothing
MQTT = ("mqtt:ecl110/displace/set", "mqtt:ecl110/command")
PERSISTENT = {"heat_curve_target_kind": "persistent", "heat_curve_persistent_min_dwell_minutes": 15}
#: name -> (entity, plan step, supply on, config). The hot-water set-point's plan write is a hot-water step's, from 45: an
#: idle one switches the power switch off, and a pump that reads off is not written. Off gives it the configured 50 back
#: (D16.md's baseline row), so that arm starts from an idle step, which moved it off 50.
TARGETS = {"power switch": ("switch.hp", "-", False, {}), "mode": ("select.pump_mode", "s", True, {}),
           "hot-water set-point": ("number.dhw_set", "d", True, {}), "space set-point": ("number.water_set", "s", True, {}),
           "frequency": ("number.freq", "s", True, {}), "mixing valve": ("number.valve", "s", True, {}),
           "hot-water circulation": ("switch.vvc", "s", True, {}), "space circulation": (SPACE_PUMP, "w", False, {}),
           "heat curve, offset": ("number.offset", "s", True, {}),
           "heat curve, persistent": ("number.offset", "s", True, PERSISTENT),
           "displace topic": (MQTT[0], "s", True, {}), "command topic": (MQTT[1], "s", True, {}),
           "silent switch": (SILENT, "s", True, {})}


def refusing(hass):
    """The device layer: a call to ``hass.refused`` raises and changes nothing."""
    hass.refused, hass.hits, real = None, 0, hass.services.async_call

    async def call(domain, service, data=None, **kw):
        if hass.refused is not None and P._r11ar_key(data or {}) == hass.refused:
            hass.hits += 1
            raise RuntimeError("refused")
        return await real(domain, service, data, **kw)
    hass.services.async_call = call


async def up(target, off=False):
    entity, step, on, cfg = TARGETS[target]
    if off and entity == "number.dhw_set":
        step, on = "-", False
    hass, entry = plant("switch", **cfg)
    if step == "w":
        hass.states.get("sensor.outdoor").state = "12.0"
    if entity == "number.dhw_set" and not off:
        hass.states.get(entity).state = "45"
    refusing(hass)
    await ha_setup_entry(integ, hass, entry)
    P._r11ar_settle(hass)
    return hass, entry, entry.runtime_data, entity, ("-" if step == "w" else step) * 8, on


async def plan_pass(c, hass, minute, duties, on, warm):
    await run_pass(c, duties, minute, on)
    if warm:
        c._current_action = {"heat_pump_on": False, "displace_value": 0.0, "valve_target": 18.0}
        await P._r11ar_cycle(c, minute)
    P._r11ar_settle(hass)


async def resume(target):
    hass, entry, c, entity, duties, on = await up(target)
    base, warm = hass.states.get(entity).state, TARGETS[target][1] == "w"
    hass.refused = entity
    for m in range(1, 13):
        await plan_pass(c, hass, m, duties, on, warm)
    kept, hits, hass.refused = hass.states.get(entity).state == base, hass.hits, None
    for m in range(13, 53):
        await plan_pass(c, hass, m, duties, on, warm)
        if norm(hass.states.get(entity).state) != norm(base):
            return kept and hits > 0, m - 12
    return kept and hits > 0, -1


async def give_back(target):
    hass, entry, c, entity, duties, on = await up(target, off=True)
    base, warm = hass.states.get(entity).state, TARGETS[target][1] == "w"
    await plan_pass(c, hass, 1, duties, on, warm)
    moved = norm(hass.states.get(entity).state) != norm(base)
    hass.refused, hass.hits = entity, 0
    await c.async_set_mode(MODE_OFF, refresh=False)
    P._r11ar_settle(hass)
    for m in range(2, 14):
        await P._r11ar_cycle(c, m, post=True)
        P._r11ar_settle(hass)
    hits, hass.refused = hass.hits, None
    for m in range(14, 54):
        await P._r11ar_cycle(c, m, post=True)
        P._r11ar_settle(hass)
        if norm(hass.states.get(entity).state) == norm(base):
            return moved and hits > 0, m - 13
    return moved and hits > 0, -1


async def disinfection(case):
    """The switch's own holds; True where it is off, and where a next run can turn it on, with no person."""
    hass, entry = plant()
    refusing(hass)
    await ha_setup_entry(integ, hass, entry)
    P._r11ar_settle(hass)
    c = entry.runtime_data
    await c._legionella.async_load()
    dis, sw, minute = c._legionella.disinfect, hass.states.get("switch.dis"), 1

    async def follow(k, step=1):
        nonlocal minute
        for _ in range(k):
            minute += step
            dt_util.freeze(T0 + timedelta(minutes=minute))
            dis.observe(P._r11ar_Reader(hass, dict(entry.data)))
            dis.recover()
            await dis.release(dt_util.now())
            hass.services.calls.clear()
    if case == "on refused":
        hass.refused = "switch.dis"
        for _ in range(8):
            await dis.turn_on(dhw_blocked=False)
        bounded = hass.hits
        hass.refused = None
        dis.end_boost()  # the run's end, as LegionellaGuard._drive_switch calls it
        print(f"   disinfection on refused: {bounded} tries in one run")
        return await dis.turn_on(dhw_blocked=False) and sw.state == "on"
    assert await dis.turn_on(dhw_blocked=False)
    dis.end_boost()
    if case == "off refused":
        hass.refused = "switch.dis"
        await follow(6)
        hass.refused = None
        await follow(2)
    else:  # re-pointed while on, then unreadable past the grace, then back
        old, sw.state = "switch.dis", "unavailable"
        hass.states.set("switch.dis2", FakeState("off"))
        entry.data["dhw_disinfection_switch_entity"] = "switch.dis2"
        dis._config = {**dis._config, "dhw_disinfection_switch_entity": "switch.dis2"}
        await follow(30, 60)
        print("   disinfection lost record:", dis.lost, "owned", dis.owned)
        hass.states.get(old).state = "on"
        await follow(3)
    return sw.state == "off"


if __name__ == "__main__":
    t = clocks()
    got = {n_: (run(resume(n_)), run(give_back(n_))) for n_ in TARGETS}
    for name, ((s1, a1), (s2, a2)) in got.items():
        print(f"   {name}: refusal seen {s1}/{s2}; plan write after {a1} passes, given back after {a2} cycles")
    stuck = [case for case in ("on refused", "off refused", "unreadable") if not run(disinfection(case))]
    print(f"RESULT targets={len(got)} entities")
    print(f"RESULT refused_seen={sum(a[0] and b[0] for a, b in got.values())} entities")
    print(f"RESULT never_resumed={sum(a[1] < 0 for a, _b in got.values())} entities")
    print(f"RESULT not_returned={sum(b[1] < 0 for _a, b in got.values())} entities")
    print(f"RESULT disinfection_stuck={len(stuck)} states {stuck}")
    tail(t)
