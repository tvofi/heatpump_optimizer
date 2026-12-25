"""Harness 2: the experiment's update interval. argv: <repo root> <out dir> <late seconds>. Run-time patches only.

The loop is tests/features_model.py `_xi_run` (copied: importing that module runs the whole suite), the clock
advancing by `interval_in_force`. Fit: armed on a declared ThermalParameters() and closed on a true two-state
house (sysid._candidate_model, noise-free). Probe/sweep: the builder's _SW_HEAVY house, room held at 21."""
import logging
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path
from unittest import mock

ROOT, OUT, LATE = Path(sys.argv[1]), Path(sys.argv[2]), float(sys.argv[3])
sys.path[:0] = [str(ROOT / "custom_components"), str(ROOT / "tests" / "hastub")]
import numpy as np
from heatpump_optimizer import draw_range as dr
from heatpump_optimizer import sysid
from heatpump_optimizer.thermal_model import ThermalParameters

logging.disable(logging.CRITICAL)
T0 = datetime(2026, 1, 12, 23, 0, tzinfo=UTC)
LEVELS = tuple((0, kw) for kw in sysid.sweep_levels_kw(1.0, 4.0))
HEAVY = sysid.HousePlant(ua=0.15, capacity=20.0, gains=0.3, slab_mass=10.0, slab_transfer=1.0)
TOUT, COP, PMAX = 2.0, 3.0, 4.0
INTERVALS = (5, 10, 15, 20, 30, 45, 60, 90, 120)
S = sysid.SystemIdentification
ARMS = {
    "prod": S.interval_in_force,
    "configured": lambda self, m, now: m,
    "no_commanded_at": lambda self, m, now: sysid.experiment_interval(m, self.phase),
}


def run(minutes, kind, ua_scale=1.0):
    s = S(sysid.SysIdConfig())
    if kind == "fit":
        p = ThermalParameters()
        house = sysid.HousePlant.of_params(p)
        ua = house.ua * ua_scale
        model = sysid._candidate_model(ua, house.capacity, house.gains, house.slab_mass, house.slab_transfer, None)
        state = sysid._held_state(model, 21.0, TOUT)
        hold = house.power_for_heat(COP, max(ua * (21.0 - TOUT) - house.gains, 0.0))
        armed = s.arm(T0, p, 0, None)
    else:
        house, ua, state, hold = HEAVY, None, None, 2.0
        armed = s.arm(T0, learner_samples=482, probe=dr.DrawRange(), sweep=LEVELS if kind == "sweep" else None)
    assert armed, s.result.reason
    now, cmds, step_begin, step_end, updates = T0, [], None, None, 0
    while updates < 400:
        night = now.hour >= 23 or now.hour < 5
        if not night and s.phase == sysid.PHASE_ARMED:
            break
        steps = [now + timedelta(minutes=15 * k) for k in range(96)]
        horizon = np.array([0.1 if t.hour >= 23 or t.hour < 5 else 0.3 for t in steps])
        room = state.upper_floor_temperature if state is not None else 21.0
        before = s.phase
        kw = s.step(now, room, TOUT, 0.1 if night else 0.3, horizon, 0 if kind == "fit" else 482, PMAX,
                    cop=COP, plan_power_kw=hold, house=house)
        updates += 1
        if before != sysid.PHASE_STEP and s.phase == sysid.PHASE_STEP:
            step_begin = now
        if before == sysid.PHASE_STEP and s.phase != sysid.PHASE_STEP and step_end is None:
            step_end = now
        ahead = s.interval_in_force(float(minutes), now)
        if kw is not None:
            cmds.append((now, kw, ahead, before))
        if not s.active:
            break
        nxt = now + timedelta(minutes=ahead, seconds=LATE)
        if state is not None:
            q = house.delivered_heat(COP, hold if kw is None else kw)
            h = (nxt - now).total_seconds() / 3600.0
            n = max(1, int(np.ceil(h / sysid.SYSID_ROLLOUT_STEP_HOURS - 1e-9)))
            for _ in range(n):
                state = sysid._valve_drive(model, state, float(q), TOUT, h / n, False)
        now = nxt
    return s, cmds, step_begin, step_end, ua


def rle(values):
    out = []
    for v in values:
        if out and out[-1][0] == v:
            out[-1][1] += 1
        else:
            out.append([v, 1])
    return " ".join(f"{v:g}x{n}" for v, n in out) or "-"


for kind, scales in (("probe", (1.0,)), ("sweep", (1.0,)), ("fit", (1.0, 1.2))):
    for scale in scales:
        print(f"\n== {kind}" + (f" true UA = {scale} x declared" if kind == "fit" else ""))
        print("arm | int | n cmds | each cmd stood min (value x count) | step cmds: first->end of last, h | "
              "step begin->end update, h | _step_hours | " + ("levels held/planned | min per level | _first_command h | " if kind == "sweep" else "")
              + ("fit: completed UAerr% samples | " if kind == "fit" else "") + "end phase | reason")
        for arm, fn in ARMS.items():
            for m in INTERVALS:
                with mock.patch.object(S, "interval_in_force", fn):
                    s, cmds, b, e, ua = run(m, kind, scale)
                step = [c for c in cmds if c[3] == sysid.PHASE_STEP]
                real = f"{((step[-1][0] - step[0][0]).total_seconds() / 60 + step[-1][2]) / 60:.2f}" if step else "-"
                phase_h = f"{(e - b).total_seconds() / 3600:.2f}" if b and e else "-"
                row = f"{arm} | {m} | {len(cmds)} | {rle([c[2] for c in cmds])} | {real} | {phase_h} | {s._step_hours:g} | "
                if kind == "sweep":
                    firsts = [i for i, c in enumerate(cmds) if i == 0 or c[1] != cmds[i - 1][1]]
                    ends = firsts[1:] + [len(cmds)]
                    per = [round((((cmds[j - 1][0] - cmds[i][0]).total_seconds() / 60) + cmds[j - 1][2])) for i, j in zip(firsts, ends)]
                    planned = round(s._step_hours / sysid.CYCLE_HOURS)
                    first = "-" if s._first_command is None else f"{s._first_command:.3f}"
                    row += f"{len(s._levels_held)}/{planned} | {per} | {first} | "
                if kind == "fit":
                    r = s.result
                    err = "-" if r.heat_loss_kw_per_c is None else f"{100 * (r.heat_loss_kw_per_c / ua - 1):+.2f}"
                    row += f"{r.completed} {err} {len(s.samples)} | "
                print(row + f"{s.phase} | {s.result.reason}")
