"""D4-s2: options pages that save a feature switched on, or typed in, which its neighbour's shipped default turns off.

METRIC: pairs (setting, companion left at its shipped default) that the page saves with no error and whose production
  effect function returns the same as with the setting absent; the effect with the companion filled in is the live arm.
COMMAND: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D4/s2/inert.py
EXPECTED: saved_inert=6/6, refused_elsewhere=4/4, live_when_filled=6/6, exact. BASELINE 9b111749abb5. MACHINE: cloud box B6.
INSTRUMENTED: config_flow:HeatPumpOptimizerOptionsFlow._page (row _SAVES), with silent_mode:compose, solve_record:fuse_caps,
  pv:forecast_production_kw, grid_fee:GridFeeSchedule.fee_vector, tariff:window_factors reading what was saved
PERTURBATION: --perturb makes the grid_connection page judge with _silent_schedule_errors, the pre-fill page's own
  rule -> the silent pair is refused and saved_inert drops by one.
KEY: the count is on the saved options passed to the effect function, not on any selector attribute.
"""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import rig
from rig import cf
import numpy as np
from datetime import datetime, timedelta, timezone
from functools import partial
from heatpump_optimizer import grid_fee, pv, silent_mode, solve_record, tariff
from heatpump_optimizer.entry_config import EntryConfig
from heatpump_optimizer.dhw_schedule import parse_windows
START = datetime(2026, 1, 15, tzinfo=timezone.utc)
if "--perturb" in sys.argv:
    old = cf._SAVES["grid_connection"].keywords["check"]
    async def both(flow, submit, stored):
        return await old(flow, submit, stored) or cf._silent_schedule_errors(submit, stored)
    cf._SAVES["grid_connection"] = partial(cf._registry_save, check=both)
STEPS = [START + timedelta(minutes=15 * i) for i in range(96)]

def silent(c):
    r = silent_mode.compose(None, c, START, 96, .25, 5.0); return 0.0 if r is None else float(np.sum(5.0 - np.minimum(r, 5.0)))
def fuse(c):
    r = solve_record.fuse_caps(EntryConfig.from_mapping(c), np.full(96, 6.0)); return 0.0 if r is None else float(np.sum(1000 - np.minimum(r, 1000)))
def solar(c):
    e = EntryConfig.from_mapping(c)
    return float(np.sum(pv.forecast_production_kw(np.full(96, 500.0), pv.PVConfig(enabled=bool(c.get("pv_enabled")), peak_kw=float(c.get("pv_peak_kw") or 0)))))
def fee(c):
    return float(np.sum(grid_fee.GridFeeSchedule.from_config(c).fee_vector(STEPS, None, 15)))
def peak(c):
    t = tariff.CapacityTariff(enabled=True, price_per_kw=45, peak_hours=tuple(parse_windows(c.get("peak_tariff_hours") or "")),
                              weekdays_only=bool(c.get("peak_tariff_weekdays_only")), offpeak_factor=float(c.get("peak_tariff_offpeak_factor", 1.0)))
    sat = datetime(2026, 1, 17, tzinfo=timezone.utc)
    f = tariff.window_factors(t, sat, 24); return 0.0 if f is None else float(np.sum(1.0 - f))
#: (name, page, what the user enters, the companion that fills it in, effect in its own unit; 0 = nothing changes)
PAIRS = [
 ("silent windows, power kept 1.0", "grid_connection", {"silent_mode_windows": "22:00-06:00"}, {"silent_mode_power_fraction": 0.6}, silent),
 ("fuse guard, fuse 0 A", "grid_connection", {"fuse_guard_enabled": True}, {"main_fuse_amperes": 16}, fuse),
 ("solar panels, 0 kWp", "solar_pv", {"pv_enabled": True}, {"pv_peak_kw": 8}, solar),
 ("fee rules typed, fee mode None", "grid_fees", {"grid_fee_rules": "06:00-22:00 = 0.25"}, {"grid_fee_mode": "rules"}, fee),
 ("peak hours, off-peak factor 1.0", "grid", {"peak_tariff_enabled": True, "peak_tariff_hours": "07:00-19:00"}, {"peak_tariff_offpeak_factor": 0.5}, peak),
 ("weekends off-peak, factor 1.0", "grid", {"peak_tariff_enabled": True, "peak_tariff_weekdays_only": True}, {"peak_tariff_offpeak_factor": 0.5}, peak),
]
#: the same shape of half-answered pair, refused by the product elsewhere: the control
REFUSED = [
 ("silent windows 1.0 kept on the pre-fill page", lambda: cf._prefill_errors({"silent_mode_windows": "22:00-06:00"}, dict(rig.BASE))),
 ("disinfection control without a switch", lambda: save("hot_water_tank", {"dhw_disinfection_mode": "control"})[0]),
 ("frequency control without a number", lambda: save("entities_metering", {"compressor_freq_sensor": "sensor.f", "freq_control_mode": "control"})[0]),
 ("flow-curve COP behind a valve", lambda: save("building", {"mixing_valve_mode": "smart_read", "flow_curve_cop_enabled": True})[0]),
]
def save(step, answers):
    """Errors and stored config after the page's untouched defaults plus ``answers`` are submitted."""
    flow = rig.options_flow(rig.BASE)
    form = rig.run(getattr(flow, f"async_step_{step}")(None))
    flat = {k: v for _g, k, m, _w in rig.leaves(rig.sch(form)) for v in cf._prefilled_values(m)[:1]}
    res = rig.run(getattr(flow, f"async_step_{step}")({**flat, **answers}))
    return res.get("errors") or {}, {**rig.BASE, **flow._entry.options}, res
inert = live = 0
for name, step, entered, companion, effect in PAIRS:
    err, conf, res = save(step, entered)
    err2, conf2, _ = save(step, {**entered, **companion})
    e1, e2 = (effect(conf) if not err else None), (effect(conf2) if not err2 else None)
    kept = all(conf.get(k) == v for k, v in entered.items())
    is_inert = not err and kept and e1 == 0.0
    inert += is_inert; live += bool(e2)
    print(f"PAIR {name}: errors={err} stored={kept} effect={e1} | filled in {companion}: effect={e2} errors={err2}")
ref = 0
for name, probe in REFUSED:
    e = probe(); ref += bool(e); print(f"CONTROL {name}: {e}")
print(f"RESULT saved_inert={inert}/{len(PAIRS)} count")
print(f"RESULT live_when_filled={live}/{len(PAIRS)} count")
print(f"RESULT refused_elsewhere={ref}/{len(REFUSED)} count")
rig.tail()
