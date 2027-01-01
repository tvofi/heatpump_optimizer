"""D0.M2 (realised money): does re-planning mask the hot-water overspend that dhw_dp.py measures?

METRIC  realised_gain = SEK/day the followed house pays under production's plans minus under the same plans with the
        hot-water schedule replaced by dhw_dp.py's same-floor bound; re-planned every 30 min, day 2 of 2 scored after a
        settling day; the tank's end difference is credited at the day's mean price and COP 2.5.
COMFORT tank shortfall under 45 C inside the hot-water windows and the tank at 06:00 / 17:00 are printed for both arms.
NULL    the same cell at the flat price.
RUN     PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D0/s1/dhw_loop.py [--floor-power KW] CELL [CELL ...]
SHA 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; machine: 4 vCPU Linux container. No timing is claimed.
"""
import sys
sys.path.insert(0, "dev/audit/rounds/round13/D0/s1")
from dhw_dp import build, total, om, PLAYED, DT, dp, np, mock, json  # noqa: E402  (pins threads before numpy)
import dataclasses, os, time  # noqa: E402,E401
from datetime import timedelta  # noqa: E402
import cells as cells_mod  # noqa: E402
from cells import swapins  # noqa: E402
import golden  # noqa: E402

EVERY, DAY = 2, 96


def cut(obj, n, m):
    """A dataclass or array with every horizon-long series cut to its first ``m`` steps."""
    if dataclasses.is_dataclass(obj):
        return dataclasses.replace(obj, **{f.name: cut(getattr(obj, f.name), n, m) for f in dataclasses.fields(obj) if f.init})
    if isinstance(obj, (np.ndarray, list, tuple)) and len(obj) >= n:
        return obj[:m]
    return obj


def loop(cell, bound):
    opt, inp0 = build(cell)
    state, n = inp0.state, len(inp0.forecast.prices)
    paid, tanks, price, fell = [], [], [], 0
    space_kwh = dhw_kwh = dhw_paid = 0.0
    for k in range(0, 2 * DAY, EVERY):
        roll = {f.name: np.roll(np.asarray(getattr(inp0.forecast, f.name), float), -k) for f in dataclasses.fields(inp0.forecast)
                if isinstance(getattr(inp0.forecast, f.name), np.ndarray)}
        now = golden.START + timedelta(hours=k * DT)
        state = dataclasses.replace(state, outdoor_temperature=float(roll["outdoor_temps"][0]))
        inp = dataclasses.replace(inp0, state=state, start_time=now, forecast=dataclasses.replace(inp0.forecast, **roll))
        pl = []

        def rec(o, *a, **kw):
            r = PLAYED(o, *a, **kw)
            pl.append((a, (o._space_avail, o._dhw_requirement), r.objective_value + r.dhw_breach_cost))
            return r
        with mock.patch.object(om, "_played_plan", rec):
            p = opt.optimize(inputs=inp)
        a, st, _ = min(pl, key=lambda z: abs(z[2] - total(p)))
        d = np.asarray(a[5], float)
        if bound:
            keep = (opt._space_avail, opt._dhw_requirement)
            opt._space_avail, opt._dhw_requirement = st
            row = dp(opt, inp, a, st)
            opt._space_avail, opt._dhw_requirement = keep
            if row["ok"] and row["gain"] > 0:
                d = np.array(row["after"])
            else:
                fell += 1
        h, s = a[0], np.asarray(a[4], float)
        trail = om.WalkTrail()
        w = opt.model.simulate_trajectory_with_dhw(
            initial_state=state, space_power_schedule=np.asarray(a[6], float)[:EVERY], dhw_power_schedule=d[:EVERY], weather=cut(a[2], n, EVERY),
            step_hours=np.asarray(h.step_hours)[:EVERY], dt_hours=DT, dhw_draw_rates=np.asarray(a[3])[:EVERY],
            valve_targets=None if h.valve_targets is None else np.asarray(h.valve_targets)[:EVERY], trail=trail)
        end = trail.states[-1]
        since = state.dhw_hours_since_legionella
        state = dataclasses.replace(end, dhw_hours_since_legionella=None if since is None else min(since + EVERY * DT, 60.0),
                                    dhw_charge_under_way=bool(d[EVERY - 1] > 0))
        tanks += [float(x) for x in w[4][1:EVERY + 1]]
        price += [float(x) for x in roll["prices"][:EVERY]]
        paid += [float((s[i] + d[i]) * roll["prices"][i] * DT) for i in range(EVERY)]
        if k >= DAY:
            space_kwh += float(s[:EVERY].sum() * DT)
            dhw_kwh += float(d[:EVERY].sum() * DT)
            dhw_paid += float(np.sum(d[:EVERY] * roll["prices"][:EVERY]) * DT)
    t = np.array(tanks[DAY:])
    hr = (np.arange(DAY) + 1) * DT
    inside = ((hr > 6) & (hr <= 8.5)) | ((hr > 17) & (hr <= 22))
    return dict(paid=sum(paid[DAY:]), short=float(np.maximum(0, 45 - t[inside]).sum()), at6=float(t[23]), at17=float(t[67]), start=tanks[DAY - 1], end=float(t[-1]),
                mean=float(np.mean(price[DAY:])), room=float(state.room_temperature), space_kwh=space_kwh, dhw_kwh=dhw_kwh, dhw_paid=dhw_paid, fell=fell, cap=opt.model.params.dhw_store.capacity_kwh_per_c)


def main():
    t0, args = time.process_time(), sys.argv[1:]
    if args[0] == "--floor-power":
        cells_mod.PLANTS = {k: ({**c, "heat_pump_min_power": float(args[1])}, st) for k, (c, st) in cells_mod.PLANTS.items()}
        args = args[2:]
    for cell in args:
        a, b = loop(cell, False), loop(cell, True)
        credit = ((b["end"] - b["start"]) - (a["end"] - a["start"])) * a["cap"] / 2.5 * a["mean"]
        print("ROW", json.dumps(dict(cell=cell, prod=a, bound=b)))
        print(f"RESULT realised_gain[{cell}]={a['paid'] - b['paid'] + credit:.4f} SEK/day")
        print(f"RESULT realised_dhw_gain[{cell}]={a['dhw_paid'] - b['dhw_paid'] + credit:.4f} SEK/day")
        print(f"RESULT realised_share[{cell}]={(a['paid'] - b['paid'] + credit) / max(abs(a['paid']), 1e-9):.5f} ratio", flush=True)
    print(f"RESULT thread_factor={(time.process_time() - t0) / max(time.thread_time(), 1e-9):.3f}\nRESULT load1={os.getloadavg()[0]:.2f}\nRESULT swapins={swapins()}")


if __name__ == "__main__":
    main()
