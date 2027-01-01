"""D7.M3 -- how long an open window is ingested before the ventilation detector freezes the learners.

METRIC: of 8-hour openings (seed x size), those that trip thermal_learning.vent_cusum, the house-loss folds taken from open-window
  intervals, and the learned house scale's move. KEY: vent_cusum.tripped, house_heat_loss_samples/scale as delivered.
ARMS: 'responds' -- the heat follows the cooling room (proportional, 1 kW/K, 0.9-5 kW), as a thermostat or a re-plan does;
      'fixed' -- the heat keeps the distribution it had before the window opened. NULL: size 1.00 (closed) must not trip.
COMMAND (export root): PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s2/m3_open_window.py responds|fixed [--drift 0.0]
EXPECT: see REPORT.md. BASELINE 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; Linux x86_64, 4 vCPU.
HOOKS: coordinator:HeatPumpOptimizerCoordinator._update_current_state -> thermal_learning:ThermalLearning.vent_cusum (drift:Cusum.update)
PERTURBATION: --drift 0.0 sets vent_cusum.drift (const VENT_CUSUM_DRIFT_C, 0.08): x1.75 detections go up from 0, its scale move goes down.
CONTROL: --no-heat-slope feeds Cusum.update a constant heat regressor; it moves nothing (the slope is not the cause).
"""
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m3_learner_freeze as M
import numpy as np
from heatpump_optimizer import drift
SIZES, SEEDS, OPEN = (1.0, 1.4, 1.75, 2.2, 2.8, 4.6), range(4), 16


def main():
    arm = sys.argv[1]; t0, c0 = time.process_time(), time.thread_time()
    if "--no-heat-slope" in sys.argv:
        real = drift.Cusum.update
        drift.Cusum.update = lambda self, when, res, reg=(): real(self, when, res, (0.0, *reg[1:]) if len(reg) == 2 else reg)
    drift_c = float(sys.argv[sys.argv.index("--drift") + 1]) if "--drift" in sys.argv else None
    cells = []
    for size in SIZES:
        got = []
        for seed in SEEDS:
            rng = np.random.default_rng(seed); r = M.Rig(); L = r.co._learned; base = []
            if drift_c is not None: L.vent_cusum.drift = drift_c
            for i in range(110):
                r.cycle(); p = float(np.clip(r.hold() * rng.uniform(.4, 1.6), .9, 5.0)); base.append(r.hold()); r.interval(p)
            r.cycle(); early = L.vent_cusum.tripped; s0, n0, k, t_in, peak = L.house_heat_loss_scale, L.house_heat_loss_samples, None, r.state.room_temperature, 0.0
            level = float(np.mean(base[-48:]))
            for i in range(OPEN):
                want = r.hold() if arm == "responds" else level
                r.wind = (size - 1.0) / r.truth.params.wind_sensitivity
                r.interval(float(np.clip(want * rng.uniform(.4, 1.6), .9, 5.0))); r.wind = 0.0; r.cycle(); peak = max(peak, L.vent_cusum.stat)
                if k is None and L.vent_cusum.tripped: k = i + 1
            moved, folds, fell = L.house_heat_loss_scale - s0, L.house_heat_loss_samples - n0, t_in - r.state.room_temperature
            back = 0
            while back < 144 and abs(L.house_heat_loss_scale - s0) > 0.03:
                r.interval(float(np.clip(r.hold() * rng.uniform(.4, 1.6), .9, 5.0))); r.cycle(); back += 1
            got.append((k, folds, moved, fell, peak, early, back))
        x = f"{arm}_x{size:.2f}"
        print(f"RESULT {x}_detected={sum(g[0] is not None for g in got)} of {len(got)}"); print(f"RESULT {x}_open_folds_mean={np.mean([g[1] for g in got]):.1f} of {OPEN}")
        print(f"RESULT {x}_scale_moved_mean={np.mean([g[2] for g in got]):+.4f} ratio"); print(f"RESULT {x}_room_fell_mean={np.mean([g[3] for g in got]):.2f} K")
        print(f"RESULT {x}_hours_to_recover_mean={np.mean([g[6] for g in got]) / 2:.1f} h (cap 72)")
        print(f"   trips at cycle {[g[0] for g in got]} peak stat {[round(g[4], 2) for g in got]} tripped before opening {[g[5] for g in got]}", flush=True)
        if size > 1: cells += [g[2] for g in got]
    cells.sort(); print(f"RESULT {arm}_scale_moved_range={cells[0]:+.4f}..{cells[-1]:+.4f} ratio"); print(f"RESULT {arm}_scale_moved_mean_dropping_largest={np.mean(cells[:-1]):+.4f} ratio")
    print(f"RESULT thread_factor={(time.process_time()-t0)/max(time.thread_time()-c0,1e-9):.3f}"); print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    print("RESULT swapins=%s" % next((l.split()[1] for l in open("/proc/vmstat") if l.startswith("pswpin")), "?"))


if __name__ == "__main__":
    main()
