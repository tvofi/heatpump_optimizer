"""D16.M5 evidence. Metric per hold: writes due while the hold's condition stands, and passes until the writes
resume once the condition ends by itself (resumed_after; -1 never within 40 one-minute passes).
Key: service calls that reach the pump's entities; no restart, option change or service call is made.
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894, Linux x86_64 4-vCPU cloud box. Run from the export root:
  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s3/h7_hold_release.py [--perturb]
Expected: never_released=0; exact. --perturb: never_released>=1.
Hooks heatpump_optimizer.pump_arbiter:apply, fault_hold:holding, off_restore:async_arm.
Perturbation: the fault latch never clears (fault_hold.holding answers True once it held)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rig import *
from heatpump_optimizer import fault_hold

if "--perturb" in sys.argv:
    _real, _seen = fault_hold.holding, set()

    def holding(entry, *a, **k):
        if _real(entry, *a, **k):
            _seen.add(entry.entry_id)
        return entry.entry_id in _seen
    fault_hold.holding = holding


def state(hass, e, v):
    hass.states.get(e).state = v


def service(hass, on):
    hass.refuse = on


#: hold -> (extra config, the condition begins, it ends by itself, the entity whose write must resume)
def _row(e, to):
    return lambda h: state(h, e, "unavailable"), lambda h: state(h, e, to), e


HOLDS = {
    "fault alarm": ({"heat_pump_fault_entity": "binary_sensor.fault"}, lambda h: state(h, "binary_sensor.fault", "on"),
                    lambda h: state(h, "binary_sensor.fault", "off"), "select.pump_mode"),
    "mode unavailable": ({}, *_row("select.pump_mode", "Heating + DHW")),
    "tank set-point unavailable": ({}, *_row("number.dhw_set", "40")),
    "space set-point unavailable": ({}, *_row("number.water_set", "45")),
    "space set-point unread": ({}, lambda h: state(h, "number.water_set", "unknown"),
                               lambda h: state(h, "number.water_set", "45"), "number.water_set"),
    "silent switch unavailable": ({}, *_row(SILENT, "off")),
    "frequency unavailable": ({}, *_row("number.freq", "70")),
    "valve unavailable": ({}, *_row("number.valve", "22")),
    "heat curve unavailable": ({}, *_row("number.offset", "0")),
    "hot-water pump unavailable": ({}, *_row("switch.vvc", "on")),
    "space pump unavailable": ({}, *_row(SPACE_PUMP, "on")),
    "mode reads cooling": ({}, lambda h: state(h, "select.pump_mode", "Cooling"),
                           lambda h: state(h, "select.pump_mode", "Heating + DHW"), "select.pump_mode"),
    "power switch off by hand": ({}, lambda h: state(h, "switch.hp", "off"), lambda h: state(h, "switch.hp", "on"), "select.pump_mode"),
    "service refuses": ({}, lambda h: service(h, True), lambda h: service(h, False), "select.pump_mode"),
}


async def hold(name):
    cfg, begin, end, watched = HOLDS[name]
    hass, entry = plant("switch", **cfg)
    hass.states.set("binary_sensor.fault", FakeState("off"))
    hass.refuse, real = False, hass.services.async_call

    async def call(domain, service, data=None, **kw):
        if hass.refuse:
            raise RuntimeError("refused")
        return await real(domain, service, data, **kw)
    hass.services.async_call = call
    await ha_setup_entry(integ, hass, entry)
    P._r11ar_settle(hass)
    c = entry.runtime_data
    begin(hass)
    during = 0
    # the duty alternates so that each pass owes the mode and the set-points a new value
    for m in range(1, 31):
        await run_pass(c, "dddddddd" if m % 2 else "ssssssss", minute=m)
        during += n(P._r11ar_settle(hass), watched) if m > 12 or name != "fault alarm" else 0 * len(P._r11ar_settle(hass))
    end(hass)
    for m in range(31, 71):
        await run_pass(c, "dddddddd" if m % 2 else "ssssssss", minute=m)
        if n(P._r11ar_settle(hass), watched):
            return during, m - 30
    return during, -1


async def not_held():
    """The pump falls back twice, so the third write waits; it then takes it: passes until the retry lands."""
    hass, entry = plant("switch")
    c = await start(hass, entry)
    for m in (4, 6):
        state(hass, "select.pump_mode", "Heating + DHW")
        await run_pass(c, minute=m)
        hass.services.calls.clear()
    state(hass, "select.pump_mode", "Heating + DHW")
    waited = bool(pump_arbiter.state_for(c).retry)
    for m in range(7, 30):
        await run_pass(c, minute=m)
        if n(P._r11ar_settle(hass), "select.pump_mode"):
            return int(waited), m - 6
    return int(waited), -1


if __name__ == "__main__":
    t = clocks()
    got = {name: run(hold(name)) for name in HOLDS}
    got["not-held write waits for its retry"] = run(not_held())
    for name, (during, after) in got.items():
        print(f"   {name}: writes while held {during}, resumed after {after} passes")
    print(f"RESULT holds={len(got)} holds")
    print(f"RESULT never_released={sum(a < 0 for _d, a in got.values())} holds")
    print(f"RESULT slowest_release={max(a for _d, a in got.values())} passes")
    tail(t)
