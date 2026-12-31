"""The second D16-s3 operation script: the cells cells.py leaves, each on a condition that makes its hold site run.
unusable: a restore value on disk that is no number. newer: the arbiter's own record saved by a newer release, on disk
before the first pass. observe: a control pass, then Pump duty control on Observe with every save failing, then not.
restart: a plan step that differs from the one before the restart, the service refusing, or every save failing.
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Run from the export root:
  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s3/cells2.py
Expected: exit 0, RESULT cells2_checks_failed=0. Perturbation: product_reads.py operation offsets each cited write."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cells
from cells import *

R = Results("D16-s3 operation cells, part 2")
KEYS = {"restore": "heatpump_optimizer_{}_off_restore", "arbiter": "heatpump_optimizer_{}_pump_duty"}


def fresh(state, night="switch", **over):
    told, entry = plant(night, frost_hold=False, heat_pump_max_power=MAX_KW, **over)
    hass = FakeHass(told.states._states)
    if state == "min-cold-tank":
        hass.states.get("sensor.dhw").state = "20.0"
    return hass, entry


def as_asked(state, got):
    if state == "baseline":
        return got["select.pump_mode"] == "Heating + DHW" and norm(got["number.dhw_set"]) == 50.0
    if state == "idle" and got["select.pump_mode"] == "Heating":  # that mode makes no hot water: the set-point asks nothing
        return norm(got["number.water_set"]) <= 25.0
    mode, tank, house = WANT[state]
    water, dhw = norm(got["number.water_set"]), norm(got["number.dhw_set"])
    return (mode is None or got["select.pump_mode"] == mode) and (house is None or (water > 25.0) == house) \
        and (tank is None or (dhw == 50.0) == tank)


async def failing_save(self, data):
    raise OSError("disk full")


async def drive2(state, fault):
    hass, entry = fresh(state)
    if fault == "unusable":
        storage._DISK[KEYS["restore"].format(entry.entry_id)] = \
            '{"armed": {"pump_arbiter_space": {"entity_id": "number.water_set", "value": "warm"}}}'
    else:
        for k in (KEYS["restore"].format(entry.entry_id), KEYS["arbiter"].format(entry.entry_id)):
            storage._DISK[k], storage._VERSIONS[k] = '{"armed": {}}', 9
    c = P._r11ar_coord(hass, entry)
    for minute in (3, 4):
        set_plan(c, state, late=state == "baseline")
        await one_pass(c, minute)
        P._r11ar_settle(hass)
    return read(hass, ROW)


async def observed(save):
    hass, entry = fresh("partial")
    c = P._r11ar_coord(hass, entry)
    set_plan(c, "partial")
    await one_pass(c, 1)
    P._r11ar_settle(hass)
    held = read(hass, ROW)
    entry.data["pump_duty_mode"] = "observe"
    c = P._r11ar_coord(hass, entry)  # an option change reloads the entry
    off_restore._RECORDS.pop(entry, None)
    real = storage.Store.async_save
    calls = []
    for minute in (3, 18, 33, 48):  # one closed ledger row, and so one save, per 15-minute step
        storage.Store.async_save = failing_save if save == "fails" and minute < 40 else real
        try:
            set_plan(c, "partial")
            await one_pass(c, minute)
        finally:
            storage.Store.async_save = real
        calls += P._r11ar_settle(hass)
    return held, read(hass, ROW), len(calls)


async def observing(fault):
    """Observe from the first pass on: the ledger saves once per step; ``fault`` holds its store."""
    hass, entry = fresh("partial", pump_duty_mode="observe")
    base = read(hass, ROW)
    if fault == "newer":
        k = KEYS["arbiter"].format(entry.entry_id)
        storage._DISK[k], storage._VERSIONS[k] = '{"written": {}}', 9
    c = P._r11ar_coord(hass, entry)
    real, real_load, calls = storage.Store.async_save, storage.Store.async_load, []

    async def unreadable(self):
        raise OSError("the disk does not answer")
    for minute in (3, 18, 33, 48):
        storage.Store.async_save = failing_save if fault == "save" and minute < 40 else real
        storage.Store.async_load = unreadable if fault == "disk" and minute < 40 else real_load
        try:
            set_plan(c, "partial")
            await one_pass(c, minute)
        finally:
            storage.Store.async_save, storage.Store.async_load = real, real_load
        calls += P._r11ar_settle(hass)
    return base, read(hass, ROW), len(calls)


async def restarted(state, fault):
    hass, entry = fresh("partial")
    c = P._r11ar_coord(hass, entry)
    set_plan(c, "partial")
    await one_pass(c, 1)
    P._r11ar_settle(hass)
    c = P._r11ar_coord(hass, entry)
    off_restore._RECORDS.pop(entry, None)
    if fault == "newer":
        for k in KEYS.values():
            storage._VERSIONS[k.format(entry.entry_id)] = 9
    set_plan(c, state)
    real = storage.Store.async_save
    mend = break_service(hass) if fault == "service" else lambda: None
    if fault == "save":
        storage.Store.async_save = failing_save
    try:
        await one_pass(c, 16)
    finally:
        mend()
        storage.Store.async_save = real
    P._r11ar_settle(hass)
    for minute in (22, 23):
        set_plan(c, state)
        await one_pass(c, minute)
        P._r11ar_settle(hass)
    return read(hass, ROW)


def attempt(name, coro, ok):
    try:
        got = run(coro)
    except Exception as err:  # noqa: BLE001 - a drive that raises fails its check by name
        R.check(name, False, repr(err))
        return
    R.check(name, ok(got), str(got))


def main():
    for state in (*TABLE, "baseline"):
        for fault in ("unusable", "newer"):
            attempt(f"{state}/{fault}: the device reads what the plan step asks", drive2(state, fault), lambda g, s=state: as_asked(s, g))
    for save in ("fails", "lands"):
        attempt(f"observe after control/save {save}: no write reaches the pump", observed(save), lambda g: g[0] == g[1] and g[2] == 0)
    for fault in ("save", "disk", "newer"):
        attempt(f"observe/{fault}: no write reaches the pump", observing(fault), lambda g: g[0] == g[1] and g[2] == 0)
    for state in ("dhw-only", "both", "full", "idle"):
        for fault in ("service", "save", "newer"):
            attempt(f"restart/{state}/{fault}: the device reads what the plan step asks", restarted(state, fault), lambda g, s=state: as_asked(s, g))
    dt_util.freeze(None)
    print(f"RESULT cells2_checks={R.checks} checks")
    print(f"RESULT cells2_checks_failed={R.failures} checks")
    return R.close("operation checks, part 2")


if __name__ == "__main__":
    t = clocks()
    code = main()
    tail(t)
    sys.exit(code)
