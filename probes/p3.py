"""Real payloads for 1, 2, 3, 8 and 32 zones made by the options form's code: recorded sizes, and the states for the real card (nzone-publish)."""
import time
from lib import *
A = za.ZoneAnswer
OUT = sys.argv[1]
KS = [int(k) for k in sys.argv[2].split(",")]
NAMES = ["Kök & vardagsrum", "Sovrum \"övre\"", "Källare <kall>", "Gästhus", "Verkstad", "Kontor", "Badrum", "Hall"]

def answers(k, long):
    out = []
    for i in range(k):
        name = (f"Zone {i:02d} " + "\"ö\\&<" * 8)[:40] if long else NAMES[i % 8] + (f" {i // 8 + 1}" if i >= 8 else "")
        kind = "slab" if i % 3 == 0 else "direct" if i % 3 == 1 or k < 3 else "none"
        out.append(A(name, (f"sensor.room_{i}", f"climate.room_{i}") if k <= 16 else (f"climate.room_{i}",), kind, 20.0 + i, day_c=12.0 if kind == "none" else 20.0 + i % 3, night_c=None))
    return tuple(out)

def unrecorded(ent):
    got = set()
    for c in type(ent).__mro__:
        got |= set(getattr(c, "_unrecorded_attributes", ()) or ())
        got |= set(getattr(c, "_entity_component_unrecorded_attributes", ()) or ())
    return got

res = {}
for k in KS:
    for long in ((False, True) if k == 32 else (False,)):
        ans = answers(k, long)
        now = datetime.now(timezone.utc)
        said = {}
        for i in range(k):
            if k <= 16: said[f"sensor.room_{i}"] = 20.0 + 0.1 * i
            said[f"climate.room_{i}"] = FakeState("heat", attributes={"current_temperature": 20.2 + 0.1 * i, "temperature": 21.0, "hvac_action": "idle"}, last_updated=now - timedelta(minutes=4))
        coord, entry = house(ans, said)
        t = time.time(); cycle(coord); took = time.time() - t
        entry.runtime_data = coord
        ents = []
        asyncio.run(sn.async_setup_entry(coord.hass, entry, lambda e, *a, **kw: ents.extend(e)))
        states, big = {}, []
        for e in ents:
            e.hass = coord.hass
            try:
                at = getattr(e, "extra_state_attributes", None) or {}
                val = e.native_value
            except Exception as err:  # noqa: BLE001
                print("   raised", type(e).__name__, repr(err)[:120]); continue
            key = getattr(e, "translation_key", None) or getattr(e, "_attr_translation_key", None) or type(e).__name__
            kept = {a: v for a, v in at.items() if a not in unrecorded(e)}
            n = len(json.dumps(kept, ensure_ascii=False, separators=(",", ":"), default=str).encode())
            big.append((n, key, type(e).__name__))
            states[f"sensor.heat_pump_optimizer_{key}"] = {"state": str(val), "attributes": json.loads(json.dumps(at, default=str))}
        big.sort(reverse=True)
        a = attrs(coord, entry)
        size = lambda n: len(json.dumps(a[n], ensure_ascii=False, separators=(",", ":")).encode())
        print(f"{k} zones{' long names' if long else ''}: cycle {took:.1f} s; plan rows {len(a['forecast'])}; zones {size('zones')} bytes, zone_forecast {size('zone_forecast')} bytes, both {size('zones') + size('zone_forecast')}; series lengths {sorted({len(v) for v in a['zone_forecast'].values()})}", flush=True)
        print("   largest recorded:", big[:4])
        print("   ids:", [g.group_id for g in coord._ctx._thermal_params.zone_groups][:4], "longest", max(len(g.group_id) for g in coord._ctx._thermal_params.zone_groups))
        res[f"{k}{'L' if long else ''}"] = {"states": states, "zones": a["zones"], "zone_forecast": a["zone_forecast"]}
        json.dump(res, open(OUT, "w"))
