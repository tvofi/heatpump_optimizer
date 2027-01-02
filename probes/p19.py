"""Zones with a thermometer of their own: fresh, hours old, silent, in °F, out of range, a word; the row against what the solver holds."""
from lib import *
from datetime import datetime, timedelta, timezone
from heatpump_optimizer.zone_groups import zone_temperatures
NOW = datetime.now(timezone.utc)
def mk(v, unit, when):
    import inspect
    at = {"unit_of_measurement": unit, "device_class": "temperature"}
    names = list(inspect.signature(FakeState.__init__).parameters)
    for key in ("attributes", "attrs"):
        if key in names:
            return FakeState(v, **{key: at}, last_updated=when)
    s = FakeState(v, last_updated=when); s.attributes = at; return s
def st(v, minutes, unit="°C"):
    when = NOW - timedelta(minutes=minutes)
    return mk(str(v), unit, when)
CASES = {
    "fresh 20.4": st(20.4, 2), "29 min": st(20.4, 29), "31 min": st(20.4, 31), "59 min": st(20.4, 59), "61 min": st(20.4, 61),
    "3 h": st(20.4, 180), "26 h": st(20.4, 1560),
    "unavailable": st("unavailable", 2), "unknown": st("unknown", 2), "a word": st("warm", 2), "nan": st("nan", 2), "inf": st("inf", 2),
    "68.9 °F": st(68.9, 2, "°F"), "0.0": st(0.0, 2), "85 (sensor fault)": st(85.0, 2), "-127 (sensor fault)": st(-127.0, 2), "no such entity": None,
}
A = za.ZoneAnswer
base = (A("Ground", ("sensor.g1",), "slab", 60.0), A("Upper", ("sensor.b1",), "direct", 40.0), A("Cellar", (), "none", 20.0))
for name, state in CASES.items():
    data = {**BASE, "outdoor_temp_entity": "sensor.outdoor", "room_temperature_entities": ["sensor.g1", "sensor.b1"]}
    try:
        groups = made(base, data)
    except Exception as e:  # the form refuses an unheated zone said this way
        groups = made(base[:2], data)
    groups = [dict(g) for g in groups]
    groups[1]["sensor_entity"] = "sensor.b1"
    states = {"sensor.g1": st(21.2, 2)}
    if state is not None:
        states["sensor.b1"] = state
    coord, entry = house((), {}, stored=groups, states=states, extra={"room_temperature_entities": ["sensor.g1", "sensor.b1"]})
    try:
        cycle(coord)
    except Exception as e:
        print(f"{name:22s} the cycle failed: {type(e).__name__} {str(e)[:80]}"); continue
    a = attrs(coord, entry)
    row = a["zones"][1]
    ctx = coord._opt_ctx if hasattr(coord, "_opt_ctx") else None
    import heatpump_optimizer.coordinator as cm
    c = cm._ctx_of(coord)
    solver = zone_temperatures(c._thermal_params, c._current_state)[0].tolist()
    series = a.get("zone_forecast") or {}
    first = None
    if isinstance(series, dict):
        v = series.get(row["group_id"]); first = v[0] if v else None
    elif series:
        first = series[0]
    print(f"{name:22s} row {row['temperature']!s:>7} measured {row['measured']!s:5} age {row['age_minutes']!s:>6} | solver {solver[1]:.2f} | the plan's first {str(first)[:60]} | problems {[p for p in (coord.data.get('problem_messages') or [])][:2]}")
