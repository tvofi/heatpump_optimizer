"""Round 3 spike: verify unconfounded own_solar (with solar_radiation fed) and
power_tariff (with mid-month peak_tracker history) actually change the plan
against their ordinary-day twin on rows3.json.
"""
import asyncio
import json
import sys
from datetime import datetime, timedelta
from pathlib import Path

ROOT = Path.cwd()
sys.path[:0] = [str(ROOT / "tests"), str(ROOT / "tests/hastub"), str(ROOT / "custom_components")]
sys.path.insert(0, str(Path(__file__).parent))

import numpy as np  # noqa: E402
import gen3  # noqa: E402
import generality_matrix as M  # noqa: E402
import house3  # noqa: E402
import read3  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402
from heatpump_optimizer import const as C, coordinator as cm, thermal_model as TM  # noqa: E402
from profiles import weather  # noqa: E402


def _run_with_feeds(cfg: dict, climate: str, price_shape: str, states: dict[str, str], *, feed_solar: bool, seed_peaks: list[float] | None):
    seen = []
    real_rip = cm._run_in_process
    cm._run_in_process = lambda fn, args, cancelled=None: (seen.append((getattr(fn, "__name__", "?"), args, r := fn(*args))), r)[-1]
    try:
        hass, coord = read3.make_hass_and_coord(cfg, climate, price_shape)
        house3._apply_states(hass, cfg, states)
        if feed_solar:
            _, _, _, so = (np.asarray(x, float) for x in weather(climate, datetime(2026, 1, 15)))
            coord._solar_radiation_forecast = [float(so[(i * 4) % len(so)]) for i in range(56)]
        if seed_peaks:
            coord._peak_tracker.month = read3.NOW.strftime("%Y-%m")
            coord._peak_tracker.peaks = list(seed_peaks)
            if hasattr(coord._peak_tracker, "peak_days"):
                coord._peak_tracker.peak_days = {}
        marks = []

        async def go():
            for k in range(3):
                dt_util.freeze(read3.NOW + timedelta(minutes=30 * k))
                m0 = len(hass.services.calls)
                await coord._async_update_data()
                for _ in range(5):
                    await asyncio.sleep(0)
                marks.append(len(hass.services.calls) - m0)

        asyncio.run(go())
    finally:
        cm._run_in_process = real_rip
        dt_util.freeze(None)

    solves = [s for s in seen if s[0] == "optimize_in_process"]
    r = solves[-1][2]
    r = getattr(r, "result", r)
    r = r[0] if isinstance(r, tuple) else r
    pw = np.asarray(r.power_schedule, float)
    dhw_raw = getattr(r, "dhw_power_schedule", None)
    dq = np.asarray(dhw_raw, float) if dhw_raw is not None and len(dhw_raw) else np.zeros_like(pw)
    pv_s = getattr(coord, "_pv_surplus", None)
    pv_sum = None if not pv_s else round(float(np.nansum(pv_s[1])) / 4.0, 4)
    thresh = solves[-1][1][0].config.peak_threshold_kw
    peak_p = solves[-1][1][0].config.peak_price_per_kw
    return {
        "kwh": round(float(np.nansum(pw)) / 4.0, 4),
        "dhw_kwh": round(float(np.nansum(dq)) / 4.0, 4),
        "writes": marks,
        "pv_surplus_kwh": pv_sum,
        "peak_threshold_kw": thresh,
        "peak_price_per_kw": peak_p,
        "max_kw": round(float(np.nanmax(pw + dq)), 4),
    }


def main():
    rows = json.loads(Path(sys.argv[1]).read_text())["houses"]
    _, _, spec = M.load_population()
    cases = [
        (85, "own_solar", True, None),
        (99, "own_solar", True, None),
        (29, "power_tariff", False, [1.5, 1.5, 1.5]),
        (7, "power_tariff", False, [3.0, 3.0, 3.0]),
    ]
    for idx, label, feed_solar, seed_peaks in cases:
        r = rows[idx]
        cfg, _ = gen3.gate_switches_by_forms(gen3.config(r, spec, apply_sizing=True, use_day=True))
        t_cfg, _ = gen3.gate_switches_by_forms(gen3.config(gen3.ordinary_twin_row(r), spec, apply_sizing=True, use_day=True))
        diff_keys = {k for k in set(cfg) | set(t_cfg) if repr(cfg.get(k, "<M>")) != repr(t_cfg.get(k, "<M>"))}
        confound = sorted(diff_keys - gen3.DAY_OWNED_KEYS[r["day"]])
        p = TM.ThermalParameters.from_config(cfg)
        st, _, _ = house3.settled_states(cfg, p, r["climate"])
        tp = TM.ThermalParameters.from_config(t_cfg)
        tst, _, _ = house3.settled_states(t_cfg, tp, r["climate"])
        a = _run_with_feeds(cfg, r["climate"], r["price_shape"], st, feed_solar=feed_solar, seed_peaks=seed_peaks)
        b = _run_with_feeds(t_cfg, r["climate"], r["price_shape"], tst, feed_solar=feed_solar, seed_peaks=seed_peaks)
        changed = (a["kwh"] != b["kwh"]) or (a["dhw_kwh"] != b["dhw_kwh"]) or (a["max_kw"] != b["max_kw"]) or (a["writes"] != b["writes"])
        print(json.dumps({
            "i": idx,
            "day": label,
            "climate": r["climate"],
            "house_size": r["house_size"],
            "grid_fee_mode": cfg.get(C.CONF_GRID_FEE_MODE),
            "twin_grid_fee_mode": t_cfg.get(C.CONF_GRID_FEE_MODE),
            "confound_keys": confound,
            "changed": changed,
            "day_res": a,
            "twin_res": b,
        }))


if __name__ == "__main__":
    main()
