"""D0.M2 (realised money): the missed space basin of which_seed.py, followed in closed loop.

METRIC  realised_gain = SEK/day paid under production's plans minus under production plus two starts (price-ranked at 0.6x of
        the median start energy, and a constant level), re-planned every 30 min; days 2..D scored, the buffer's and the
        room's end differences credited at the mean price (tank litres x 1.163 Wh, COP 3).
NULL    the same cell at the flat price.  COMFORT K*h under the band floor / over its ceiling, both arms.
RUN     PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D0/s1/space_loop.py [--days D] CELL [CELL ...]
SHA 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; machine: 4 vCPU Linux container. No timing is claimed.
"""
import sys
sys.path.insert(0, "dev/audit/rounds/round13/D0/s1")
from cells import build, om, swapins  # noqa: E402  (pins threads before numpy)
import dataclasses, json, os, time  # noqa: E402,E401
from datetime import timedelta  # noqa: E402
from unittest import mock  # noqa: E402
import numpy as np  # noqa: E402
import golden, race  # noqa: E402,E401
from dhw_loop import cut  # noqa: E402

DT, EVERY = 0.25, 2


def loop(cell, strong, days):
    opt, inp0 = build(cell)
    state, n, depth = inp0.state, len(inp0.forecast.prices), [0]
    fc = {f.name: np.asarray(getattr(inp0.forecast, f.name), float) for f in dataclasses.fields(inp0.forecast)
          if isinstance(getattr(inp0.forecast, f.name), np.ndarray)}

    def seam(objective, candidates, bounds, *a, **k):
        if depth[0]:
            return race.REAL(objective, candidates, bounds, *a, **k)
        depth[0] = 1
        try:
            c = [np.asarray(x, float) for x in candidates]
            more = [race.extras(c, bounds, now_price[0], c[0], np.random.default_rng(13))[i] for i in (1, 6)]
            return race.REAL(objective, [*candidates, *more], bounds, *a, **k)
        finally:
            depth[0] = 0
    now_price = [None]
    paid, kwh, ends, comfort = [], [], [], [0.0, 0.0]
    for k in range(0, int(days * 96), EVERY):
        roll = {q: np.roll(v, -k) for q, v in fc.items()}
        now_price[0] = roll["prices"]
        now = golden.START + timedelta(hours=k * DT)
        state = dataclasses.replace(state, outdoor_temperature=float(roll["outdoor_temps"][0]))
        inp = dataclasses.replace(inp0, state=state, start_time=now, forecast=dataclasses.replace(inp0.forecast, **roll))
        with mock.patch.object(om, "_multi_start_minimize", seam if strong else race.REAL):
            r = opt.optimize(inputs=inp)
        s = np.asarray(r.power_schedule, float)[:EVERY]
        w = om.WeatherSeries(outdoor_temps=roll["outdoor_temps"][:EVERY], wind_speeds=roll["wind_speeds"][:EVERY],
                             precipitation=roll["precipitation"][:EVERY], solar_radiation=roll["solar_radiation"][:EVERY])
        trail = om.WalkTrail()
        t = opt.model.simulate_trajectory_with_dhw(
            initial_state=state, space_power_schedule=s, dhw_power_schedule=np.zeros(EVERY), weather=w, dt_hours=DT, dhw_draw_rates=np.zeros(EVERY),
            step_hours=np.array([(now.hour + now.minute / 60 + i * DT) % 24 for i in range(EVERY)]), trail=trail)
        lo, hi = opt.config.get_temp_bounds(now.hour + now.minute / 60, now)
        if k >= 96:
            paid += list(s * roll["prices"][:EVERY] * DT)
            kwh.append(float(s.sum() * DT))
            for z in (t[2], t[3]) if opt.model.params.several_zones else (t[0],):
                comfort[0] += float(np.maximum(lo - np.asarray(z[1:], float), 0).sum() * DT)
                comfort[1] += float(np.maximum(np.asarray(z[1:], float) - hi, 0).sum() * DT)
        state = trail.states[-1]
        if (k + EVERY) in (96, int(days * 96)):
            ends.append((state.buffer_tank_temperature, state.room_temperature, state.slab_temperature))
    return dict(paid=float(sum(paid)) / (days - 1), kwh=sum(kwh) / (days - 1), ends=ends, comfort=comfort)


def main():
    args, days, t0 = sys.argv[1:], 3, time.process_time()
    if args[0] == "--days":
        days, args = int(args[1]), args[2:]
    for cell in args:
        a, b = loop(cell, False, days), loop(cell, True, days)
        opt, inp = build(cell)
        cap = opt.model.params.buffer_tank_volume * 1.163e-3
        rise = [(x["ends"][1][0] - x["ends"][0][0]) * cap / 3.0 for x in (a, b)]
        credit = (rise[1] - rise[0]) * float(np.mean(inp.forecast.prices)) / (days - 1)
        print("ROW", json.dumps(dict(cell=cell, prod=a, seeded=b)))
        print(f"RESULT realised_gain[{cell}]={a['paid'] - b['paid'] + credit:.4f} SEK/day", flush=True)
    print(f"RESULT thread_factor={(time.process_time() - t0) / max(time.thread_time(), 1e-9):.3f}\nRESULT load1={os.getloadavg()[0]:.2f}\nRESULT swapins={swapins()}")


if __name__ == "__main__":
    main()
