from e1common import *
from plants import _r11ar_coord, _r11ar_hass, _r11ar_config, _r11ar_plan, _R11AR_T0, _R11AR_AUTO
from homeassistant.util import dt
async def drive(write_at, stale=False):
    c = _r11ar_coord(_r11ar_hass(), FakeEntry(data=_r11ar_config(), entry_id=f"e1a7_{write_at.seconds}_{stale}"))
    c._mode, c._optimization_result = _R11AR_AUTO, _r11ar_plan("sd------")
    dt.freeze(_R11AR_T0 + timedelta(minutes=14, seconds=40))
    c._last_optimization = dt.now() - timedelta(hours=9 if stale else 0)
    c._cut_action()
    before = (c._current_action["power"], c._current_action.get("dhw_power"))
    dt.freeze(_R11AR_T0 + write_at)
    c.hass.services.calls.clear()
    await c._actuate_plan()
    a = c._current_action
    calls = [(s, (d or {}).get("entity_id", (d or {}).get("topic")), (d or {}).get("value", (d or {}).get("option", (d or {}).get("payload"))))
             for _x, s, d in c.hass.services.calls]
    dt.freeze(None)
    return f"cut@14:40={before} published_after=(power={a['power']}, dhw={a.get('dhw_power')}, on={a.get('heat_pump_on')}, displace={a.get('displace_value')}, valve={a.get('valve_target')}) calls={calls}"
print("TARGET write at 15:10        :", asyncio.run(drive(timedelta(minutes=15, seconds=10))))
print("ORDINARY write at 14:50      :", asyncio.run(drive(timedelta(minutes=14, seconds=50))))
