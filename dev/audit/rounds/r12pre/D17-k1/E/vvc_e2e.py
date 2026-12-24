"""D17-k1 E: Options > Hot water circulation (vvc_pump_entity, vvc_lead_minutes), end to end.

Oracle (strings.json options.step.hot_water_pumps.data_description): "When set, the pump only runs
during your hot water time frames, plus the lead time below. With hot water off or no time frames,
it is left on." / lead: "How long before a hot water time frame the circulation pump starts".
The pump and lead are saved through the options page; a coordinator over the saved entry runs
_async_drive_pumps every 15 min over one day; the switch's state follows the homeassistant
turn_on/turn_off calls production sends.
RESULT mismatched_slots=<15-min slots where the switch state differs from window [06:00,08:00)
widened by the lead>, per arm: lead 30, lead 0, no windows (expect always on).
Key: the switch state after each _async_drive_pumps call (service calls production sends).
Run: PYTHONPATH=tests/hastub python3 dev/audit/rounds/r12pre/D17-k1/E/vvc_e2e.py [--perturb]
Expected at 20d2f3a9: mismatched_slots=0 in each arm. --perturb saves the lead as 0 regardless
(the lead never reaching the coordinator): lead-30 arm mismatched_slots=2.
Machine: shared sandbox, linux.
"""
import sys, asyncio
from datetime import datetime, timedelta
sys.path.insert(0, "dev/audit/rounds/r12pre/D17-k1/E")
from common import *  # noqa
from common import untouched_post, options_flow, hass_with_states, tail, BASE
from homeassistant.util import dt as dt_util
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator

PERTURB = "--perturb" in sys.argv


async def arm(lead, windows):
    hass = hass_with_states({"switch.vvc": FakeState("on")})
    opts = {const.CONF_DHW_WINDOWS: windows}
    flow, entry, _ = options_flow(options=opts, hass=hass)
    entry.entry_id = f"vvc{lead}{bool(windows)}"
    shown = await flow.async_step_hot_water_pumps(None)
    body = untouched_post(shown["data_schema"])
    body.update({const.CONF_VVC_PUMP_ENTITY: "switch.vvc", const.CONF_VVC_LEAD_MINUTES: lead, "after_save": "menu"})
    await flow.async_step_hot_water_pumps(body)
    if PERTURB:
        entry.options[const.CONF_VVC_LEAD_MINUTES] = 0
    c = HeatPumpOptimizerCoordinator(hass, FakeEntry(data=dict(entry.data), options=dict(entry.options), entry_id=entry.entry_id))
    await c._update_current_state()
    day = dt_util.now().replace(hour=0, minute=0, second=0, microsecond=0) + timedelta(days=1)
    real_now = dt_util.now
    bad = []
    try:
        for i in range(96):
            t = day + timedelta(minutes=15 * i)
            dt_util.now = lambda t=t: t
            n0 = len(hass.services.calls)
            await c._async_drive_pumps()
            for dom, svc, data in hass.services.calls[n0:]:
                if dom == "homeassistant" and data and data.get("entity_id") == "switch.vvc":
                    hass.states.set("switch.vvc", FakeState("on" if svc == "turn_on" else "off"))
            on = hass.states.get("switch.vvc").state == "on"
            h = t.hour + t.minute / 60
            want = True if not windows else (6.0 - lead / 60.0 <= h < 8.0)
            if on != want:
                bad.append(t.strftime("%H:%M"))
    finally:
        dt_util.now = real_now
    return bad


async def main():
    total = 0
    for lead, windows in ((30, "06:00-08:00"), (0, "06:00-08:00"), (30, "")):
        bad = await arm(lead, windows)
        total += len(bad)
        print(f"lead={lead} windows={windows!r}: mismatched={bad}")
        print(f"RESULT mismatched_slots_lead{lead}_{'win' if windows else 'nowin'}={len(bad)}")
    print(f"RESULT mismatched_slots={total}")
    tail()

asyncio.run(main())
