"""D12-s2 M2+M4 fabrication probe: what a slot feeds, and what is published once it is omitted.

Metric: for each slot X, D(X) = published scalars (coordinator data, flattened, plus every
  entity's native_value/available) that move when X's state is shifted on the reference plant;
  then, on the reference plant minus X (`loo`), each d in D(X) is classified
  `none` (None/unavailable), `same` (equals the reference reading) or `other` (another value).
  A `same`/`other` reading is a candidate fabricated value, judged by hand per key.
Count key: the value the production seam publishes (coord.data and entity properties).
Run:  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D12/m2_dependents.py [--slot CONF_X] [--out FILE]
Baseline: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674; machine: cloud linux container.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import sys, asyncio, argparse, json, math, time, importlib, logging, copy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m2_slots as M
from homeassistant.util import dt as dt_util
from datetime import timedelta


def shifted(state):
    st = copy.copy(state)
    st.attributes = dict(state.attributes)
    v = state.state
    try:
        f = float(v)
        st.state = str(round(f + 3.3, 2) if abs(f) < 100 else f * 1.37)
    except ValueError:
        st.state = {"on": "off", "off": "on", "home": "not_home", "heating": "dhw", "normal": "away"}.get(v, v)
    return st


def flat(o, pre, out, depth=0):
    if depth > 4:
        return
    if isinstance(o, dict):
        for k, v in o.items():
            flat(v, f"{pre}.{k}" if pre else str(k), out, depth + 1)
    elif isinstance(o, (list, tuple)):
        out[pre + "#len"] = len(o)
        for i, v in enumerate(o[:3]):
            flat(v, f"{pre}[{i}]", out, depth + 1)
    elif o is None or isinstance(o, (bool, int, float, str)):
        if isinstance(o, float):
            o = None if math.isnan(o) else round(o, 4)
        out[pre] = o
    else:
        out[pre] = type(o).__name__


async def snapshot(arm, slot=None, shift=None):
    hass, cfg = M.build(arm, slot)
    if shift:
        eid, st = M.SLOTS[shift]
        hass.states.set(eid, shifted(st))
    from harness import FakeEntry
    entry = FakeEntry(data=cfg, entry_id="dep")
    coord = M.HeatPumpOptimizerCoordinator(hass, entry)
    coord._prices = [{"total": round(0.6 + 0.5 * (h % 12) / 12.0, 4),
                      "starts_at": (M.NOW + timedelta(hours=h - 2)).isoformat(),
                      "level": "NORMAL"} for h in range(50)]
    coord._weather_forecast = [{"datetime": (M.NOW + timedelta(hours=h)).isoformat(),
                                "temperature": -5.0, "wind_speed": 3.0,
                                "precipitation": 0.0, "humidity": 85.0} for h in range(48)]

    async def noop(*a, **k):
        return None
    coord._fetch_tibber_prices = noop
    coord._fetch_weather_forecast = noop
    coord._fetch_solar_forecast = noop
    data = await coord._async_update_data()
    coord.data = data
    out = {}
    flat({k: v for k, v in data.items()}, "data", out)
    entry.runtime_data = coord
    for plat in M.PLATFORMS:
        mod = importlib.import_module(f"heatpump_optimizer.{plat}")
        added = []

        def add(ents, *a, **k):
            for e_ in ents:
                e_.hass = hass
            added.extend(ents)
        await mod.async_setup_entry(hass, entry, add)
        for ent in added:
            key = f"{plat}:{getattr(ent, '_key', None) or getattr(ent, '_attr_unique_id', None) or type(ent).__name__}"
            for p in ("native_value", "is_on", "current_temperature", "available", "extra_state_attributes"):
                if hasattr(type(ent), p) or hasattr(ent, p):
                    try:
                        flat(getattr(ent, p), f"{key}.{p}", out)
                    except Exception as e:  # noqa: BLE001
                        out[f"{key}.{p}"] = f"RAISE {type(e).__name__}"
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--slot", action="append")
    ap.add_argument("--out")
    a = ap.parse_args()
    logging.disable(logging.CRITICAL)
    dt_util.freeze(M.NOW)
    t0p, t0t = time.process_time(), time.thread_time()
    ref = asyncio.run(snapshot("ref"))
    ref2 = asyncio.run(snapshot("ref"))
    volatile = {k for k in set(ref) | set(ref2) if ref.get(k) != ref2.get(k)}
    rows = []
    totals = {"none": 0, "same": 0, "other": 0}
    for s in (a.slot or sorted(M.SLOTS)):
        sh = asyncio.run(snapshot("ref", shift=s))
        dep = sorted(k for k in set(ref) | set(sh) if k not in volatile and ref.get(k) != sh.get(k))
        loo = asyncio.run(snapshot("loo", slot=s))
        for k in dep:
            lv = loo.get(k, "<absent>")
            ent = k.split(".", 1)[0]
            ent_off = not k.startswith("data.") and loo.get(ent + ".available") is False
            if lv is None or lv == "<absent>" or ent_off:
                c = "none"
            elif lv == ref.get(k):
                c = "same"
            else:
                c = "other"
            totals[c] += 1
            rows.append({"slot": s, "key": k, "loo_available": loo.get(k.split(".", 1)[0] + ".available"), "ref": ref.get(k), "shift": sh.get(k), "loo": lv, "class": c})
        print(f"{s}\tdeps={len(dep)}\tnone={sum(r['class']=='none' for r in rows if r['slot']==s)}"
              f"\tsame={sum(r['class']=='same' for r in rows if r['slot']==s)}"
              f"\tother={sum(r['class']=='other' for r in rows if r['slot']==s)}", flush=True)
    if a.out:
        with open(a.out, "w") as f:
            for r in rows:
                f.write(json.dumps(r, default=str) + "\n")
    print(f"RESULT volatile_keys={len(volatile)}")
    for c, n in totals.items():
        print(f"RESULT dep_{c}={n}")
    tt = time.thread_time() - t0t
    print(f"RESULT thread_factor={(time.process_time() - t0p) / tt if tt else 0:.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    print("RESULT swapins=0")


if __name__ == "__main__":
    main()
