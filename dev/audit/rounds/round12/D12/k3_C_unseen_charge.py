#!/usr/bin/env python3
"""D12 k3-C: a counter-metered pump's hot-water charge inside a heat-counter span.

Metric: absorbed_kw = the space-heat kW the house heat-loss learner is handed
  (`HeatPumpOptimizerCoordinator._async_learn_house_heat_loss`, fed by
  `heat_energy.close_span` -> `SpanClose.space_kw`) for the span that holds a
  4 kWh tank charge, minus the true space heat of 3.0 kW. 0 = no hot water
  absorbed; NaN-free "refused" (no fold) is reported as 0 and flagged.
Run:  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D12/k3_C_unseen_charge.py
Expected (baseline): arm unseen_mode_noprobe absorbed_kw=4.0 (+-0.05);
  null arms: no_charge 0.0, unseen_mode_probe 0.0 (refused), seen_mode_noprobe
  -0.283 (charge subtracted by the dwell's time share). --perturb: unseen arm -0.217.
Baseline: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674, linux container (shared box).
Count key: the kW the production seam `heat_energy.close_span` delivers to
  `_async_learn_house_heat_loss` (its second argument), never an input attribute.
Perturbation: `--perturb` patches `heat_energy.ModeDwell.observe` so that an
  unseen excursion (last_changed moved between two reads that both name the
  same duty) is recorded as a hot-water segment over the read gap rather than
  an unobserved one; the unseen arm must then drop to 0 (refused or subtracted).
Cell: heat counter + electric counter, `heat_meter_sees_dhw` on, DHW tank
  configured, a `select` operating-mode entity, NO tank thermometer (the
  golden `coord_dhw` carries none), plan asks space only; the pump runs a
  15-minute charge of its own between two 30-minute reads.
"""
import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import asyncio  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from datetime import timedelta  # noqa: E402

sys.path.insert(0, "dev/audit/rounds/round12/D12")
import k3_cycle as k  # noqa: E402
from harness import FakeState  # noqa: E402
from heatpump_optimizer import heat_energy  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402

cm = k.cm
E = {"unit_of_measurement": "kWh", "device_class": "energy", "state_class": "total_increasing"}
T0 = k.FROZEN_NOW
TRUE_SPACE_KW = 3.0
N = 7  # reads at T0 + 30 min * i; spans close at i = 2, 4, 6


def _run(arm):
    charge = arm != "no_charge"
    cfg = {"dhw_tank_volume": 200.0, "dhw_setpoint": 55.0, "dhw_min_temperature": 45.0,
           "heat_pump_heat_energy_entity": "sensor.hp_heat", "heat_pump_energy_entity": "sensor.hp_elec",
           "heat_meter_sees_dhw": True, "heat_pump_mode_entity": "select.hp_mode"}
    if arm.endswith("_probe"):
        cfg["dhw_temp_entity"] = "sensor.tank"
    heat = [5000 + 1.5 * i for i in range(N)]
    elec = [2000 + 0.5 * i for i in range(N)]
    tank = [48.0] * N
    # mode reads: (state, last_changed)
    mode = [("heat", T0)] * N
    if charge:
        # the tank charge falls in the read gap i=2 -> i=3 (span opened at i=2, closing at i=4)
        for i in range(3, N):
            heat[i] += 4.0
            elec[i] += 1.4
            tank[i] = 63.0
        c0, c1 = T0 + timedelta(minutes=68), T0 + timedelta(minutes=83)
        if arm.startswith("seen"):
            mode[3] = ("DHW", c0)            # read mid-charge (charge runs past it)
            c1 = T0 + timedelta(minutes=95)
            for i in range(4, N):
                mode[i] = ("heat", c1)
        else:  # unseen: back on heat before the next read
            for i in range(3, N):
                mode[i] = ("heat", c1)
    closes, house, scales, cop_at_charge = [], [], [], []
    orig_close = heat_energy.close_span

    def spy(*a, **kw):
        r = orig_close(*a, **kw)
        if r is not heat_energy.NO_SPAN:
            closes.append(r)
        return r
    heat_energy.close_span = spy
    saved = cm._run_in_process
    cm._run_in_process = k._inline_run
    dt_util.freeze(T0)
    plans = 0
    try:
        hass, coord = k.build(cfg, {})
        orig_h = coord._async_learn_house_heat_loss

        async def hh(interval, kw=None, *a, **kw2):
            house.append((dt_util.now(), kw))
            return await orig_h(interval, kw, *a, **kw2)
        coord._async_learn_house_heat_loss = hh

        async def go():
            nonlocal plans
            for i in range(N):
                t = T0 + timedelta(minutes=30 * i)
                dt_util.freeze(t)
                hass.states.set("sensor.hp_heat", FakeState(str(heat[i]), attributes=E))
                hass.states.set("sensor.hp_elec", FakeState(str(elec[i]), attributes=E))
                hass.states.set("sensor.tank", FakeState(str(tank[i]), attributes={"unit_of_measurement": "°C"}))
                st, lc = mode[i]
                hass.states.set("select.hp_mode", FakeState(st, attributes={"options": ["heat", "DHW"]}, last_updated=lc))
                d = await coord._async_update_data()
                plans += int(k.plan_published(d))
                if i == 4:
                    cop_at_charge.append(coord._measured_cop.refusal)
        asyncio.run(go())
    finally:
        heat_energy.close_span = orig_close
        dt_util.freeze(None)
        cm._run_in_process = saved
    # the span closing at i=4 holds the charge
    t4 = T0 + timedelta(minutes=120)
    span_kw = [kw for at, kw in house if at == t4 and kw is not None]
    absorbed = (span_kw[0] - TRUE_SPACE_KW) if span_kw else 0.0
    dscale = sum(b - a for at, a, b in scales if at == t4)
    print(f"  {arm}: cop refusal at the charge span's close = {cop_at_charge}")
    return absorbed, bool(span_kw), plans, [round(c.space_kw, 3) if c.space_kw is not None else None for c in closes], dscale


def _perturb():
    orig = heat_energy.ModeDwell.observe

    def observe(self, at, duty, changed_at):
        seen = self.seen_at
        moved = (seen is not None and changed_at is not None and self.segments
                 and heat_energy._after(changed_at, seen) and duty is not None
                 and self.segments[-1].duty == duty)
        if moved:
            # unseen excursion: book the gap as hot water (the only other duty), not unobserved
            self.seen_at = at
            self.segments.append(heat_energy.Segment(seen, heat_energy.DHW))
            self.segments.append(heat_energy.Segment(changed_at if not heat_energy._after(changed_at, at) else at, duty))
            return
        return orig(self, at, duty, changed_at)
    heat_energy.ModeDwell.observe = observe


if __name__ == "__main__":
    t0, c0 = time.time(), time.process_time()
    if "--perturb" in sys.argv:
        _perturb()
        print("PERTURBED: unseen excursion booked as hot water")
    for arm in ("no_charge", "seen_mode_noprobe", "unseen_mode_noprobe", "unseen_mode_probe"):
        absorbed, folded, plans, sk, dscale = _run(arm)
        print(f"{arm}: house_fold_at_charge_span={folded} span_space_kw={sk} plans={plans}/{N}")
        print(f"RESULT {arm}_absorbed_kw={absorbed:.3f} kW")
        print(f"RESULT {arm}_house_scale_step_at_charge_span={dscale:+.4f} ratio")
    k.footer(t0, c0)
