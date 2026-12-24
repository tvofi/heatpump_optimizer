"""Several planned runs in a row, and one six-hour run, on the synthetic pump's 12 cells.

usage, from a tree root: python3 multi.py <harness dir> <out.json> [workers]
Rows: four 2-hour runs with 2 hours between, and one 6-hour run; cold return, warm return, flow set point;
a 4 kW pump planned at 2.5 kW and a 6 kW pump planned at 1.2 kW. Meter and temperatures report every minute.
Per run: starts (the idle stretch before it included), mean kW, mean kW without the first half hour.
"""
import itertools, json, multiprocessing as mp, os, statistics, sys
sys.path[:0] = [sys.argv[1], os.path.join(os.getcwd(), "tests")]


def one(job):
    mode, unit, (p_kw, lvl), cell = job
    import m4_arms as arms, m4_effect as m4
    from heatpump_optimizer import pump_arbiter as pa
    ki, margin, step = cell
    arm = {**arms.BASE, **arms.ARMS[unit], "lvl": lvl}
    m4.UNIT[0], m4.ENTITY_STEP[0], m4.P_KW = arm["unit"], step, p_kw
    m4.Pump.KI, m4.Pump.STOP_MARGIN, m4.Pump.MCP = ki, margin, arm["mcp"]
    m4.Pump.CV = "supply" if arm["unit"] == "flow" else "return"
    if "x" in mode:  # runs x steps each / steps between
        n_runs, rest = mode.split("x")
        spans, gap = [int(rest.split("/")[0])] * int(n_runs), int(rest.split("/")[1])
    else:
        spans, gap = ([8] * 4, 8) if mode == "four" else ([24], 0)
    space, windows = [0.0, 0.0], []
    for i, n in enumerate(spans):
        space += [0.0] * (gap if i else 0)
        windows.append((0 if not i else (len(space) - gap) * 15, len(space) * 15, (len(space) + n) * 15))
        space += [lvl] * n
    coord = arms.Coord(m4.build_plan(space, [0.0] * len(space)), arm, True)
    pump, at, now = arms.Pump(coord, arm), [0], [m4.T0]
    if hasattr(pump.held, "meter"):
        pump.held.meter.late = False
    if hasattr(pa, "_reader"):  # the reader judges a report's age by the replay's clock, not the wall's
        real = pa._reader

        def reader(*a, **k):
            r = real(*a, **k)
            if hasattr(r, "_now"):
                r._now = lambda: now[0]
            return r
        pa._reader = reader
    states, orig = coord.hass.states, coord.arbiter_inputs
    METER = "sensor.m4_power"

    def inputs():
        from harness import FakeState
        for key, unit_, value in ((METER, "kW", coord.power), (m4.RET, "°C", None), (arms.SUP, "°C", None)):
            s = states.get(key)
            if value is None and s is None:
                continue
            states.set(key, FakeState(str(value) if value is not None else s.state, unit=unit_,
                                      last_updated=now[0], last_reported=now[0]))
        return orig()
    coord.arbiter_inputs = inputs
    from datetime import timedelta
    for m in range(len(space) * 15):
        now[0] = m4.T0 + timedelta(minutes=m, seconds=10)
        pump.minute(m)
        at.append(pump.starts)
    kw = [r[1] for r in pump.log]
    runs = [{"starts": at[b] - at[idle], "kw": round(statistics.mean(kw[a:b]), 3),
             "kw_settled": round(statistics.mean(kw[a + 30:b]), 3)} for idle, a, b in windows]
    return {"row": f"{mode}|{unit}|{p_kw:.0f} kW|{lvl}", "cell": cell, "lvl": lvl, "runs": runs,
            "gap_k": getattr(pump.held, "stop_gap_k", None)}


if __name__ == "__main__":
    jobs = list(itertools.product(("four", "long"), ("ret_cold", "ret_warm", "flow"), ((4.0, 2.5), (6.0, 1.2)),
                                  itertools.product((0.04, 0.08, 0.2), (0.5, 2.0), (0.1, 0.5))))
    if os.environ.get("FRESH"):  # other pumps, plan levels, run and pause lengths
        jobs = list(itertools.product(("3x12/4", "4x4/16"), ("ret_cold", "ret_warm", "flow"), ((5.0, 1.6), (8.0, 3.0), (6.0, 2.0)),
                                      itertools.product((0.06, 0.15), (0.5, 1.0, 2.0), (0.1, 0.5))))
    if len(sys.argv) > 4:
        jobs = [j for j in jobs if f"{j[0]}|{j[1]}|{j[2][0]:.0f}" in sys.argv[4].split(",")]
    with mp.get_context("spawn").Pool(int(sys.argv[3]) if len(sys.argv) > 3 else os.cpu_count(), maxtasksperchild=1) as pool:
        got = pool.map(one, jobs, chunksize=1)
    json.dump(got, open(sys.argv[2], "w"), indent=0)
    print("cells", len(got))
