"""V2 independent check of D0-k3-1 (the _terminal_cost docstring's floor-breach half).

Own metrics, per cell, credit arm (production) vs no-credit arm (_terminal_cost
returns a zero pair; the original is still called so any side effects stay):
  whole_breach   K-steps below the floor over EVERY step of the plan's room
                 trajectory (floor = stricter of the two step-time alignments)
  min_margin_4h  min(room - floor) over the last 4 h of the plan
  end_room       room at the last step
  post_breach    K-steps below floor in a 4 h continuation PAST the horizon:
                 re-simulate the plan's own space schedule from the initial
                 state with ThermalModel.simulate_trajectory, then 16 extra
                 steps at the credit arm's mean plan power (same for both
                 arms) -- only plain/no-dhw cells; resim_err = max |resim -
                 plan room| over the horizon is the null that this re-sim is
                 the plan's own physics.
Price overrides: tailspike<X>_<H>: the last H hours of the horizon cost X SEK/kWh.
Weight override: w=<value> sets config.comfort_weight.

Run from the worktree root:
  PYTHONPATH=tests/hastub python3 <this> --cells FILE  (lines: cell[;price_override][;w=val])
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import sys, json, argparse, time
from datetime import timedelta
sys.path.insert(0, os.path.join(os.getcwd(), "dev/audit/rounds/r12pre/D0/k3"))
import numpy as np

POST = 16


def run_cell(line):
    import d0s3_lib as L
    from unittest import mock
    from golden import START
    from heatpump_optimizer.optimizer import HeatPumpOptimizer
    from heatpump_optimizer.thermal_model import WeatherSeries
    parts = line.split(";")
    cell = parts[0]
    pov = None; w = None
    for p in parts[1:]:
        if p.startswith("w="):
            w = float(p[2:])
        elif p:
            pov = p
    orig = HeatPumpOptimizer._terminal_cost

    def zero_tc(self, *a, **k):
        orig(self, *a, **k)
        return (lambda *x, **y: 0.0), (lambda traj: np.zeros(traj["room"].shape[0]))

    def arm(credit, hold_kw=None):
        b = L.build(cell)
        opt = b["optimizer"]
        if w is not None:
            opt.config.comfort_weight = w
        if pov and pov.startswith("tailspike"):
            x, hh = pov[len("tailspike"):].split("_")
            p = np.array(b["prices"], dtype=float)
            p[-int(float(hh) * 4):] = float(x)
            b["prices"] = p
        seen = {}
        orig_ctb = HeatPumpOptimizer._comfort_terms_batch

        def rec_ctb(self, room_temps, upper, lower, targets, tmin, tmax, band):
            seen["tmin"] = np.array(tmin, dtype=float)
            return orig_ctb(self, room_temps, upper, lower, targets, tmin, tmax, band)
        with mock.patch.object(HeatPumpOptimizer, "_comfort_terms_batch", rec_ctb):
            if credit:
                r = opt.optimize(inputs=L.inputs_of(b))
            else:
                with mock.patch.object(HeatPumpOptimizer, "_terminal_cost", zero_tc):
                    r = opt.optimize(inputs=L.inputs_of(b))
        n = len(r.power_schedule)
        cfg = opt.config

        def fl(t):
            return cfg.get_temp_bounds(t.hour + t.minute / 60.0)[0]
        floor = np.array([max(fl(START + timedelta(hours=0.25 * i)), fl(START + timedelta(hours=0.25 * (i + 1))))
                          for i in range(n + POST)])
        room = np.asarray(r.room_temp_trajectory, dtype=float)[1:n + 1]
        objf = np.broadcast_to(seen["tmin"], (n,)).astype(float)
        if os.environ.get("V2_FLOOR", "objective") == "objective":
            floor = np.concatenate([objf, floor[n:]])
        out = dict(tail8_breach=float(np.maximum(0, floor[n - 8:n] - room[-8:]).sum()),
                   objective_floor_end=float(objf[-1]),
                   whole_breach=float(np.maximum(0, floor[:n] - room).sum()),
                   min_margin_4h=float(np.min(room[-16:] - floor[n - 16:n])),
                   min_margin_plan=float(np.min(room - floor[:n])),
                   end_room=float(room[-1]), end_floor=float(floor[n - 1]),
                   tail_kwh_2h=float(np.sum(np.asarray(r.power_schedule)[-8:]) * 0.25),
                   mean_kw=float(np.mean(r.power_schedule)))
        c = L.parse(cell)
        if c["plant"] == "plain" and not c["dhw"]:
            k = hold_kw if hold_kw is not None else out["mean_kw"]
            ps = np.concatenate([np.asarray(r.power_schedule, dtype=float), np.full(POST, k)])

            def ext(a):
                a = np.asarray(a, dtype=float)
                return np.concatenate([a, np.tile(a, 2)[n:n + POST] if len(a) >= POST else np.full(POST, a[-1])])
            ws = WeatherSeries(outdoor_temps=ext(b["outdoor"]), wind_speeds=ext(b["wind"]),
                               precipitation=ext(b["rain"]), solar_radiation=ext(b["solar"]))
            hrs = np.array([((START + timedelta(hours=0.25 * i)).hour + (START + timedelta(hours=0.25 * i)).minute / 60.0)
                            for i in range(n + POST)])
            sim = opt.model.simulate_trajectory(b["state"], ps, ws, dt_hours=0.25, step_hours=hrs)
            rs = np.asarray(sim[0], dtype=float)
            rs = rs[1:] if len(rs) == n + POST + 1 else rs
            out["resim_err"] = float(np.max(np.abs(rs[:n] - room)))
            out["post_breach"] = float(np.maximum(0, floor[n:] - rs[n:]).sum())
            out["post_min_margin"] = float(np.min(rs[n:] - floor[n:]))
            out["hold_kw"] = float(k)
        return out

    a = arm(True)
    bn = arm(False, hold_kw=a["mean_kw"])
    return {"line": line, "credit": a, "nocredit": bn}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cells", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    lines = [l.strip() for l in open(args.cells) if l.strip() and not l.startswith("#")]
    t0 = time.process_time()
    with open(args.out, "w") as f:
        for ln in lines:
            try:
                r = run_cell(ln)
            except Exception as e:  # record, keep going
                r = {"line": ln, "error": repr(e)}
            f.write(json.dumps(r) + "\n"); f.flush()
            if "error" in r:
                print("ERR", ln, r["error"], flush=True); continue
            c, n = r["credit"], r["nocredit"]
            print(f"{ln} whole {c['whole_breach']:.4f}->{n['whole_breach']:.4f} "
                  f"margin4h {c['min_margin_4h']:.3f}->{n['min_margin_4h']:.3f} end {c['end_room']:.2f}->{n['end_room']:.2f} "
                  f"post {c.get('post_breach', float('nan')):.4f}->{n.get('post_breach', float('nan')):.4f} "
                  f"resim {c.get('resim_err', float('nan')):.2e}", flush=True)
    print(f"cpu_s={time.process_time() - t0:.1f} load1={os.getloadavg()[0]:.2f}")


if __name__ == "__main__":
    main()
