"""A meter whose every report differs is never seen re-reporting, so its on-change limit (none) applies.
Metric dead_accepted: 1 when a reading 24 h old is accepted. --null: one repeated value before the silence."""
from common import *
from types import SimpleNamespace as NS
def main():
    for key in (C.CONF_HOUSE_POWER_ENTITY, C.CONF_POWER_ENTITY, C.CONF_PV_PRODUCTION_ENTITY, C.CONF_COP_ENTITY,
                C.CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY, C.CONF_INDOOR_TEMP_ENTITY, C.CONF_OUTDOOR_TEMP_ENTITY):
        class H(so.FakeHass): pass
        h = H(); t = so.NOW
        def st(v, up, rep): return NS(state=str(v), entity_id="sensor.x", attributes={"unit_of_measurement": "kW" if "power" in key or "pv_" in key else "°C" if "temp" in key else None}, last_updated=up, last_reported=rep, last_changed=up)
        seen = {}
        h.states.get = lambda e: seen["s"]
        now = [t]
        rd = inputs.InputReader(h, {key: "sensor.x"}, now=lambda: now[0])
        for i in range(1000):                       # one report a minute, never the same value twice
            now[0] = t + timedelta(minutes=i); seen["s"] = st(3 + i / 1000, now[0], now[0]); rd.read(key)
        if "--null" in sys.argv:
            seen["s"] = st(3.999, now[0], now[0] + timedelta(minutes=1)); now[0] += timedelta(minutes=1); rd.read(key)
        now[0] += timedelta(hours=24)
        r = rd.read(key)
        print(f"RESULT {key} dead_accepted={int(r.ok)} value={r.ok_value} limit_min={r.max_age_minutes} problem={r.problem}")
main()
