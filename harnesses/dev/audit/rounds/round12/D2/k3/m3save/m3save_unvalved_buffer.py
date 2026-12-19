"""M3 savings-identity at production cadence on a two-zone house: booked stored heat vs the store change.

Metric (one line): over K consecutive 15-minute re-solves, the stored heat
the savings row books (sum of ``settlement_schedule[0]["stored_kw_th"] * dt``,
the reading the coordinator puts on every pending snapshot) minus the change
of the same stores (slab, both zones, buffer) between the first and the last
solve's initial state, kWh_th (``gap_kwh_th``), and that gap priced as the
row prices stored heat (``/ mean steady COP * mean price``).

Command (repository root):
    PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D2/k3/m3save/m3save_unvalved_buffer.py
    [--mode none|manual] [--steps K] [--perturb publish_buffer]

Expected at baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674: gap 0 +- 1e-6 kWh_th
(the per-step changes telescope). Measured: nonzero for ``--mode none``
(no throttling valve), ~0 for ``--mode manual`` (null control) and for
``--perturb publish_buffer``.
Measured (--steps 96, one day): --mode none gap -2.3808 kWh_th = -1.3604 SEK
(buffer frozen at 40.000 C, step-0 buffer part -0.0248 kWh_th every cycle);
--start-buffer 30: -1.1904 kWh_th; --perturb publish_buffer: 0.0000 (buffer
40.000 -> 37.466 C); --mode manual (null control): 0.0000.
Machine: 4-core Linux sandbox, Python 3, BLAS pinned to 1 thread.

Production chain emulated: each cycle the room, slab and zone fields advance
to the previous plan's step-1 values (open loop, a perfect model), and the
buffer level comes from the real ``coordinator.tank_levels`` with no buffer
probe reading, i.e. from the previous result's ``buffer_temp_trajectory``.
``OptimizationResult.buffer_temp_trajectory`` is published only behind a
throttling valve (``optimizer.py`` ``_float_list(buffer_temps,
is_throttling)``), while ``_settlement_schedule`` books the solver's own
``buffer_temps``: unvalved, the seed finds no trajectory, the buffer restarts
at the same level every cycle, and the step-0 change is booked every interval.
``--perturb publish_buffer`` makes ``_float_list`` publish every list.
"""
import os

for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_k, "1")

import argparse
import resource
import sys
import time
from datetime import datetime, timedelta, timezone
from unittest import mock

sys.path[:0] = ["tests", "custom_components"]

import numpy as np  # noqa: E402

N = 96
DT = 0.25


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", default="none")
    ap.add_argument("--steps", type=int, default=48)
    ap.add_argument("--perturb", choices=["publish_buffer"], default=None)
    ap.add_argument("--start-buffer", type=float, default=40.0)
    a = ap.parse_args()

    from heatpump_optimizer import optimizer as optmod
    from heatpump_optimizer.coordinator import tank_levels
    from heatpump_optimizer.inputs import InputReading
    from heatpump_optimizer.optimizer import HeatPumpOptimizer, OptimizationConfig
    from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState
    from profiles import house, solve_inputs

    cfg = house(two_zone=True, dhw=False, buffer_tank_volume=750.0, buffer_max_temperature=60.0,
                topology_layout="valve_upper_direct_slab")
    if a.mode != "none":
        cfg.update(mixing_valve_mode=a.mode, mixing_valve_target=30.0)
    p = ThermalParameters.from_config(cfg)
    opt = HeatPumpOptimizer(ThermalModel(p), OptimizationConfig(horizon_hours=24, time_step_minutes=15, target_temp=21.0))
    print(f"RESULT resolved_layout={p.topology_layout} two_zone={p.two_zone_enabled} mode={p.mixing_valve_mode}")

    def stores(s):
        return (p.slab_thermal_mass * s.slab_temperature + p.upper_floor_thermal_mass * s.upper_floor_temperature
                + p.lower_floor_thermal_mass * s.lower_floor_temperature
                + p.buffer_tank_thermal_mass * s.buffer_tank_temperature)

    t0 = datetime(2026, 12, 1, 0, 0, tzinfo=timezone.utc)
    i = np.arange(N + a.steps)
    prices_all = 0.9 + 0.7 * np.sin(2 * np.pi * (i - 28) / N) ** 2 + np.where(((i % N) >= 24) & ((i % N) < 88), 0.25, 0.10)
    out_all = -4.0 + 3.0 * np.sin(2 * np.pi * (i - 40) / N)
    state = ThermalState(room_temperature=21.0, slab_temperature=23.0, outdoor_temperature=float(out_all[0]),
                         upper_floor_temperature=21.0, lower_floor_temperature=21.0,
                         buffer_tank_temperature=a.start_buffer)
    first = stores(state)
    booked = 0.0
    cops, buf_parts, priced = [], [], []
    prev = None
    no_probe = InputReading(key="buffer_tank_temperature", entity_id=None, problem="not configured")
    no_dhw = InputReading(key="dhw_temperature", entity_id=None, problem="not configured")
    publish = (mock.patch.object(optmod, "_float_list", lambda values, keep=True:
                                 [float(v) for v in values] if values is not None else [])
               if a.perturb == "publish_buffer" else None)
    if publish:
        publish.start()
    cpu0, th0, wall0 = time.process_time(), time.thread_time(), time.time()
    for k in range(a.steps):
        now = t0 + timedelta(minutes=15 * k)
        if prev is not None:
            _dhw, buf = tank_levels(False, no_dhw, no_probe, prev, now)  # production symbol
            nxt = ThermalState(room_temperature=float(prev.room_temp_trajectory[1]),
                               slab_temperature=float(prev.slab_temp_trajectory[1]),
                               outdoor_temperature=float(out_all[k]),
                               upper_floor_temperature=float(prev.upper_temp_trajectory[1]),
                               lower_floor_temperature=float(prev.lower_temp_trajectory[1]),
                               buffer_tank_temperature=state.buffer_tank_temperature if buf is None else buf)
            state = nxt
        r = opt.optimize(inputs=solve_inputs(initial_state=state, prices=prices_all[k:k + N],
                                             outdoor_temps=out_all[k:k + N], start_time=now))
        s0 = r.settlement_schedule[0]
        booked += s0["stored_kw_th"] * DT
        cops.append(s0["steady_cop"])
        priced.append(prices_all[k])
        others = (p.slab_thermal_mass * (r.slab_temp_trajectory[1] - r.slab_temp_trajectory[0])
                  + p.upper_floor_thermal_mass * (r.upper_temp_trajectory[1] - r.upper_temp_trajectory[0])
                  + p.lower_floor_thermal_mass * (r.lower_temp_trajectory[1] - r.lower_temp_trajectory[0]))
        buf_parts.append(s0["stored_kw_th"] * DT - others)
        prev = r
        if k % 12 == 0:
            print(f"step {k} buffer_in={state.buffer_tank_temperature:.3f} published_traj_len={len(r.buffer_temp_trajectory)} "
                  f"buffer_part_step0={buf_parts[-1]:+.4f} kWh_th", flush=True)
    if publish:
        publish.stop()
    last = stores(state)
    # The last solve's own first step is booked too: close the telescope at its end state.
    end_buf = (float(r.buffer_temp_trajectory[1]) if len(r.buffer_temp_trajectory) > 1
               else state.buffer_tank_temperature + buf_parts[-1] / p.buffer_tank_thermal_mass)
    end_state = ThermalState(room_temperature=float(r.room_temp_trajectory[1]), slab_temperature=float(r.slab_temp_trajectory[1]),
                             outdoor_temperature=0.0, upper_floor_temperature=float(r.upper_temp_trajectory[1]),
                             lower_floor_temperature=float(r.lower_temp_trajectory[1]),
                             buffer_tank_temperature=state.buffer_tank_temperature if len(r.buffer_temp_trajectory) <= 1 else end_buf)
    true_change = stores(end_state) - first
    gap = booked - true_change
    cop, price = float(np.mean(cops)), float(np.mean(priced))
    print(f"RESULT steps={a.steps} count")
    print(f"RESULT booked_stored_kwh_th={booked:.4f} kWh_th")
    print(f"RESULT state_store_change_kwh_th={true_change:.4f} kWh_th")
    print(f"RESULT gap_kwh_th={gap:.4f} kWh_th")
    print(f"RESULT gap_sek={gap / cop * price:.4f} SEK (at mean COP {cop:.3f}, mean price {price:.3f})")
    print(f"RESULT buffer_part_sum_kwh_th={sum(buf_parts):.4f} kWh_th")
    print(f"RESULT buffer_in_first_last=[{a.start_buffer:.3f},{state.buffer_tank_temperature:.3f}] C")
    th = time.thread_time() - th0
    print(f"RESULT wall_s={time.time() - wall0:.1f} s")
    print(f"RESULT thread_factor={(time.process_time() - cpu0) / max(th, 1e-9):.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    print(f"RESULT swapins={resource.getrusage(resource.RUSAGE_SELF).ru_nswap}")


if __name__ == "__main__":
    main()
