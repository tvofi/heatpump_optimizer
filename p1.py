import h
from datetime import datetime, timedelta, timezone
from h import Home, run, issues, REG
from homeassistant.helpers import issue_registry as ir
D = "heatpump_optimizer"
import itertools
IDS = itertools.count()
def show(tag, home): print(tag, [(f"{t:%d %H:%M}", i, u, m) for t, i, u, _g, m in home.out] or "NOTHING SENT")
async def store():
    home = await Home(eid="e" + str(next(IDS))).start()
    for name, key in (("price_model", "store_version_newer"), ("snapshots", "store_version")):
        issues.create_issue(home.hass, D, f"store_version_{D}_{home.eid}_{name}", is_fixable=False, severity=ir.IssueSeverity.WARNING,
                            translation_key=key, translation_placeholders={"store": f"{D}_{home.eid}_{name}", "stored": "3", "reads": "2"})
    issues.set_issue(home.hass, "scenario_external_offer", True, fixable=True, data={"entry_id": home.eid})
    issues.set_issue(home.hass, "price_feed_stale", True, placeholders={"error": "x"}, entry_id=home.eid)   # the null
    for _ in range(48): await home.cycle()
    show("store notices, 24 h after:", home); print("  shown in Repairs:", sorted(REG.shown()))
async def silent(problem):
    home = await Home(eid="e" + str(next(IDS))).start()
    for _ in range(8): await home.cycle()
    for i in range(2 * 24 * 5):   # the thermometer gives nothing; the house cools behind it
        home.coord.room = None
        await home.cycle(input_problems=[{"input": "indoor_temp_entity", "entity_id": "sensor.indoor", "problem": problem,
                                          "age_minutes": 200.0 + 30 * i if problem == "stale" else None, "max_age_minutes": 180.0}])
    show(f"only thermometer {problem} for 5 days:", home); print("  shown in Repairs:", sorted(REG.shown()))
run(store)
for p in ("stale", "unavailable", "missing_entity"): run(lambda p=p: silent(p))
async def cold(hour):
    home = await Home(t0=datetime(2027, 1, 11, hour, tzinfo=timezone.utc), eid="c" + str(hour)).start()
    for i in range(2 * 24 * 5):
        home.coord.room = max(8.0, 17.9 - 0.05 * i); await home.cycle()
    return [t for t, i, *_ in home.out if i == "house_cold"]
night = lambda t: t.hour >= 22 or t.hour < 7
rows = {hr: run(lambda hr=hr: cold(hr)) for hr in range(24)}
for hr, ts in rows.items():
    if hr % 6 == 0: print("cold from", hr, [f"{t:%d %H:%M}" for t in ts])
woken = {hr: len({t.date() for t in ts[2:] if night(t)}) for hr, ts in rows.items()}
print("homes of 24 told again at night (22-07) after the first two messages:", sum(1 for n in woken.values() if n), "; nights woken in 5 days:", woken)
