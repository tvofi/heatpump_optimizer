"""One zone group each way its thermometer can be: what the row says of it."""
from lib import *
A = za.ZoneAnswer
now = datetime.now(timezone.utc)
CASES = {"reads, 4 min old": FakeState("20.3", last_updated=now - timedelta(minutes=4)), "last report 9 h ago": FakeState("20.3", last_updated=now - timedelta(hours=9)),
         "unavailable": FakeState("unavailable", last_updated=now - timedelta(minutes=4)), "entity gone": None, "no thermometer": 0}
ans = (A("Ground floor", ("sensor.a",), "slab", 20.0, day_c=21.0, night_c=None), A("Upper floor", ("sensor.b",), "direct", 20.0, day_c=21.0, night_c=None))
for name, state in CASES.items():
    stored = made(ans, {**BASE, "room_temperature_entities": ["sensor.a", "sensor.b"]})
    stored = [dict(g) for g in stored]
    if state != 0:
        stored[1]["sensor_entity"] = "sensor.own"
    said = {"sensor.a": 20.5, "sensor.b": 20.7, **({"sensor.own": state} if state else {})}
    coord, entry = house((), said, stored=stored)
    light(coord)
    row = coord.data["zones"][1]
    probs = [(p.get("input"), p.get("problem")) for p in coord.data.get("input_problems", [])]
    print(f"{name:22s} measured {row['measured']!s:5} age {row['age_minutes']} temperature {row['temperature']} | input problems: {probs}")
