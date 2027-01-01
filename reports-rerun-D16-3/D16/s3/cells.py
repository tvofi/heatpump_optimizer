"""The D16-s3 operation script: drives the arbiter's own pass in every plan state, healthy and with a fault at each
hold site, and asserts what the device reads. operation.tsv cites its checks. The step's kW is read off the plan arrays the script
builds; the expected readings are literals from D16.md's oracle table, never an arbiter call.
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Run from the export root:
  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s3/cells.py
Expected: exit 0, RESULT cells_checks_failed=0. Perturbation: product_reads.py operation offsets each cited write."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rig import *
from harness import FakeHass, Results
from homeassistant.helpers import storage

R = Results("D16-s3 operation cells")
MAX_KW = 6.0
#: state -> (space kW, hot-water kW) from the plan's floor f and maximum P; None: no step covers the clock
TABLE = {"idle": lambda f, p: (0.0, 0.0), "min-cold-tank": lambda f, p: (f, 0.0), "partial": lambda f, p: ((f + p) / 2, 0.0),
         "full": lambda f, p: (p, 0.0), "dhw-only": lambda f, p: (0.0, 2 * f + 0.5), "both": lambda f, p: ((f + p) / 2, 2 * f + 0.5)}
ROW = ("select.pump_mode", "number.dhw_set", "number.water_set", SILENT, *NIGHT)
#: what the device must read after the pass: the mode; whether the tank may ask; whether the house may ask
WANT = {"idle": (None, False, False), "min-cold-tank": ("Heating", None, True), "partial": ("Heating", None, True),
        "full": ("Heating", None, True), "dhw-only": ("DHW (Hot Water)", True, None), "both": ("DHW (Hot Water)", True, None)}


def set_plan(c, state, floor=1.0, late=False):
    p = MAX_KW
    s, d = TABLE.get(state, TABLE["partial"])(floor, p)
    plan = P._r11ar_plan("s" * 8, start=T0 - timedelta(hours=4) if late else T0)
    plan.power_schedule, plan.dhw_power_schedule = [s] * 8, [d] * 8
    plan.duty_floor_kw = floor
    c._mode, c._optimization_result, c._last_optimization = MODE_AUTO, plan, T0
    c._current_action = {"heat_pump_on": s + d > 0, "displace_value": 0.0, "valve_target": 22.0, "power": s, "dhw_power": d}


async def one_pass(c, minute):
    dt_util.freeze(T0 + timedelta(minutes=minute))
    c._last_optimization = T0 + timedelta(minutes=minute)
    await pump_arbiter.apply(c)


def break_service(hass, only=None):
    real = hass.services.async_call

    async def failing(domain, service, data=None, **kw):
        await real(domain, service, data, **kw)
        hass.services.calls.pop()
        raise RuntimeError("the device refused")
    hass.services.async_call = failing
    return lambda: setattr(hass.services, "async_call", real)


async def drive(state, night, fault, duty="control", restart=False):
    """The row after the state's pass; ``fault`` first makes one hold site's condition true, then clears it."""
    told, entry = plant(night, pump_duty_mode=duty, frost_hold=False, heat_pump_max_power=MAX_KW)
    hass = FakeHass(told.states._states)  # no wrapper: the recorder keys a write on its caller's own line
    if fault == "unread":
        hass.states.get("number.water_set").state = "unknown"
    if fault == "limit":  # a high limit under every heating value: set aside, and logged
        entry.data["space_setpoint_high_limit_c"] = 20.0
    if fault == "indoor":  # a water set-point declared an indoor one: never written until its unit is put right
        entry.data["space_setpoint_unit"] = "indoor"
    if fault == "ahead":  # a stamp ahead of the clock: stale, and written again once it is not
        hass.states.get("sensor.dhw").last_updated = hass.states.get("sensor.dhw").last_reported = T0 + timedelta(hours=9)
    if state == "min-cold-tank":
        hass.states.get("sensor.dhw").state = "20.0"
    c = P._r11ar_coord(hass, entry)
    late = state == "baseline"
    if restart:
        set_plan(c, "partial")
        await one_pass(c, 1)
        P._r11ar_settle(hass)
        if fault == "store":
            for k in [k for k in storage._DISK if entry.entry_id in k and "off_restore" in k]:
                storage._DISK[k] = storage._DISK[k].replace('"value"', '"was"') if isinstance(storage._DISK[k], str) else {"armed": 5}
        old, entry2 = entry, entry
        c = P._r11ar_coord(hass, entry2)
        off_restore._RECORDS.pop(entry2, None)
    set_plan(c, state, late=late)
    if fault == "service":
        mend = break_service(hass)
        await one_pass(c, 3)
        mend()
        set_plan(c, state, late=late)
    if fault == "save":
        real = storage.Store.async_save

        async def refuse(self, data):
            raise OSError("disk full")
        storage.Store.async_save = refuse
        try:
            await one_pass(c, 3)
        finally:
            storage.Store.async_save = real
        P._r11ar_settle(hass)
    if fault in ("unread", "ahead", "indoor", "disk"):
        real_load = storage.Store.async_load

        async def unreadable(self):
            raise OSError("the disk does not answer")
        if fault == "disk":
            storage.Store.async_load = unreadable
        try:
            await one_pass(c, 3)
        finally:
            storage.Store.async_load = real_load
        P._r11ar_settle(hass)
        hass.states.get("number.water_set").state = "45" if fault == "unread" else hass.states.get("number.water_set").state
        if fault == "ahead":
            hass.states.get("sensor.dhw").last_updated = hass.states.get("sensor.dhw").last_reported = T0
        if fault == "indoor":
            pass  # stays misdeclared: the set-point is held until a person corrects the unit
    await one_pass(c, 4)
    P._r11ar_settle(hass)
    got = read(hass, ROW)
    await one_pass(c, 5)
    calls = P._r11ar_settle(hass)
    return got, sum(n(calls, e) for e in ROW)


def main():
    for state in (*TABLE, "baseline", "restart", "observe", "off"):
        for night in ("switch", "modbus"):
            for fault in ("none", "service", "save", "unread", "limit", "ahead", "disk", "indoor", *(("store",) if state == "restart" else ())):
                duty = state if state in ("observe", "off") else "control"
                try:
                    got, again = run(drive(state, night, fault, duty, state == "restart"))
                except Exception as err:  # noqa: BLE001 - a drive that raises fails its check by name
                    R.check(f"{state}/{night}/{fault}: the device reads what the plan step asks", False, repr(err))
                    continue
                name = f"{state}/{night}/{fault}: the device reads what the plan step asks"
                base = {**P._R11AR_BASE, SILENT: "off", **NIGHT}
                if state in ("observe", "off"):
                    ok = all(norm(got[e]) == norm(base[e]) for e in ROW if e != "number.water_set" or fault != "unread")
                elif state == "baseline":
                    ok = got["select.pump_mode"] == "Heating + DHW" and norm(got["number.dhw_set"]) == 50.0
                else:
                    mode, tank, house = WANT.get(state, WANT["partial"])
                    water, dhw = norm(got["number.water_set"]), norm(got["number.dhw_set"])
                    ok = (mode is None or got["select.pump_mode"] == mode) and (house is None or fault == "indoor" or (water > 25.0) == house) \
                        and (tank is None or (dhw == 50.0) == tank)
                R.check(name, ok, str(sorted(got.items())) + f" again={again}")
                R.check(f"{state}/{night}/{fault}: the next pass repeats no write", again == 0, str(again))
    dt_util.freeze(None)
    print(f"RESULT cells_checks={R.checks} checks")
    print(f"RESULT cells_checks_failed={R.failures} checks")
    return R.close("operation checks")


if __name__ == "__main__":
    t = clocks()
    code = main()
    tail(t)
    sys.exit(code)
