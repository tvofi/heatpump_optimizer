"""replay.py with an Off window each night, 02:00 to 04:00, which the planner is told and which cuts a held cycle off.

A due disinfection cycle planned by a tree's optimizer, played on ONE house of its own and judged by the tree's own LegionellaGuard.
    python3 replay.py <tree,tree> <old,new> <houses.json> <jobs> <out.jsonl> [n houses or id,id] [hyst K]
Plant (the same numbers for both trees, none of the tree's model): minute steps; layered = two parts, taps and hot-water charge the upper, rooms
and heating the lower; uniform and tank in tank = one body of water; separate = a tank of its own beside a buffer.
A due cycle comes into the 24 h horizon a day ahead: from there on the plan is solved at least each 6 h, at the plan's own cycle start, and each half hour
while a boost runs. Between cycles the pump keeps the store by thermostat, alike for both trees, and nothing is solved.
Held (guard.holding): hot water at the pump's full power up to the cycle's temperature, no heating of the pump's own. The pump modulates at its
target; with `hyst` it stops there and starts again that many K lower.
Credit: free disinfection on (held 20 min within 0.5 K), the guard's. `instant` is the first minute at 59.0, the other rule's credit."""
import os, sys
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"): os.environ.setdefault(v, "1")
sys.path.insert(0, sys.argv[1].split(",")[0] + "/dev/audit/harnesses")
import asyncio, dataclasses, json, logging, multiprocessing, time, warnings
from concurrent.futures import ProcessPoolExecutor, as_completed
from datetime import datetime, timedelta, timezone
DAYS, INTERVAL = 14, 7 * 24.0


def life(tree, side, row, hyst):
    warnings.simplefilter("ignore"); logging.disable(logging.CRITICAL)
    from disinfection_cycle import enter, guard_for
    enter(tree)
    import numpy as np
    from homeassistant.util import dt as dt_util
    from heatpump_optimizer import optimizer as O, thermal_model as TM
    from profiles import prices, solve_inputs, weather
    cfg, k = row[side], row["plant"]
    p = TM.ThermalParameters.from_config(cfg)
    ocfg = dataclasses.replace(O.OptimizationConfig.from_mapping(cfg), horizon_hours=24, time_step_minutes=15)
    start = datetime(2026, 1, 15); t0 = start.replace(tzinfo=timezone.utc)
    ot, wi, ra, so = (np.asarray(x, float)[:96] for x in weather(row["climate"], start)); px = np.asarray(prices(row["price"], start), float)[:96]
    kind = row["kind"]; one = kind in ("uniform", "tank_in_tank"); C = k["c_hot"] + k["c_low"]
    hot, low, room, slab = 50.0, 50.0 if one else 42.0, 21.0, 24.0
    everyday, top = float(p.dhw_max_temp), float(p.dhw_cycle_temp if getattr(p, "dhw_cycle_temp", None) else 60.0)
    action, st = {"dhw_reason": "idle"}, dict(plan_at=None, tank=[], res=None)
    g = guard_for(p, cfg, action, lambda: st["plan_at"], lambda: st["tank"])
    first = t0 - timedelta(hours=INTERVAL - 24.0); g.last_cycle = first
    off = np.array([8 <= x < 16 for x in range(96)])  # Off each night 02:00 to 04:00
    g._interrupted = lambda started: "cut_off" if off[(int((dt_util.now() - t0).total_seconds()) // 900) % 96] else None
    credits, attempts, opened, instant, solves, kwh_win, held, resting, peak, shown, boost_min = [], [], [], [], 0, 0.0, 0, False, 0.0, 0, 0
    last_attempt, begun, was, inst_open, slow, win, kwh = None, first, False, False, 0.0, False, 0.0
    peaks = []
    for m in range(DAYS * 1440):
        now = t0 + timedelta(minutes=m); dt_util.freeze(now); q = (m // 15) % 96
        reading = round(hot, 1)
        due = (now - g.last_cycle).total_seconds() / 3600.0 >= INTERVAL - 24.0
        win = due if m % 30 == 0 else win and due  # opens on the half hour, where a plan is made
        if m % 30 == 0 or win: asyncio.run(g.async_observe(reading, None) if m % 30 == 0 else sample(g, reading, now))
        if g.last_cycle != begun:
            credits.append(m); begun = g.last_cycle; peaks.append(round(peak, 1)); peak = 0.0; win = False
            st.update(plan_at=None, tank=[], res=None); action["dhw_reason"] = "idle"
            asyncio.run(g.follower.async_follow())  # the credited boost closes
        if reading >= 59.0 and not inst_open and win: instant.append(m); inst_open = True
        if not win: inst_open = False
        if win and m % 15 == 0:
            i = None if st["plan_at"] is None else int((now - st["plan_at"]).total_seconds() // 900)
            r = st["res"]
            soon = r is not None and r.dhw_reasons[i] == "legionella" and i > 0 and r.dhw_reasons[i - 1] != "legionella"
            if m % 30 == 0 and (r is None or i >= 24 or soon or g.boost_active or (i > 0 and r.dhw_reasons[i] == "legionella")):
                buf = low
                if side == "old": buf = hot if kind != "separate" else low     # one node, its one probe
                elif one: buf = hot if r is None else float(r.buffer_temp_trajectory[min(i, 95)])  # the single probe seeds hot water, the buffer follows the plan
                state = TM.ThermalState(room_temperature=room, slab_temperature=slab, outdoor_temperature=float(ot[q]), dhw_temperature=reading,
                                        dhw_hours_since_legionella=g.hours_since(), upper_floor_temperature=room, lower_floor_temperature=room, buffer_tank_temperature=buf)
                w = time.time(); roll = lambda x: np.roll(x, -q)
                r = O.HeatPumpOptimizer(TM.ThermalModel(p), ocfg).optimize(inputs=solve_inputs(initial_state=state, prices=roll(px), outdoor_temps=roll(ot), wind_speeds=roll(wi),
                    precipitation=roll(ra), solar_radiation=roll(so), off_steps=roll(off), start_time=start + timedelta(minutes=m)))
                slow += time.time() - w; solves += 1
                if str(r.status).startswith("failed"): raise RuntimeError(r.status)
                st.update(plan_at=now, tank=list(r.dhw_temp_trajectory), res=r); i = 0
            action["dhw_reason"] = r.dhw_reasons[i]
            asyncio.run(g.follower.async_follow())
            ps, ph = float(r.power_schedule[i]), float(r.dhw_power_schedule[i])
        if win and m % 15 and g.boost_active: asyncio.run(g.follower.async_follow())
        if g.boost_active and not was: opened.append(m)
        was = g.boost_active; boost_min += was
        if g.attempt is not None and g.attempt != last_attempt: attempts.append(m); last_attempt = g.attempt
        # the pump
        out, sun = float(ot[q]), float(so[q]); hour = (m / 60.0) % 24.0; mh = 1 / 60.0
        if not win:
            cap = 50.0  # the user's set-point, whichever tree
            ph = k["pmax"] if ph_on(st, hot, cap) else 0.0
            ps = 0.0 if ph or one else (k["pmax"] if low < 43.0 else 0.0)
        else:
            cyc = action["dhw_reason"] == "legionella" or g.holding
            if g.holding: ph, ps, held = k["pmax"], 0.0, held + 1; 
            elif i is not None: ps, ph = float(st["res"].power_schedule[i]), float(st["res"].dhw_power_schedule[i])
            cap = top if cyc else everyday
        if off[q]: ps = ph = 0.0
        need = k["ua_out"] * (room - out)
        flow = min(low, room + 12.0 * (21.0 - room) + 2.0); emit = max(0.0, k["ua"] * (flow - slab))
        draw = k["draw"][q]
        cop = lambda t: min(max(3.4 + 0.05 * out - 0.03 * (t - 40.0), 1.6), 5.5)
        def put(T, el, lim, Ccap, load):
            """Electricity taken: `el`, less at the limit; none there with a thermostat that rests."""
            nonlocal resting
            if el <= 0: return 0.0
            if hyst:
                resting = T >= lim - 0.05 if not resting else T > lim - hyst
                if resting: return 0.0
            return min(el, max(0.0, (lim - T) * Ccap * 60.0 + load) / cop(T))
        stand = lambda T, c: 0.0015 * (T - 18.0)
        if one:
            el = put(hot, ps + ph, cap, C, emit + draw + 2 * stand(hot, C))
            hot += (el * cop(hot) - emit - draw - 2 * stand(hot, C)) * mh / C; low = hot
        else:
            eh = put(hot, ph, cap, k["c_hot"], draw + stand(hot, 1)); es = min(ps, max(0.0, (55.0 - low) * k["c_low"] * 60.0 + emit) / cop(low)); el = eh + es
            hot += (eh * cop(hot) - draw - stand(hot, 1)) * mh / k["c_hot"]; low += (es * cop(low) - emit - stand(low, 1)) * mh / k["c_low"]
            if kind == "layered" and low > hot: hot = low = (hot * k["c_hot"] + low * k["c_low"]) / C
        kwh_win += el * mh if win else 0.0; kwh += el * mh
        if win: peak = max(peak, hot)
        qs = k["k_slab"] * (slab - room); slab += (emit - qs) * mh / k["c_slab"]
        room += (qs + 0.3 + sun * k["area"] * 2.5e-4 - need) * mh / k["c_air"]
    marks = [-(INTERVAL - 24.0) * 60, *credits, DAYS * 1440]
    gap = max(b - a for a, b in zip(marks, marks[1:])) / 1440.0
    h = lambda xs: [round(x / 60.0, 2) for x in xs]
    return dict(credits=h(credits), attempts=h(attempts), opened=h(opened), instant=h(instant), gap_d=round(gap, 2), kwh_win=round(kwh_win, 1), kwh=round(kwh, 1),
                held_h=round(held / 60, 2), boost_h=round(boost_min / 60, 2), peaks=peaks, last_peak=round(peak, 1), solves=solves, solve_s=round(slow), room=round(room, 1), store=round(hot, 1), low=round(low, 1))


def ph_on(st, T, lim):
    """A thermostat with 4 K between stop and start."""
    on = st.get("on", False); on = T < lim - 0.05 if on else T < lim - 4; st["on"] = on
    return on


async def sample(g, tank, now):
    """LegionellaGuard.async_sample with the reading handed in."""
    await g.async_track(tank); g.follower.tank_c = tank; g.sensor_step.observe(tank); g._note_peak(tank, now)


def one(a):
    tree, side, row, hyst = a; head = {k: row[k] for k in ("id", "kind", "vol", "loss", "price", "climate")}; t = time.time()
    try: return {**head, "side": side, **life(tree, side, row, hyst), "s": round(time.time() - t)}
    except Exception as e:  # noqa: BLE001
        import traceback; return {**head, "side": side, "error": traceback.format_exc()[-600:]}


if __name__ == "__main__":
    trees, sides, houses, jobs, out = sys.argv[1:6]; rows = json.load(open(houses)); pick = sys.argv[6] if len(sys.argv) > 6 else ""
    rows = [r for r in rows if r["id"] in pick.split(",")] if "-" in pick else rows[:int(pick or len(rows))]
    done = {(d["id"], d["side"]) for d in map(json.loads, open(out))} if os.path.exists(out) else set()  # go on where a run was ended
    hyst = float(sys.argv[7]) if len(sys.argv) > 7 else 0.0
    with ProcessPoolExecutor(int(jobs), mp_context=multiprocessing.get_context("spawn"), max_tasks_per_child=1) as ex, open(out, "a") as f:
        for fu in as_completed([ex.submit(one, (t, s, r, hyst)) for r in rows for t, s in zip(trees.split(","), sides.split(",")) if (r["id"], s) not in done]):
            f.write(json.dumps(fu.result()) + "\n"); f.flush()
    print("COMPLETE", len(rows))
