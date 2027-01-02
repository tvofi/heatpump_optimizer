"""F1's closing run: every zone row's target and floor beside what the solve of the same moment holds, over the modes, the hours and the house sizes."""
from lib import *
from datetime import date
from unittest import mock
from heatpump_optimizer import zone_solver as zs, away as aw
from heatpump_optimizer.const import *
from heatpump_optimizer import const as K
from homeassistant.util import dt as dt_util
A = za.ZoneAnswer
NAMES = [("Ground floor", "slab", 21.0, 20.0), ("Bedrooms", "direct", 19.0, None), ("Cellar", "none", 12.0, None), ("Hall", "direct", None, None),
         ("Bath", "slab", 23.0, 22.0), ("Office", "direct", 20.0, 16.0), ("Garage", "none", 8.0, None), ("Attic", "direct", 18.0, 17.0)]

def answers(k):
    return tuple(A(n, (f"sensor.z{i}",), e, 20.0 + 5 * i, day_c=d, night_c=nt) for i, (n, e, d, nt) in enumerate(NAMES[:k]))

def fresh(k, extra=None, states=None):
    coord, entry = house(answers(k), {f"sensor.z{i}": 20.0 - i for i in range(k)}, extra=extra, states=states)
    coord.entry = entry
    asyncio.run(coord._update_current_state())
    return coord

bad = total = 0
def compare(name, coord, now):
    global bad, total
    with mock.patch.object(dt_util, "now", lambda *a, **k: now):
        data = coord._build_data_dict()
        cfg = coord._solve_hubs(96, banded=True)[0]
        held = [rooms._comfort_at(c, now) for c in zs.zone_configs(cfg.in_force_at(now))]
    off = [(r["group_id"], (r["target_c"], r["min_c"]), (round(t, 2), round(f, 2))) for r, (_h, t, f) in zip(data["zones"], held)
           if abs(r["target_c"] - t) > 0.006 or abs(r["min_c"] - f) > 0.006]
    total += 1; bad += bool(off)
    print(f"{'DIFFERS' if off else 'equal  '} {name}: house {data.get('target_temperature')}/{data.get('min_temperature')}; rows {len(data['zones'])}" + (f"; row, solve: {off[:3]}" if off else ""))

today = dt_util.now().replace(minute=5, second=0, microsecond=0)
noon, night = today.replace(hour=12), today.replace(hour=23)
cal = lambda d: {"calendar.holidays": FakeState("on", attributes={"start_time": f"{d} 00:00:00", "end_time": f"{d + timedelta(days=1)} 00:00:00"})}
for k in (1, 3, 8):
    for when, now in (("day", noon), ("night", night)):
        with mock.patch.object(dt_util, "now", lambda *a, _n=now, **kw: _n):
            c = fresh(k); compare(f"{k} zones, {when}, at home", c, now)
            c = fresh(k); c._mode = MODE_ECONOMY; compare(f"{k} zones, {when}, economy", c, now)
            c = fresh(k); c._floor_widening = lambda: (K.OPEN_WINDOW_RELAX_C,) if hasattr(K, "OPEN_WINDOW_RELAX_C") else (1.0,); compare(f"{k} zones, {when}, open window", c, now)
            c = fresh(k, {CONF_HOLIDAY_CALENDAR_ENTITY: "calendar.holidays", CONF_HOLIDAY_COMFORT_DAY: 17.0, CONF_HOLIDAY_COMFORT_NIGHT: 16.5}, cal(now.date())); compare(f"{k} zones, {when}, holiday", c, now)
            for name, state in (
                ("away without a return", dict(active=True, target_temperature=16.0, setback_temperature=16.0)),
                ("away, home in 6 h", dict(active=True, target_temperature=16.0, setback_temperature=16.0, return_time=now + timedelta(hours=6), hours_until_return=6.0)),
                ("away, home in 6 h, recovery bought", dict(active=True, recovery_active=True, target_temperature=21.0, setback_temperature=16.0, return_time=now + timedelta(hours=6), hours_until_return=6.0)),
                ("away, home in 60 h", dict(active=True, target_temperature=16.0, setback_temperature=16.0, return_time=now + timedelta(hours=60), hours_until_return=60.0)),
            ):
                c = fresh(k, {CONF_AWAY_TEMPERATURE: 16.0}); c._away_state = aw.AwayState(**state); compare(f"{k} zones, {when}, {name}", c, now)
print(f"{bad} of {total} moments differ")
