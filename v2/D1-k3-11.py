"""V2 for D1-k3-11.
Metric A (ingress): rows accepted by prices_from_entity_attributes and
prices_from_tibber_payload with |total| >= 1e4 per kWh, over magnitudes 1e4..1e300.
Metric B (published): one full coordinator cycle each with one hour at 1e6 and at 1e9;
count published float fields whose value grows by >=100x between the two runs
(i.e. track the injected magnitude), plus optimization_status.
"""
import os, sys, asyncio, logging, tempfile, math
sys.path.insert(0, "tests"); sys.path.insert(0, "custom_components")
os.environ.setdefault("HPO_PLANDATA", tempfile.mkdtemp(prefix="v2px_"))
logging.disable(logging.CRITICAL)
from datetime import datetime, timedelta, timezone
from harness import FakeEntry, FakeHass, FakeState
from homeassistant.util import dt as dtu
import heatpump_optimizer as integ
from heatpump_optimizer import price_model as pm

UTC = timezone.utc
START = datetime(2026, 1, 12, 0, 0, tzinfo=UTC)
mags = [1e4, 1e6, 1e12, 1e100, 1e300]
acc_e = acc_t = 0
for m in mags:
    rows = [{"start": (START + timedelta(hours=h)).isoformat(), "value": 1.0} for h in range(24)]
    rows[5]["value"] = m
    out = pm.prices_from_entity_attributes({"raw_today": rows, "unit_of_measurement": "SEK/kWh"})
    acc_e += sum(1 for r in out if abs(r["total"]) >= 1e4)
    tib = {"data": {"viewer": {"homes": [{"currentSubscription": {"priceInfo": {"today": [
        {"total": r["value"], "startsAt": r["start"]} for r in rows]}}}]}}}
    out = pm.prices_from_tibber_payload(tib)
    acc_t += sum(1 for r in out if abs(r["total"]) >= 1e4)
print(f"RESULT ingress_entity_accepted={acc_e} of {len(mags)}; ingress_tibber_accepted={acc_t} of {len(mags)}")

CFG = {"price_source": "entity", "price_entity": "sensor.prices", "weather_entity": "weather.home",
       "indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor"}
def cycle(mag, tag):
    dtu.freeze(START + timedelta(hours=3, minutes=2))
    rows = [{"start": (START + timedelta(hours=h)).isoformat(), "value": 0.8 + 0.05 * (h % 6)} for h in range(48)]
    if mag is not None:
        rows[10]["value"] = mag
    hass = FakeHass()
    hass.states.set("sensor.indoor", FakeState("20.5", unit="°C"))
    hass.states.set("sensor.outdoor", FakeState("1.0", unit="°C"))
    hass.states.set("sensor.prices", FakeState("0.8", attributes={"raw_today": rows}))
    e = FakeEntry(data=dict(CFG), entry_id=f"v2px_{tag}")
    asyncio.run(integ.async_setup_entry(hass, e))
    d = asyncio.run(e.runtime_data._async_update_data())
    return {k: v for k, v in d.items() if isinstance(v, float) and math.isfinite(v)}, d.get("optimization_status")
a, sa = cycle(1e6, "a"); b, sb = cycle(1e9, "b"); c, sc = cycle(None, "c")
track = {k: (a[k], b[k]) for k in a if k in b and abs(a[k]) > 1e-9 and abs(b[k] / a[k]) >= 100}
print(f"  tracking fields: {track}")
print(f"  control fields with |v|>1e4: { {k: v for k, v in c.items() if abs(v) > 1e4} }")
print(f"RESULT tracking_fields={len(track)} status_1e6={sa} status_1e9={sb} status_control={sc}")
