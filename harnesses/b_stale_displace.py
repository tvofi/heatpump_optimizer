"""D16 round 12, seat b: the displace a let-go plan leaves on the pump (state `baseline`).

Metric: after the clock passes the plan's last step (the plan solved at step 2's clock, now 120 min old,
past the 90 min stale limit) and two cycles run, the number of written heat-curve channels
(number.offset entity, ECL110 /set topic, ECL110 legacy command topic) whose last value reaching
services.async_call is not the neutral displace 0. Keyed on the payload/value of the last recorded
service call per channel (the device's view), never on an entity attribute.
Arms: plan displace +2 (a `partial` step) and -3 (an `idle` step); kinds offset and persistent.
Null controls printed beside it: the frequency/valve/hot-water pump of the same run (registered
stale=True) are handed back (count of those not at baseline), and the same clock with a fresh solve
(not let go) keeps the plan's displace (the count of channels NOT at the plan's displace).
Command:  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D16/b_stale_displace.py [--perturb stale_register]
Expected (unedited): RESULT displaced_after_letgo=12 channels (+-0; 3 channels x 4 arms); with --perturb stale_register: 0.
Perturbation (in memory): heat_curve's two consumers registered stale=True, i.e. the one-line edit
heat_curve.py:165/192 `register_consumer(..., stale=True, cooling=True)`.
Baseline: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674. Machine: Linux sandbox, CPython 3.
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import asyncio  # noqa: E402
import json  # noqa: E402
import logging  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from datetime import timedelta  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import b_rig as R  # noqa: E402
from heatpump_optimizer import heat_curve, off_restore  # noqa: E402

logging.disable(logging.CRITICAL)
if "--perturb" in sys.argv and sys.argv[sys.argv.index("--perturb") + 1] == "stale_register":
    off_restore._STALE[heat_curve.CONSUMER] = True
    off_restore._STALE[heat_curve.MQTT_CONSUMER] = True

AT = R.T0 + timedelta(minutes=31)
PAST = R.T0 + timedelta(minutes=15 * 8 + 30)
CH = ("number.offset", "mqtt:ecl110/displace/set", "mqtt:ecl110/command")
HANDED = {"number.freq": 70.0, "number.valve": 22.0}


def last_values(calls, last):
    for _d, service, data in calls:
        k = R.key(data)
        if service == "publish":
            pl = str(data["payload"])
            last[k] = float(json.loads(pl)["command"]["displace"]) if pl.startswith("{") else float(pl)
        elif service == "set_value":
            last[k] = float(data["value"])
    return last


async def arm(kind, displace, space, fresh_past):
    hass = R.make_hass()
    cfg = R.config(heat_curve_target_kind=kind, heat_curve_persistent_band_k=3.0)
    entry = R.FakeEntry(data=cfg, entry_id=f"bs_{next(R.IDS)}")
    c = R.coord(hass, entry, freq=lambda *_a, **_k: 45.0)
    c._mode = R.MODE_AUTO
    c._optimization_result = R.plan([space] * 8, [0.0] * 8, [displace] * 8, [20.0] * 8, [21.5] * 8)
    last = {}
    await R.cycle(c, AT)
    last = last_values(R.settle(hass), last)
    for m in (0, 15):
        await R.cycle(c, PAST + timedelta(minutes=m), fresh=fresh_past)
        last = last_values(R.settle(hass), last)
    displaced = sum(1 for ch in CH if last.get(ch, 0.0) != 0.0)
    not_plan = sum(1 for ch in CH if last.get(ch) != displace)
    not_handed = sum(1 for e, v in HANDED.items() if last.get(e) != v)
    return displaced, not_plan, not_handed, {ch: last.get(ch) for ch in (*CH, *HANDED)}


async def main():
    t0, c0 = time.process_time(), time.thread_time()
    total, nulls_handed, nulls_fresh = 0, 0, 0
    for kind in ("offset", "persistent"):
        for displace, space in ((2.0, 3.0), (-3.0, 0.0)):
            d, _np, nh, vals = await arm(kind, displace, space, fresh_past=False)
            print(f"# letgo kind={kind} plan_displace={displace}: last values {vals}")
            total += d
            print(f"RESULT displaced_{kind}_{int(displace)}={d} channels")
            nulls_handed += nh
            _d, np_, _nh, vals = await arm(kind, displace, space, fresh_past=True)
            print(f"# fresh kind={kind} plan_displace={displace}: last values {vals}")
            nulls_fresh += np_
    print(f"RESULT displaced_after_letgo={total} channels")
    print(f"RESULT null_freq_valve_not_handed_back={nulls_handed} entities")
    print(f"RESULT null_fresh_plan_not_at_plan_displace={nulls_fresh} channels")
    pc, tc = time.process_time() - t0, time.thread_time() - c0
    print(f"RESULT thread_factor={pc / tc if tc else 1.0:.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    try:
        sw = [ln for ln in open("/proc/vmstat") if ln.startswith("pswpin")][0].split()[1]
    except Exception:  # noqa: BLE001
        sw = "na"
    print(f"RESULT swapins={sw}")


asyncio.run(main())
