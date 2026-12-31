"""D2.M5 tank-fall-after-charge: draw energy booked on a day with no draw at all, over the charge-start dip.

Metric: kWh in the draw statistics after one no-draw day / kWh of the dip (capacity x dip), per combi tank type.
Command: PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D2/s4/tank_dip.py
Expected: exact. Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; Linux x86-64.
Hooks: dhw_learning.DhwProfileLearner.async_learn_dynamics (ChargeSettle), behind thermal_model.dhw_probe_isolated.
Perturbation: --settle0 sets DHW_CHARGE_DIP_MAX_K to 0; the booked share must rise.
"""
import _pin
from _pin import result, close
import asyncio, sys
from datetime import datetime, timedelta, timezone
import _coord
from heatpump_optimizer import dhw_learning as dlm
from heatpump_optimizer.thermal_model import dhw_probe_isolated
if "--settle0" in sys.argv: dlm.DHW_CHARGE_DIP_MAX_K = 0.0

def day(combi, cad, dip, delay, flagged):
    kw = {"combi_store": "tank_in_tank"} if combi == "tank_in_tank" else {"combi_store": "layered", "dhw_combi_tank_type": combi}
    c = _coord.coord(dhw_enabled=True, dhw_tank_volume=300.0, dhw_temp_entity="sensor.tank", **kw)
    iso = dhw_probe_isolated(c._thermal_params); L = c._dhw_learner; on = {"v": False}; L._heating_active = lambda: on["v"]
    t0 = datetime(2026, 1, 14, tzinfo=timezone.utc); slot = t0 + timedelta(hours=6.5); st = slot + timedelta(minutes=delay)
    sb = L.standby.at(50.0)
    def read(t):
        if t < st: return 50.0 - sb * (t - t0).total_seconds() / 3600
        b = 50.0 - sb * (st - t0).total_seconds() / 3600; m = (t - st).total_seconds() / 60
        if m <= 7: return b - dip * m / 7
        v = b - dip + 0.2 * (m - 7)
        return v if v < 55 else 55.0 - sb * max(0.0, (m - 7 - (55 - b + dip) / 0.2)) / 60
    async def go():
        t = t0
        while t <= t0 + timedelta(hours=12):
            on["v"] = flagged and slot <= t < st + timedelta(minutes=45)
            _coord.freeze(t)
            if iso: await L.async_learn_dynamics(float(read(t)))
            t += timedelta(minutes=cad)
    asyncio.run(go()); _coord.freeze(None)
    ds = L.draw_stats
    return iso, (sum(sum(v) for v in ds.reservoirs.values()) + ds._open_kwh) / (c._thermal_params.dhw_store.capacity_kwh_per_c * dip)

for combi in ("external_station", "internal_coil", "tank_in_tank"):
    for flagged in (True, False):
        v = {(cad, dip, dl): day(combi, cad, dip, dl, flagged) for cad in (5, 10, 15, 30, 60) for dip in (2.0, 5.0, 8.0) for dl in (0, 10)}
        s = sorted((x[1], k) for k, x in v.items())
        result(f"{combi}.{'flagged' if flagged else 'unflagged_no_counter'}.learner_reached", all(x[0] for x in v.values()))
        result(f"{combi}.{'flagged' if flagged else 'unflagged_no_counter'}.booked_share_max", round(s[-1][0], 3), f"at cadence/dip/delay {s[-1][1]}")
        result(f"{combi}.{'flagged' if flagged else 'unflagged_no_counter'}.cells_over_5pct", f"{sum(x[0] > .05 for x in s)}/{len(s)}")
close()
