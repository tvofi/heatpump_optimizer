"""D0.M3: manual pins and power bounds hold in the shipped plan and in the stronger-start challenger alike.

METRIC  pin_breaches = steps where a forced-off space/hot-water step draws > 1e-6 kW, a forced-on step draws nothing, or
        space + hot water exceeds the pump maximum, over 8 prices x 2 weathers x 2 topologies (24 h, dhw, plain).
        Released pins (production's own safety release) are listed, not counted.
RUN     PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D0/s1/pins.py
PERTURB --no-bounds: `_apply_pins_to_bounds` returns the bounds unpinned; pin_breaches must go up.
SHA 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; machine: 4 vCPU Linux container. No timing is claimed.
"""
import sys
sys.path.insert(0, "dev/audit/rounds/round13/D0/s1")
from cells import build, total, om  # noqa: E402  (pins threads before numpy)
import contextlib, dataclasses  # noqa: E402,E401
from unittest import mock  # noqa: E402
import numpy as np  # noqa: E402
import race  # noqa: E402

PRICES = "winter_typical winter_extreme winter_narrow winter_moderate summer_typical summer_negative shoulder flat".split()
sp, dh = np.full(96, np.nan), np.full(96, np.nan)
sp[2 * 4:3 * 4], sp[17 * 4:19 * 4] = 1.0, 0.0
dh[12 * 4:14 * 4], dh[1 * 4:4 * 4] = 0.0, 0.0
bad = {"prod": 0, "starts": 0}
gaps, released = [], 0
off = mock.patch.object(om, "_apply_pins_to_bounds", lambda bounds, *a, **k: bounds) if "--no-bounds" in sys.argv else contextlib.nullcontext()
with off:
    for w in ("winter_cold", "shoulder"):
        for t in ("single-zone", "two-zone"):
            for p in PRICES:
                res = {}
                for arm in bad:
                    opt, inp = build(f"{p}/{w}/{t}/dhw/plain/24h")
                    inp = dataclasses.replace(inp, limits=dataclasses.replace(inp.limits, space_pins=sp.copy(), dhw_pins=dh.copy()))
                    with mock.patch.object(om, "_multi_start_minimize", race.Seam(np.asarray(inp.forecast.prices, float), strong=arm == "starts")):
                        r = opt.optimize(inputs=inp)
                    s, d = np.asarray(r.power_schedule, float), np.asarray(r.dhw_power_schedule, float)
                    free_s, free_d = set(r.manual_released_space or []), set(r.manual_released_dhw or [])
                    released += len(free_s) + len(free_d) if arm == "prod" else 0
                    bad[arm] += sum(s[i] > 1e-6 for i in np.where(sp == 0)[0] if i not in free_s) + sum(d[i] > 1e-6 for i in np.where(dh == 0)[0] if i not in free_d)
                    bad[arm] += sum(s[i] + d[i] <= 1e-6 for i in np.where(sp == 1)[0] if i not in free_s) + int((s + d > 6.0 + 2e-3).sum())
                    res[arm] = total(r)
                gaps.append(res["prod"] - res["starts"])
print(f"RESULT pin_breaches_prod={bad['prod']} steps\nRESULT pin_breaches_starts={bad['starts']} steps\nRESULT released_pins={released} steps")
print(f"RESULT starts_gap_pinned_max={max(gaps):.4f} score over {len(gaps)} cells, over 0.1: {sum(g > .1 for g in gaps)}")
import os, time  # noqa: E402,E401
from cells import swapins  # noqa: E402
print(f"RESULT thread_factor={time.process_time() / max(time.thread_time(), 1e-9):.3f}\nRESULT load1={os.getloadavg()[0]:.2f}\nRESULT swapins={swapins()}")
