"""D16-s3-06. Metric: of 24 cycles after a person turns the pump's mode to cooling, those in which the power switch
still reads the OFF the optimizer wrote before (stranded_off_cycles, worst of the drives below); and the row's
set-points still on the plan's value then (setpoints_left).
Key: the entities' delivered state; the switch is ON before the first pass, and no one else writes it.
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894, Linux x86_64 4-vCPU cloud box. Run from the export root:
  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s3/h8_cooling_supply.py [--perturb]
Expected: stranded_off_cycles=24, null_running_step=0, null_space_circuit_left=0, notices=0; exact.
--perturb: stranded_off_cycles=0.
Hooks heatpump_optimizer.supply_hold:cycle_pass, supply_write; off_restore:async_cycle; pump_arbiter:switch_supply.
Perturbation, in memory: the power switch's restore key also runs on cooling (off_restore._COOLING_RESTORES)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rig import *
from heatpump_optimizer import supply_hold, issues

if "--perturb" in sys.argv:
    off_restore._COOLING_RESTORES[pump_arbiter.SUPPLY] = True
NOTICES = []
_set = issues.set_issue
issues.set_issue = lambda hass, issue, *a, **k: (NOTICES.append(issue), _set(hass, issue, *a, **k))[1]
SPACE = ("number.valve", "number.offset", SPACE_PUMP)
SETPOINTS = ("number.dhw_set", "number.water_set")


async def drive(mode, duties, on):
    hass, entry = plant()
    base = read(hass, WRITTEN.values())
    c = await start(hass, entry, duties, on)
    before = hass.states.get("switch.hp").state
    hass.states.get("select.pump_mode").state = mode
    NOTICES.clear()
    stuck = 0
    for i in range(24):
        dt_util.freeze(T0 + timedelta(minutes=4 + 4 * i))
        await supply_hold.cycle_pass(c.entry, pump_arbiter.state_for(c), c.arbiter_inputs(), c._pump_signals)
        await run_pass(c, duties, 4 + 4 * i, on)
        P._r11ar_settle(hass)
        stuck += hass.states.get("switch.hp").state == "off"
    now = read(hass, WRITTEN.values())
    left = [e for e in now if norm(now[e]) != norm(base[e])]
    return before, stuck, left, len(NOTICES)


if __name__ == "__main__":
    t = clocks()
    got = {}
    for mode in ("Cooling", "Cooling + DHW"):
        for duties, on in (("--------", False), ("ssssssss", True), ("dddddddd", True), ("bbbbbbbb", True)):
            got[mode, duties[0]] = r = run(drive(mode, duties, on))
            print(f"   {mode}, step {duties[0]}: switch before {r[0]}, off for {r[1]} cycles, left {r[2]}, notices {r[3]}")
    idle, busy = [r for (m, d), r in got.items() if d == "-"], [r for (m, d), r in got.items() if d != "-"]
    print(f"RESULT stranded_off_cycles={max(r[1] for r in idle)} cycles")
    print(f"RESULT notices={sum(r[3] for r in idle)} notices")
    print(f"RESULT null_running_step={max(r[1] for r in busy)} cycles")
    print(f"RESULT null_space_circuit_left={sum(e in SPACE for r in got.values() for e in r[2])} entities")
    print(f"RESULT setpoints_left={sum(e in SETPOINTS for r in got.values() for e in r[2])} of {2 * len(got)}")
    tail(t)
