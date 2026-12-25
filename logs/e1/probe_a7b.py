from e1common import *
from plants import _r11ar_coord, _r11ar_hass, _r11ar_config, _r11ar_plan, _r11ar_settle, _R11AR_T0, _R11AR_AUTO
from homeassistant.util import dt
import dataclasses, json
def seen(c):
    out = []
    for _d, s, data in c.hass.services.calls:
        t = (data or {}).get("entity_id", (data or {}).get("topic"))
        if t in ("number.valve", "number.offset"): out.append(f"{t.split('.')[1]}={data.get('value')}")
        elif t == "ecl110/command": out.append(f"ecl110={json.loads(data['payload'])['command']['displace']}")
    _r11ar_settle(c.hass)
    return out
async def drive(write_at):
    c = _r11ar_coord(_r11ar_hass(), FakeEntry(data=_r11ar_config(), entry_id=f"e1a7b_{write_at.seconds}"))
    c._mode = _R11AR_AUTO
    c._optimization_result = dataclasses.replace(_r11ar_plan("ss------"), displace_schedule=[3.0, -3.0] + [0.0] * 6,
                                                 valve_target_schedule=[24.0, 19.0] + [22.0] * 6)
    dt.freeze(_R11AR_T0 + timedelta(minutes=14, seconds=40)); c._last_optimization = dt.now(); c._cut_action()
    dt.freeze(_R11AR_T0 + write_at); await c._actuate_plan()
    held = pa.state_for(c)
    rows = [f"write@+{int(write_at.total_seconds())}s {seen(c)}"]
    for later in (60, 120, 300, 600, 900):
        now = _R11AR_T0 + write_at + timedelta(seconds=later)
        if now >= _R11AR_T0 + timedelta(minutes=30): break
        dt.freeze(now); c._last_optimization = now
        await pa.supply_tick(held, held.wiring, now)
        got = seen(c)
        if got or later == 60: rows.append(f"tick+{later}s {got}")
    rows.append(f"end valve={c.hass.states.get('number.valve').state} offset={c.hass.states.get('number.offset').state}")
    dt.freeze(None)
    return " | ".join(rows)
print("TARGET write at 15:10   :", asyncio.run(drive(timedelta(minutes=15, seconds=10))))
print("ORDINARY write at 14:50 :", asyncio.run(drive(timedelta(minutes=14, seconds=50))))
