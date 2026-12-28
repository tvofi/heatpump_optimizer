"""R11-OUTSIDE-WOOD-MASONRY-HEATER-P2 (#4244, joonas141): the learned room-source coefficient and tau.

    PYTHONPATH=tests/hastub:tests python3 -I dev/audit/harnesses/room_source_learned_coeff.py

Drives part 1's fired-mass fixture (``plants.room_fired_mass_trace``, true coefficient 0.08 kW/K, tau 10 h).
Seven days of 15-minute dark intervals run through ``room_source.observe_cycle`` and the coordinator's
house learner. Each start prints one row: house scale, learned coefficient, its samples, learned tau,
its samples. Then the residual's regression slope on the surface excess at the true coefficient, with and
without a firing flag: the identifiability the coefficient's surface-only gate rests on.
"""
from __future__ import annotations

import asyncio
import sys
from dataclasses import replace
from datetime import UTC, datetime, timedelta
from pathlib import Path

import numpy as np

sys.path[:0] = [str(Path(__file__).resolve().parents[3] / p) for p in ("custom_components", "tests", "tests/hastub")]

from harness import FakeHass, FakeState  # noqa: E402
from homeassistant.util import dt as dtu  # noqa: E402
from plants import _t2_coord, room_fired_mass_trace  # noqa: E402

from heatpump_optimizer import coordinator as cm, room_source as rs  # noqa: E402
from heatpump_optimizer.inputs import InputReader  # noqa: E402
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState  # noqa: E402

TRUE_K = 0.08
BASE = {"room_source_a_kind": "masonry", "room_source_a_surface_entity": "sensor.masonry_surface",
        "room_source_a_firing_kwh": 40.0, "room_source_a_burn_hours": 1.5}
FLAG = {"room_source_a_flag_entity": "binary_sensor.masonry_fire"}


def truth(trace):
    m = ThermalModel(ThermalParameters(room_thermal_mass=6.0, heat_loss_coefficient=0.20, slab_thermal_mass=8.0,
                                       slab_heat_transfer=1.5, internal_gains=0.3, min_electrical_power=0.6,
                                       max_electrical_power=4.0))
    out = [ThermalState(room_temperature=21.0, slab_temperature=23.5, outdoor_temperature=-5.0)]
    for row in trace:
        out.append(m.simulate_step(out[-1], 0.7, -5.0, dt_hours=0.25,
                                   room_heat_kw=(0.5 * row["mean_kw"], 0.5 * row["mean_kw"])))
    return out


def run(days, extra, seed=None, scale0=None, spy=None):
    trace = room_fired_mass_trace(days=days, firing_kwh=40.0, tau_h=10.0, fire_hour=7.0, burn_h=1.5, surface_coeff=TRUE_K)
    states = truth(trace)
    c = _t2_coord(indoor_temp_entity="sensor.indoor", outdoor_temp_entity="sensor.outdoor", house_thermal_mass=6.0,
                  house_heat_loss_coefficient=0.20, slab_thermal_mass=8.0, slab_heat_transfer=1.5, internal_gains=0.3,
                  optimization_interval=15, **BASE, **extra)
    if scale0 is not None:
        c._learned._apply_house_scale(scale0)
    slots = rs.states_for(c)
    if seed:
        slots["a"] = rs.SlotState(**seed)
    c._current_state = replace(states[0], outdoor_temperature=-5.0)
    t0 = datetime(2026, 1, 1, tzinfo=UTC)
    for i, row in enumerate(trace):
        now = t0 + timedelta(minutes=15 * (i + 1))
        dtu.freeze(now)
        try:
            hass = FakeHass({
                "sensor.indoor": FakeState(f"{states[i + 1].room_temperature:.6f}", last_updated=now),
                "sensor.outdoor": FakeState("-5.0", last_updated=now),
                "sensor.masonry_surface": FakeState(f"{states[i].room_temperature + row['release_kw'] / TRUE_K:.4f}",
                                                    last_updated=now),
                "binary_sensor.masonry_fire": FakeState("on" if row["flag"] else "off", last_updated=now),
            })
            rs.observe_cycle(slots, InputReader(hass, c._ctx._config, now=lambda _n=now: _n), now,
                             states[i].room_temperature, c._ctx._config, dt_h=0.25)
            c._current_state = replace(states[i + 1], outdoor_temperature=-5.0)
            asyncio.run(c._learned._async_learn_house(
                cm.thermal_learning.FabricInterval(states[i], now - timedelta(minutes=15), now, 0.25, 0.7)))
        finally:
            dtu.freeze(None)
    st = slots.get("a", rs.SlotState())
    return c._learned.house_heat_loss_scale, st.coeff_kw_per_k, st.coeff_samples, st.tau_h, st.tau_samples


def slope(extra):
    """Least-squares slope (kW/K) of the residual's heat on the surface excess, coefficient entered at truth."""
    rec, real = [], rs.fold_coefficient

    def spy(states, _config, _params, residual, cap, dt_h):
        st = states["a"]
        if st.mean_excess_k >= rs.COEFF_MIN_EXCESS_K:
            rec.append((residual * cap / dt_h, st.mean_excess_k))
    rs.fold_coefficient = spy
    try:
        run(7, {"room_source_a_surface_coeff": TRUE_K, **extra})
    finally:
        rs.fold_coefficient = real
    y, x = np.array(rec).T
    return float((y * x).sum() / (x * x).sum()), len(rec)


def main() -> None:
    fmt = lambda v: "None" if v is None else f"{v:.4f}"  # noqa: E731
    for label, kw in (("k x0.5", {"seed": {"coeff_kw_per_k": 0.04}}), ("k x2", {"seed": {"coeff_kw_per_k": 0.16}}),
                      ("k preset", {}), ("k x0.5 scale 1.25", {"seed": {"coeff_kw_per_k": 0.04}, "scale0": 1.25}),
                      ("k x2 scale 0.8", {"seed": {"coeff_kw_per_k": 0.16}, "scale0": 0.8}),
                      ("k entered x0.5 (null arm)", {"extra": {"room_source_a_surface_coeff": 0.04}}),
                      ("tau x0.5 (flag)", {"extra": FLAG, "seed": {"tau_h": 5.0}}),
                      ("tau x2 (flag)", {"extra": FLAG, "seed": {"tau_h": 20.0}})):
        print(label, *[fmt(v) for v in run(7, kw.get("extra", {}), kw.get("seed"), kw.get("scale0"))])
    # The gate's own control: force the coefficient to learn on a slot with a flag. The core lead
    # (energy per firing less the surface's share) then sets the release after a firing whatever the
    # coefficient, so the regression has no coefficient signal and the start is not corrected.
    real_specs = rs.specs
    rs.specs = lambda config: tuple(replace(sp, coeff_learned=True) for sp in real_specs(config))
    try:
        for label, k0 in (("forced flag k x0.5", 0.04), ("forced flag k x2", 0.16)):
            print(label, *[fmt(v) for v in run(7, FLAG, {"coeff_kw_per_k": k0})])
    finally:
        rs.specs = real_specs
    for label, extra in (("slope surface-only", {}), ("slope surface+flag", FLAG)):
        s, n = slope(extra)
        print(label, f"{s:.6f}", n)


if __name__ == "__main__":
    main()
