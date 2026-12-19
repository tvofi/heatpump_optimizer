#!/usr/bin/env python3
"""V2 own harness, D2-k3-14 (draw-range-censored).

Own metric: over a probe of N=12 ceiling-commanded intervals, k of which are
censored (draw = c x true floor 1.5 kW, the rest the true top 5.0 kW), the
share of censored intervals the ceiling store ADMITS, and the top the solve
books (solve_band.max_kw, configured 6.0). Driven through the public
``draw_range.fold`` (Span(experiment=True)) with ceiling_frozen computed by
the production ``coordinator._ceiling_frozen`` on a stub coordinator.
Store states: fresh (no ordinary run yet), restored store-only record
(from_dict without config), primed with 10 ordinary runs (cfg_min = true
floor), primed with cfg_min understated (1.0).

Run from WT: PYTHONPATH=tests/hastub:custom_components:tests python3 own/D2-k3-14.py [--perturb]
--perturb: draw_range.AGREE_TOLERANCE 0.15 -> 0.25 (finder's perturbation).
--fix-a: floor_in_force_kw falls back to params.min_electrical_power (my own seam-(a) control).
"""
import os
import sys
from types import SimpleNamespace
from unittest import mock

for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(v, "1")

import harness  # noqa: F401  (tests/ stub bootstrap)
from heatpump_optimizer import coordinator, draw_range, learning_freeze
from heatpump_optimizer.thermal_model import probe_install

FLOOR, TOP, CFG_MAX = 1.5, 5.0, 6.0
CMD = SimpleNamespace(written_c=55.0, ceiling_c=55.0, gate_c=20.0)
ORD = SimpleNamespace(written_c=40.0, ceiling_c=55.0, gate_c=20.0)


def stub(draw, power):
    return SimpleNamespace(
        _accuracy=SimpleNamespace(draw=draw), _measured_power=power,
        _learning_frozen=lambda *k, sample, evidence: learning_freeze.reason(
            learning_freeze.Facts(), k, sample, evidence))


def run(state, cfg_min, c, k, params_floor_fix=False):
    params = SimpleNamespace(min_electrical_power=cfg_min, max_electrical_power=CFG_MAX,
                             flow_lift_power_floor_kw=0.0)
    draw = draw_range.DrawRange()
    t = 1.7e9
    if state == "restored":
        draw = draw_range.DrawRange.from_dict({"ceiling": [], "idle": []})
    if state.startswith("primed"):
        for _ in range(10):
            draw_range.fold(draw, FLOOR, (cfg_min, 0.0), params, frozen=False, distorted=False,
                            defrost=False, command=ORD, span=draw_range.Span(t, t + 1800))
            t += 1800
    seq = [c * FLOOR] * k + [TOP] * (12 - k)
    admitted = 0
    for d in seq:
        before = len(draw.ceiling)
        cf = coordinator._ceiling_frozen(stub(draw, d))
        draw_range.fold(draw, d, (cfg_min, 0.0), params, frozen=False, distorted=False, defrost=False,
                        command=CMD, ceiling_frozen=cf,
                        span=draw_range.Span(t, t + 900, experiment=True))
        if d != TOP and len(draw.ceiling) > before:
            admitted += 1
        t += 900
    band = draw_range.solve_band(draw, params, probe_install({}), t)
    return admitted, band.max_kw


def main():
    ctxs = []
    if "--perturb" in sys.argv:
        ctxs.append(mock.patch.object(draw_range, "AGREE_TOLERANCE", 0.25))
    if "--fix-a" in sys.argv:
        orig = draw_range.floor_in_force_kw
        # fallback when unkeyed: the configured minimum the coordinator holds (here 1.5 via closure)
        ctxs.append(mock.patch.object(draw_range, "floor_in_force_kw",
                                      lambda d: orig(d) if d.config is not None else 1.5))
    for cx in ctxs:
        cx.__enter__()
    arms = [("fresh", 1.5), ("restored", 1.5), ("primed_ok", 1.5), ("primed_low", 1.0)]
    for state, cfg_min in arms:
        for c in (1.0, 1.1, 1.2, 1.3):
            for k in (0, 6, 7, 8):
                if k == 0 and c != 1.0:
                    continue
                adm, top = run(state, cfg_min, c, k)
                print(f"RESULT {state} cfg_min={cfg_min} c={c} censored={k}/12 admitted={adm} "
                      f"solve_max={top:.2f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")


if __name__ == "__main__" and "--selfheal" not in sys.argv:
    main()


def selfheal():
    """Attack: after a narrowed store (fresh, 8/12 at floor), do ordinary
    ceiling-written intervals drawing above 1.15 x median clear it?"""
    params = SimpleNamespace(min_electrical_power=1.5, max_electrical_power=CFG_MAX, flow_lift_power_floor_kw=0.0)
    draw = draw_range.DrawRange()
    t = 1.7e9
    for d in [FLOOR] * 8 + [TOP] * 4:
        cf = coordinator._ceiling_frozen(stub(draw, d))
        draw_range.fold(draw, d, (1.5, 0.0), params, frozen=False, distorted=False, defrost=False,
                        command=CMD, ceiling_frozen=cf, span=draw_range.Span(t, t + 900, experiment=True))
        t += 900
    out = [draw_range.solve_band(draw, params, probe_install({}), t).max_kw]
    for d in (3.0, 3.0, 3.0):
        draw_range.fold(draw, d, (1.8, 0.0), params, frozen=False, distorted=False, defrost=False,
                        command=CMD, span=draw_range.Span(t, t + 1800))
        t += 1800
        out.append(draw_range.solve_band(draw, params, probe_install({}), t).max_kw)
    print("RESULT selfheal solve_max after 0,1,2,3 ceiling-written 3.0 kW ordinary draws:", out)


if __name__ == "__main__" and "--selfheal" in sys.argv:
    selfheal()
