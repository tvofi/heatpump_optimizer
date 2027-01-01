"""Form-made zones with room thermometers: what the rows say of zones 2 and 3."""
from lib import *
A = za.ZoneAnswer
ans = (A("Ground floor", ("climate.ground",), "slab", 60.0), A("Bedrooms", ("sensor.bed1", "climate.bed2"), "direct", 40.0), A("Cellar", ("sensor.cellar",), "none", 30.0, day_c=12.0))
now = datetime.now(timezone.utc)
def clim(t, target, act="idle"):
    return FakeState("heat", attributes={"current_temperature": t, "temperature": target, "hvac_action": act}, last_updated=now - timedelta(minutes=5))
said = {"climate.ground": clim(21.2, 21.0, "heating"), "sensor.bed1": 17.4, "climate.bed2": clim(17.8, 18.0), "sensor.cellar": 9.6}
coord, entry = house(ans, said)
print("stored sensor_entity per zone:", [g.sensor_entity for g in coord._ctx._thermal_params.zone_groups])
cycle(coord)
a = attrs(coord, entry)
show(a["zones"])
print("rooms published:", {k: v["temperature"] for k, v in coord.data["rooms"]["per_room"].items()})
print("learner:", {k: (v["phase"], v["waiting_for"]) for k, v in (coord.data.get("learner_progress") or {}).items() if k.startswith("zone_")})
print("zone_forecast first 3:", {k: v[:3] for k, v in a["zone_forecast"].items()})
print("setup places:", list(a["setup_topology"]["zone_emitters"]))
