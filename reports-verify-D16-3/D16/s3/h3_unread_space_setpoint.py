"""D16.M5 evidence (a non-finding). Metric: space set-point writes delivered over 18 plan passes (6 min apart) while the set-point entity
takes writes but shows no value (state unknown), the passes with the mode written counted beside it.
Key: service calls that reach the set-point entity.
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894, Linux x86_64 4-vCPU cloud box. Run from the export root:
  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s3/h3_unread_space_setpoint.py [--perturb]
Expected: unread_space_writes=0, unread_mode_writes>=1, null_space_writes>=1; exact zero. --perturb: unread_space_writes>=1.
Hooks heatpump_optimizer.pump_arbiter:_arm_space / off_restore:async_arm through the real setup and cycle.
Perturbation: the space restorer declared write_unread=True, as the frequency's and the valve's are.
The comparison arms give the same unread state to the other set-point entities."""
import dataclasses, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rig import *

if "--perturb" in sys.argv:
    _real = off_restore._CONSUMERS[pump_arbiter.CONSUMER]
    off_restore._CONSUMERS[pump_arbiter.CONSUMER] = lambda config: (
        None if (r := _real(config)) is None else dataclasses.replace(r, write_unread=True))


async def drive(entity, unread):
    hass, entry = plant(None)
    if unread:
        hass.states.get(entity).state = "unknown"
    await ha_setup_entry(integ, hass, entry)
    hass.services.calls.clear()
    calls = []
    for m in range(2, 110, 6):
        await run_pass(entry.runtime_data, minute=m)
        calls += P._r11ar_settle(hass)
        if unread:
            hass.states.get(entity).state = "unknown"
    return {e: n(calls, e) for e in WRITTEN.values()}


if __name__ == "__main__":
    t = clocks()
    got, null = run(drive("number.water_set", True)), run(drive("number.water_set", False))
    print(f"RESULT unread_space_writes={got['number.water_set']} writes")
    print(f"RESULT unread_mode_writes={got['select.pump_mode']} writes")
    print(f"RESULT null_space_writes={null['number.water_set']} writes")
    for e in ("number.freq", "number.valve", "number.dhw_set"):
        print(f"RESULT unread_{e.split('.')[1]}_writes={run(drive(e, True))[e]} writes")
    tail(t)
