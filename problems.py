"""Does the program's list of input problems name a zone's own dead or old thermometer? Control: the same list with a dead house input."""
import time
from lib import *
A = za.ZoneAnswer
now = datetime.now(timezone.utc)
dead, old = FakeState("unavailable", last_updated=now - timedelta(minutes=4)), FakeState("20.3", last_updated=now - timedelta(hours=9))
ans = (A("Ground floor", ("sensor.a",), "slab", 20.0, day_c=21.0, night_c=None), A("Upper floor", ("sensor.b",), "direct", 20.0, day_c=21.0, night_c=None))
def one(states):
    stored = [dict(g) for g in made(ans, {**BASE, "room_temperature_entities": ["sensor.a", "sensor.b"]})]
    stored[1]["sensor_entity"] = "sensor.own"
    return house((), {"sensor.a": 20.5, "sensor.b": 20.7}, stored=stored, states={"sensor.own": FakeState("20.3", last_updated=now - timedelta(minutes=4)), **states})
for name, states in {"all read": {}, "the zone's own, dead": {"sensor.own": dead}, "the zone's own, 9 h old": {"sensor.own": old}, "outdoor dead (control)": {"sensor.outdoor": dead}, "indoor dead (control)": {"sensor.indoor": dead}, "indoor 9 h old (control)": {"sensor.indoor": old}}.items():
    coord, entry = one(states); light(coord); row = (coord.data.get("zones") or [{}, {}])[1]
    print(f"{name:26s} row 2: measured {row.get('measured')}, age {row.get('age_minutes')} | list: {json.dumps(coord.data.get('input_problems'), ensure_ascii=False)[:230]} | stale: {coord.data.get('stale_inputs')}")
t = time.time(); coord, entry = one({"sensor.own": dead}); cycle(coord)
print("a whole cycle with a solve, the zone's own dead:", json.dumps(coord.data.get("input_problems"), ensure_ascii=False)[:230], f"({time.time() - t:.0f} s)")
