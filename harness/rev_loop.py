"""Reviewer's own closed loop for #5064 (not the builder's plant).

usage: rev_loop.py <tree>   prints one JSON object {case: {...}}
Plant: two thermal nodes (return-side water volume and slab) with a fixed mass flow, heat loss to a room, a pump
whose compressor follows a PI law on (set-point - its own supply reading), continuous physics at 5 s, one arbiter
pass a minute at a case-specific second. The coordinator stub is tests/plants.py's _FbCoord (stub only).
"""
import asyncio, itertools, json, math, sys
from concurrent.futures import ProcessPoolExecutor
from datetime import timedelta
from pathlib import Path

TREE = Path(sys.argv[1]).resolve()
sys.path[:0] = [str(TREE / d) for d in ("custom_components", "tests/hastub", "tests")]
import plants as P  # noqa: E402

PA = P._fb_pa
assert Path(PA.__file__).is_relative_to(TREE)


ORIG = PA._learn_offset


def ABL(held, rec, now, draw):  # counterfactual: a stop under a coarse-step write teaches the sensor offset nothing
    if not draw and (rec.gap_k > 0.31 or getattr(rec, "_coarse", False)):
        rec._coarse, rec.seen, rec.draw_kw, rec.running = True, now, draw, False
        return
    if draw:
        rec._coarse = False
    ORIG(held, rec, now, draw)


def loop(step=1.0, sensor=1.0, plan=0.5, pmin=0.4, top=4.0, stop_k=2.0, start_k=2.0, sup0=45.0, ret_unit=False,
         minutes=180, bias=0.0, loss=0.12, room=21.0, feedback=True, ceiling=55.0, sec=7, limits=(None, None), cap=0.12, kill=None, abl=False):
    c = P._FbCoord(unit="return" if ret_unit else "flow", feedback=feedback, ceiling=ceiling, plan_kw=plan, step=step,
                   lift=start_k + 0.5, limits=limits)
    c._thermal_model.params.min_electrical_power = c._thermal_params.min_electrical_power = pmin
    c._thermal_params.max_electrical_power = top
    st, held = c.hass.states.get(P._FB_SET), PA.state_for(c)
    st.attributes.update(min=20, max=60)
    held.loaded = True
    PA._learn_offset = ABL if abl else ORIG
    flow = 0.9  # kW/K, water side
    kw, integ = 1.2, 0.0
    sup = sup0
    ret = sup - 3.5 * kw / flow
    slab, reg = ret - 1.0, sup0
    on, off_t, starts, seen, e, first, trace, over, mins = True, 0.0, 0, 0, 0.0, None, [], 0, 0
    dt = 5 / 60
    for m in range(minutes):
        for s in range(0, 60, 5):
            if s <= sec < s + 5:
                c.power = round(kw if on else 0.0, 3)
                ctl = ret if ret_unit else sup
                c.hass.states.get(P._FB_RETURN).state = f"{math.floor((ctl + bias) / sensor + 0.5) * sensor:.2f}"
                st.state = f"{reg:.1f}"
                asyncio.run(PA._arbitrate(c, held, c.arbiter_inputs(), "control", P._FB_T0 + timedelta(minutes=m, seconds=sec)))
                for _d, _s, data in c.hass.services.calls[seen:]:
                    if (data or {}).get("entity_id") == P._FB_SET:
                        reg = min(max(float(data["value"]), 20.0), 60.0)
                seen = len(c.hass.services.calls)
            ctl = ret if ret_unit else sup
            if kill == m and s == 0:
                on, off_t, kw = False, 0.0, 0.0
            if on:
                err = reg - ctl
                if err <= -stop_k:
                    on, off_t, kw = False, 0.0, 0.0
                else:
                    integ = min(max(integ + 0.15 * err * dt, pmin), top)
                    kw = min(max(integ + 0.25 * err, pmin), top)
            else:
                off_t += dt
                if off_t >= 3 and ctl <= reg - start_k:
                    on, starts, integ, kw = True, starts + 1, 1.0, 1.0
            q = 3.5 * kw
            e += kw * dt / 60
            sup += ((ret + q / flow) - sup) * min(1, dt / 1.5)
            ret += (flow * (sup - ret) - 0.9 * (ret - slab)) * dt / 60 / cap
            slab += (0.9 * (ret - slab) - loss * (slab - room)) * dt / 60 / 3.0
        trace.append((round(reg, 1), round(sup, 2)))
        if m == 59:
            first = e
    return dict(kwh60=round(first, 3), kwh=round(e, 3), plan_kwh=plan * minutes / 60, starts=starts,
                set_max=max(t[0] for t in trace), set_last=trace[-1][0], sup_max=max(t[1] for t in trace),
                climb=round(max(t[0] for t in trace[5:]) - trace[4][0], 1))


CASES = {}
for step, sensor, stop_k in itertools.product((0.1, 0.5, 1.0, 2.0), (0.1, 1.0), (0.5, 1.0, 2.0, 4.0)):
    CASES[f"lowplan step={step} sens={sensor} stop={stop_k}"] = dict(step=step, sensor=sensor, stop_k=stop_k, start_k=min(stop_k, 2.0), loss=0.06)
for plan in (1.0, 2.0, 3.0):
    CASES[f"plan={plan} step=1"] = dict(plan=plan, loss=0.1 * plan, sup0=40.0)
    CASES[f"plan={plan} step=0.1 (null)"] = dict(plan=plan, step=0.1, sensor=0.1, loss=0.1 * plan, sup0=40.0)
for b in (-0.8, -0.4, 0.4, 0.8):
    CASES[f"bias={b} step=1"] = dict(bias=b, loss=0.06)
for step in (0.1, 0.5, 1.0):
    CASES[f"return step={step}"] = dict(step=step, sensor=0.1, ret_unit=True, sup0=34.0, ceiling=40.0, loss=0.1)
    CASES[f"option off step={step} (null)"] = dict(step=step, feedback=False, loss=0.06)
CASES["low limit 44 step=1"] = dict(limits=("44", None), loss=0.06)
CASES["cold start 30 step=1"] = dict(sup0=30.0, loss=0.06)


def run(item):
    return item[0], loop(**item[1])


if __name__ == "__main__":
    with ProcessPoolExecutor(2) as ex:
        print(json.dumps(dict(ex.map(run, CASES.items()))))
