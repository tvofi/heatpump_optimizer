"""The detectors of snow, heater and outage, one random life after another, with restarts, broken stores and clock steps.
The same lives in both trees: the outputs are compared line by line."""
from rig2 import *
import random, json, hashlib
import numpy as np
from heatpump_optimizer import const
from heatpump_optimizer import pump_signals
CFG = dict(BASE, snow_roof_factor_enabled=True, outage_recovery_enabled=True, immersion_feedback_enabled=True, outdoor_temp_entity="sensor.outdoor", dhw_tank_volume=180.0)
ODD = ["garbage", 5, None, "2027-01-10T00:00:00", "2027-01-10T00:00:00+01:00", "2199-01-01T00:00:00+00:00", ["x"], {"a": 1}, True, float("nan")]
def state(co, now):
    if HEAD:
        s, i, p = co._roof_snow, co._immersion, co._power_cut
        return [round(s.accum_cm, 6), str(s.read_at), str(s.heavy_at), i.active, list(i.events), list(i.log.evidence), str(p.recovery_until), str(p.dhw_until), p.recovering(now)]
    rec = co._outage_recovery_until is not None and C.utc_elapsed_seconds(co._outage_recovery_until, now) > 0
    return [round(co._snow_accum_cm, 6), str(co._snow_accum_last), str(co._last_heavy_snow), co._immersion_active, list(co._immersion_events), list(co._immersion_log.evidence), str(co._outage_recovery_until), str(co._outage_dhw_until), rec]
async def life(seed):
    r = random.Random(seed); now = datetime(2027, 1, 1, tzinfo=timezone.utc) + timedelta(hours=r.randint(0, 24 * 120)); out = []
    hass, entry = LoopHass({}), FakeEntry(data=dict(CFG)); sensors(hass, now, -3.0); weather(hass, now, -3.0, {"weather.home": {"forecast": []}}); co = make(hass, entry, now); tick = now.isoformat()
    for _ in range(r.randint(5, 60)):
        now += timedelta(minutes=r.choice([5, 15, 15, 15, 30, 60, 240, 1500, 4000, -30, -600])); dt_util.freeze(now)
        k = r.random()
        try:
            if k < 0.08:   # a restart: what was stored, perhaps broken, is read by a new object
                doc = json.loads(json.dumps(C._event_memory(co)))
                if r.random() < 0.4:
                    key = r.choice(["snow_accum_cm", "snow_accum_last", "last_heavy_snow", "immersion_events"]); doc[key] = r.choice(ODD)
                    if key.startswith("imm") and r.random() < 0.7: doc[key] = r.sample(ODD, 4)
                if r.random() < 0.1: doc.pop(r.choice(sorted(doc)))
                co = make(hass, entry, now); early = r.random() < 0.3
                if early: co._update_snow_memory(now, np.array([2.0]))
                C._load_event_memory(co, doc); co._detect_outage(r.choice([tick, tick, None, "garbage", (now + timedelta(hours=5)).isoformat()]), r.random() < 0.1); out.append("restart")
            tick = now.isoformat()
            damp = co._update_snow_memory(now, np.array([r.choice([0, 0, 0.3, 2.0, 5.0, float("nan") if r.random() < 0.02 else 1.0])]) if r.random() < 0.95 else np.array([]))
            co._measured_power = r.choice([None, 0.5, 3.0, 9.0, 12.0, 12.0]); co._commanded_power = lambda v=r.choice([0.0, 2.0, 5.0]): v
            co._detect_immersion(); m = co._immersion_dhw_margin(now); h = co._outage_dhw_hold(now)
            out.append([bool(damp), m, h, state(co, now)])
        except Exception as e: out.append(f"RAISED {type(e).__name__}: {str(e)[:80]}")
    return hashlib.sha256(json.dumps(out, default=str).encode()).hexdigest()[:16], sum(isinstance(o, str) and o.startswith("RAISED") for o in out), next((o for o in out if isinstance(o, str) and o.startswith("RAISED")), "")
async def main():
    print("TREE", "head" if HEAD else "base"); tot = 0
    for seed in range(1200):
        h, n, first = await life(seed); tot += n; print("life", seed, h, n, first)
    print("raised", tot)
asyncio.run(main())
