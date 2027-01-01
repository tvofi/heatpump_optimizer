"""Closed loop of the power-feedback law on a flow set-point: pump, water and the production arbiter (#5064).

    PYTHONPATH=tests/hastub python3 dev/audit/harnesses/r13_setpoint_climb.py [--tree DIR] [--hours 3] [--grid | --case k=v ...]

``--tree`` runs another checkout's ``custom_components`` and ``tests/plants.py`` under the same plant, so two releases are
compared on one physics. The plant: supply = return + 2.5 K per electrical kW (COP 4), lagged two minutes; the pump moves
its power 0.4 kW per minute and K of (set-point less supply), stops at set-point plus ``stop_k`` and starts at set-point less
``start_k`` after three minutes off, each start running three minutes at 1.5 kW. ``const`` holds the supply reading (the null
control). One row per case: mean draw, energy, starts an hour, share of minutes at or over the supply, writes an hour.
"""
import argparse, asyncio, itertools, math, random, sys
from datetime import timedelta
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument("--tree", default=str(Path(__file__).resolve().parents[3]))
ap.add_argument("--hours", type=float, default=3.0)
ap.add_argument("--grid", action="store_true")
ap.add_argument("--case", nargs="*", default=[])
ap.add_argument("--label", default="")
args = ap.parse_args()
for sub in ("tests/hastub", "tests", "."):
    sys.path.insert(0, str(Path(args.tree, sub)))
import plants as pl  # noqa: E402
pa = pl._fb_pa

COP = 4.0  # heat per electrical kW


def run(step=1.0, sensor=1.0, plan=0.5, low=0.53, top=4.0, pmin=None, stop_k=2.0, start_k=2.0, supply=45.0, kw=1.5,
        const=False, hours=args.hours, seed=7, load=None, lo=20, hi=60, outage=None, trace=False, k=2.5, cap=1.0, bias=0.0):
    pmin = low if pmin is None else pmin
    rng = random.Random(seed)
    c = pl._FbCoord(unit="flow", feedback=True, ceiling=55.0, plan_kw=plan, step=step, lift=start_k + 0.5)
    c._optimization_result.power_schedule = [plan] * 24
    for p in (c._thermal_model.params, c._thermal_params):
        p.min_electrical_power = low
    c._thermal_params.max_electrical_power = top
    st = c.hass.states.get(pl._FB_SET); st.attributes.update(min=lo, max=hi); st.state = f"{supply:.1f}"
    held = pa.state_for(c); held.loaded = True
    water, sup, reg, on, off_min, prog = supply - k * kw, supply, supply, True, 9.0, 0.0
    load = COP * max(plan, pmin) * 0.9 if load is None else load
    frozen = supply
    starts = at_over = ran = nw = seen = 0
    kwh, rows = 0.0, []
    for m in range(int(hours * 60)):
        passes = [0] + ([rng.randint(5, 55)] if rng.random() < 0.34 else [])
        for s in range(0, 60, 10):
            now = pl._FB_T0 + timedelta(minutes=m, seconds=s)
            for at in passes:
                if s <= at < s + 10:
                    c.power = round(kw if on else 0.0, 3)
                    read = frozen if const else sup
                    c.hass.states.get(pl._FB_RETURN).state = f"{math.floor(read / sensor + 0.5) * sensor:.2f}"
                    dark = outage and outage[0] <= m < outage[1]
                    st.state = "unavailable" if dark else f"{reg:.1f}"
                    asyncio.run(pa._arbitrate(c, held, c.arbiter_inputs(), "control", now + timedelta(seconds=at - s)))
                    for _d, _s, data in c.hass.services.calls[seen:]:
                        if (data or {}).get("entity_id") == pl._FB_SET:
                            reg = min(max(float(data["value"]), lo), hi); nw += 1
                    seen = len(c.hass.services.calls)
            dt = 1 / 6
            if not on:
                off_min += dt
                if off_min >= 3 and sup - bias <= reg - start_k:
                    on, prog, kw, starts = True, 3.0, max(1.5, pmin), starts + 1
            elif prog > 0:
                prog -= dt
            elif sup - bias >= reg + stop_k:
                on, off_min, kw = False, 0.0, 0.0
            else:
                kw = min(max(kw + 0.4 * (reg - sup + bias) * dt, pmin), top)
            p = kw if on else 0.0
            kwh += p * dt / 60
            water += (COP * p - load) * dt / 60 / cap
            sup += (water + k * p - sup) * min(1.0, dt / 2)
        ran += on; at_over += on and reg >= sup
        rows.append((m, round(kw if on else 0.0, 2), round(sup, 2), reg, round(getattr(held, "offset_k", 0.0), 2)))
    if trace:
        for r in rows[:: max(1, len(rows) // 90)]: print("   ", *r)
    return dict(kw=kwh / hours, kwh1=sum(r[1] for r in rows[:60]) / 60, starts=starts / hours, over=at_over / max(ran, 1), writes=nw / hours,
                last=sum(r[1] for r in rows[-60:]) / 60, maxkw=max(r[1] for r in rows), off=held.offset_k if hasattr(held, "offset_k") else 0.0)


def show(name, r):
    print(f"{args.label}{name}: first hour {r['kwh1']:.2f} kWh, mean {r['kw']:.2f} kW, last hour {r['last']:.2f}, top {r['maxkw']:.2f}, starts/h {r['starts']:.1f}, "
          f"at or over supply {r['over']:.0%}, writes/h {r['writes']:.0f}", flush=True)


if __name__ == "__main__":
    kv = {k: (v == "1" if k in ("const", "trace") else tuple(map(float, v.split(','))) if k == "outage" else float(v)) for k, v in (a.split("=") for a in args.case)}
    if args.grid:
        for step, sensor, plan, low, stop_k in itertools.product((0.1, 0.5, 1.0, 2.0), (0.1, 1.0), (0.5, 1.0, 2.0, 4.0), (0.0, 0.53), (1.0, 2.0, 5.0)):
            show(f"step {step} sensor {sensor} plan {plan} min {low} stop {stop_k}",
                 run(step=step, sensor=sensor, plan=plan, low=low, pmin=max(low, 0.2), top=6.0, stop_k=stop_k, **kv))
    else:
        show(" ".join(args.case) or "default", run(**kv))
