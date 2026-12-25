"""m17.py single|loop [house..]: M17 taken out. Arm = v11.0.0 away.solve_bands (old_away.py, from 8178ae9f): ONE comfort band.
Run from the m17 tree root (old_away.py copied into the package). Recovery flag computed as away._apply_return does."""
import sys, copy, math, hashlib, importlib
from dataclasses import replace
from datetime import timedelta
sys.path[:0] = ["tests", "tests/hastub", "."]
import numpy as np
import golden as G
from profiles import solve_inputs
PK = G.HeatPumpOptimizer.__module__.rsplit(".", 1)[0]
A, OA = (importlib.import_module(PK + "." + m) for m in ("away", "old_away"))
COLD = dict(room_temperature=16.0, slab_temperature=17.0, upper_floor_temperature=16.0, lower_floor_temperature=16.0, buffer_tank_temperature=30.0, dhw_temperature=35.0)
def build(house):
    b = G.make(**G.SCENARIOS[house])
    return b, b["optimizer"].model, b["optimizer"].config, replace(b["state"], **COLD)
def away_state(model, cfg, st, left, when, out):
    """left: hours to the return at solve time `when` (None: no away period)."""
    if left is None or left <= 0:
        return A.AwayState()
    ret = when + timedelta(hours=left)
    target = cfg.get_comfort_temp(ret.hour + ret.minute / 60.0, when=ret)
    rec = A.estimate_recovery_hours(model, st, target, out)
    s = A.AwayState(active=True, source="m17", return_time=ret, hours_until_return=left, recovery_hours=rec,
                    target_temperature=16.0, setback_temperature=16.0, dhw_min_temperature=20.0)
    if left <= rec + A.RECOVERY_MARGIN_HOURS:
        s.recovery_active, s.target_temperature = True, target
    return s
def solve(model, cfg, st, state, arm, series, when):
    bands, dhw = A.solve_bands(cfg, model.params, state)
    if arm == "arm":
        bands = OA.solve_bands(cfg, model.params, state)[0]   # comfort band only; hot-water fields stay as in base
    c = replace(copy.deepcopy(cfg), **bands)
    m = G.ThermalModel(replace(model.params, **dhw))
    opt = G.HeatPumpOptimizer(m, c)
    r = opt.optimize(inputs=solve_inputs(initial_state=st, prices=series[0], outdoor_temps=series[1], wind_speeds=series[2],
                                         precipitation=series[3], solar_radiation=series[4], start_time=when))
    return r, m, c
def sig(r):
    return hashlib.sha1(np.round(np.r_[r.power_schedule, r.dhw_power_schedule], 6).tobytes()).hexdigest()[:8]
def under(cfg, room, start):
    """degree-hours under the normal comfort target and under the normal floor, for room samples at 15-min marks from `start`."""
    tgt = floor = 0.0
    for i, t in enumerate(room):
        w = start + timedelta(minutes=15 * i); h = w.hour + w.minute / 60.0
        tgt += max(0.0, cfg.get_comfort_temp(h, when=w) - t) * 0.25
        floor += max(0.0, cfg.get_temp_bounds(h, when=w)[0] - t) * 0.25
    return tgt, floor
def series_of(b):
    return [b[k] for k in ("prices", "outdoor", "wind", "rain", "solar")]
def single(house):
    b, model, cfg, st = build(house)
    s = series_of(b)
    for ret in (None, 6, 12, 18):
        state = away_state(model, cfg, st, ret, G.START, float(s[1][0]))
        info = "control (no away)" if ret is None else f"return +{ret}h recovery_est={state.recovery_hours:.2f}h recovery_active={state.recovery_active}"
        old = OA.solve_bands(cfg, model.params, state)[0]
        print(f"# {house} {info}; old one-band min/target = {old['min_temp']}/{old['target_temp']}")
        for arm in ("base", "null", "arm"):
            r, m, _ = solve(model, cfg, st, state, arm, s, G.START)
            room = np.asarray(r.sensor_trajectory(m.params.two_zone_enabled), float)
            line = f"{house}\t{ret}\t{arm}\tcost={r.predicted_cost:.3f} deferred={r.deferred_energy_cost:.3f} obj={r.objective_value:.3f} plan={sig(r)}"
            if ret is not None:
                k = ret * 4
                tgt, floor = under(cfg, room[k:96], G.START + timedelta(hours=ret))
                line += f" room@return={room[k]:.2f} Kh_under_target={tgt:.2f} Kh_under_floor={floor:.2f}"
            print(line, flush=True)
def loop(house, rets=(None, 6, 12, 18), end=36):
    """hourly receding horizon: re-resolve away, re-solve 24 h, apply the first hour, carry the plan's own state."""
    b, model, cfg, st0 = build(house)
    full = [np.tile(np.asarray(x, float), 3) for x in series_of(b)]
    for ret in rets:
        for arm in ("base", "null", "arm"):
            if ret is None and arm == "null": continue
            st, cost, kwh, room, flips = replace(st0), 0.0, 0.0, [st0.room_temperature], []
            for hr in range(end):
                when = G.START + timedelta(hours=hr)
                s = [x[hr * 4:hr * 4 + 96] for x in full]
                state = away_state(model, cfg, st, None if ret is None else ret - hr, when, float(s[1][0]))
                if state.recovery_active: flips.append(hr)
                r, m, _ = solve(model, cfg, st, state, arm, s, when)
                p = np.asarray(r.power_schedule[:4]) + (np.asarray(r.dhw_power_schedule[:4]) if len(r.dhw_power_schedule) else 0)
                cost += float(np.sum(p * s[0][:4]) * 0.25); kwh += float(np.sum(p) * 0.25)
                two = m.params.two_zone_enabled
                room += [float(v) for v in np.asarray(r.sensor_trajectory(two), float)[1:5]]
                up = dict(room_temperature=float(r.room_temp_trajectory[4]), slab_temperature=float(r.slab_temp_trajectory[4]),
                          dhw_temperature=float(r.dhw_temp_trajectory[4]) if len(r.dhw_temp_trajectory) else st.dhw_temperature)
                if len(r.buffer_temp_trajectory): up["buffer_tank_temperature"] = float(r.buffer_temp_trajectory[4])
                if two: up.update(upper_floor_temperature=float(r.upper_temp_trajectory[4]), lower_floor_temperature=float(r.lower_temp_trajectory[4]))
                st = replace(st, outdoor_temperature=float(full[1][(hr + 1) * 4]), **up)
            line = f"{house}\t{ret}\t{arm}\tcost_{end}h={cost:.3f} kWh={kwh:.2f} room_end={room[-1]:.2f} slab_end={st.slab_temperature:.2f}"
            if ret is not None:
                k = ret * 4
                tgt, floor = under(cfg, room[k:end * 4], G.START + timedelta(hours=ret))
                line += (f" room@return={room[k]:.2f} Kh_under_target={tgt:.2f} Kh_under_floor={floor:.2f}"
                         f" recovery_from_h={flips[0] if flips else None}")
            print(line, flush=True)
if __name__ == "__main__":
    for h in sys.argv[2:] or ["winter_single_dhw", "winter_two_zone_dhw"]:
        (single if sys.argv[1] == "single" else loop)(h)
