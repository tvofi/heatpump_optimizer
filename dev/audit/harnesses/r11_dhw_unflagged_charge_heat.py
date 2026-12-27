"""R11-RECUT-dhw-charge-heat (#3769, D2-s3-08): a charge the plan never flagged, read by its heat.

The companion of dev/audit/rounds/round11/D2/s3/m5_tankfall.py, whose arms feed the
learner no heat counter and so read flat at both ends of this fix: an install without
the counter books what it booked before. This harness drives the production learner
(``dhw_learning.DhwProfileLearner.async_learn_dynamics``) through m5_tankfall's own
10-minute traces on a separate tank, and hands each interval the hot-water heat a
counter would show, as ``heat_energy.HeatEnergyMeter.dhw_heat_step`` builds it:

  none     no counter (``None``): the status quo, every arm as at the baseline

  counter  a counter, no mode entity: hot water is evidenced only on an interval the
           tank rose past ``UNPLANNED_CHARGE_RISE_K`` over, while the heat the balance
           counts is the whole step on every interval (the dwell saw no duty)

  mode     a counter and a live mode entity: the dwell sees each charge interval

  coarse   ``counter`` with a counter step (``quantum``) past the booking it decides

The heat is the true tank's: the charge lifts the tank from where it truly stood when
the charge started (the dip is the probe's, the tank lost nothing; a draw is the
tank's). It climbs to its final reading evenly over the five charge intervals, plus standby.

Metric (one line per arm): booked_kwh = every DrawStats occurrence after the trace
(closed reservoirs plus the open one), kWh; key: the production DrawStats the p90
ready target reads.

  booked_kwh_unplanned_counter_max  the dip of the unflagged charge, metered: 0 at the
      fix, the dip at the baseline (whose learner reads no heat)

  booked_kwh_draw_then_charge_counter_min  the real 4 K draw that triggers the charge,
      metered: the draw at both ends (the null control)

  booked_kwh_planned_counter_max  the flagged charges (short, long_a, long_b),
      metered: 0 at both ends (the control that must stay at zero)

  booked_kwh_unplanned_none_min / _coarse_min  the status quo: the dip, at both ends

Perturbation: ``--perturb-no-dip`` lands no dip and no draw (flat reading before the
climb); every metered arm books 0 at both ends, so the arms move with the dip alone.

Run from the tree under test, at both ends:

  PYTHONPATH=tests/hastub:custom_components:tests python3 \\
    dev/audit/harnesses/r11_dhw_unflagged_charge_heat.py [--perturb-no-dip]

Exit 0 always; it measures, the caller compares.
"""

from __future__ import annotations

import argparse
import asyncio
import inspect
from collections import namedtuple
from datetime import datetime, timedelta, timezone

import harness  # noqa: F401  (the Home Assistant stub's FakeHass)
from homeassistant.util import dt as dt_util
from heatpump_optimizer import dhw_learning, learning_freeze as lf
from heatpump_optimizer.thermal_model import ThermalParameters

try:
    from heatpump_optimizer.heat_energy import UNPLANNED_CHARGE_RISE_K
except ImportError:  # pragma: no cover - every export since #3760 carries it
    UNPLANNED_CHARGE_RISE_K = 1.0
try:
    from heatpump_optimizer.heat_energy import HeatStep
except ImportError:  # the baseline, whose learner takes no heat
    HeatStep = namedtuple("HeatStep", "dhw_kwh dhw_max_kwh hours quantum")

AP = argparse.ArgumentParser()
AP.add_argument("--perturb-no-dip", action="store_true")
A = AP.parse_args()
TAKES_HEAT = "heat" in inspect.signature(dhw_learning.DhwProfileLearner.async_learn_dynamics).parameters
DIP_K = 0.0 if A.perturb_no_dip else 4.0
DT = timedelta(minutes=10)
#: The five charge intervals end at samples 3..7: the reading is flat (the dip or the
#: draw still on the probe) over the first and climbs 3 K over each of the others.
CHARGE_ENDS = range(3, 8)


def trace(shape, learner, t0, temp0):
    """m5_tankfall's rows ``(time, reading, heating, true_offset_k)``; standby from the learner's model.

    ``true_offset_k`` is how far the probe reads below the tank's true temperature: the
    dip's, on a charge that drew nothing, until the climb mixes it out.
    """
    heat_on = {"short": (2, 2), "long_a": (2, 7), "long_b": (2, 7), "unplanned": (-1, -1),
               "draw_then_charge": (-1, -1)}[shape]
    rows, temp, t = [], temp0, t0
    for k in range(30):
        rows.append((t, temp, heat_on[0] <= k <= heat_on[1]))
        nxt = temp - learner.standby.at(temp) * (DT.total_seconds() / 3600.0)
        if shape in ("long_a", "unplanned", "draw_then_charge") and k == 1:
            nxt -= DIP_K
        if shape == "long_b" and k == 2:
            nxt -= DIP_K
        if shape in ("long_a", "long_b", "unplanned", "draw_then_charge") and 3 <= k <= 6:
            nxt += 3.0
        if shape == "short" and k == 2:
            nxt -= DIP_K
        if shape == "short" and k == 3:
            nxt += DIP_K
        temp, t = nxt, t + DT
    return rows


def heat_steps(shape, variant, rows, learner, cap):
    """The ``HeatStep`` each sample's interval hands the learner, ``None`` for the first."""
    if variant == "none":
        return [None] * len(rows)
    temps = [r[1] for r in rows]
    # The tank truly stood at the charge's start where the probe stood before the
    # dip on a charge that drew nothing, and where it reads after a real draw.
    dip_k = 0.0 if shape == "draw_then_charge" else DIP_K
    true_start = temps[2] + dip_k if shape != "long_b" else temps[2]
    per_k = (temps[7] - true_start) / len(CHARGE_ENDS)
    quantum = 100.0 if variant == "coarse" else 0.01
    out = [None]
    for j in range(1, len(rows)):
        if j not in CHARGE_ENDS or shape == "short":
            out.append(HeatStep(0.0, 0.0, DT.total_seconds() / 3600.0, quantum))
            continue
        kwh = cap * (per_k + learner.standby.at(temps[j - 1]) * DT.total_seconds() / 3600.0)
        rose = temps[j] - temps[j - 1] > UNPLANNED_CHARGE_RISE_K
        evidenced = variant == "mode" or rose
        out.append(HeatStep(kwh if evidenced else 0.0, kwh, DT.total_seconds() / 3600.0, quantum))
    return out


def _frozen(key, **kw):
    return lf.reason(lf.Facts(), (key,), kw.get("sample", lf.Sample.ROOM_AIR), kw.get("evidence", lf.NO_EVIDENCE))


async def run_arm(shape, variant):
    p = ThermalParameters(dhw_enabled=True)
    state = {"heating": False}
    learner = dhw_learning.DhwProfileLearner(
        harness.FakeHass(), "e", lambda: p, publish=lambda **k: None,
        frozen=_frozen, heating_active=lambda: state["heating"], external_heat_active=lambda: False)

    async def _noop(*a, **k):
        return None
    learner.async_save_draws = _noop
    learner.async_save_profile = _noop
    cap = p.dhw_store.capacity_kwh_per_c
    rows = trace(shape, learner, datetime(2026, 1, 14, 6, 0, tzinfo=timezone.utc), 50.0)
    for (t, temp, heating), step in zip(rows, heat_steps(shape, variant, rows, learner, cap)):
        dt_util.freeze(t)
        state["heating"] = heating
        if TAKES_HEAT:
            await learner.async_learn_dynamics(temp, step)
        else:
            await learner.async_learn_dynamics(temp)
    dt_util.freeze(None)
    ds = learner.draw_stats
    return sum(sum(v) for v in ds.reservoirs.values()) + ds._open_kwh, cap


got = {}
for shape in ("short", "long_a", "long_b", "unplanned", "draw_then_charge"):
    for variant in ("none", "counter", "mode", "coarse"):
        got[shape, variant], cap = asyncio.run(run_arm(shape, variant))
    print(f"ARM shape={shape} " + " ".join(f"{v}={got[shape, v]:.4f}kWh" for v in ("none", "counter", "mode", "coarse"))
          + f" dip_equiv={DIP_K * cap:.4f}kWh")
print(f"RESULT learner_takes_heat={TAKES_HEAT}")
print(f"RESULT booked_kwh_unplanned_counter_max={max(got['unplanned', v] for v in ('counter', 'mode')):.4f} kWh")
print(f"RESULT booked_kwh_draw_then_charge_counter_min="
      f"{min(got['draw_then_charge', v] for v in ('counter', 'mode')):.4f} kWh")
print(f"RESULT booked_kwh_planned_counter_max="
      f"{max(got[s, v] for s in ('short', 'long_a', 'long_b') for v in ('counter', 'mode')):.4f} kWh")
print(f"RESULT booked_kwh_unplanned_none_min={got['unplanned', 'none']:.4f} kWh")
print(f"RESULT booked_kwh_unplanned_coarse_min={got['unplanned', 'coarse']:.4f} kWh")
