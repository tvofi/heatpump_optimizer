"""Shared plumbing for the mb_* harnesses (round 12, D2 s1, M1 power-monotone / store-bounds).

Not a harness on its own: imported by mb_power_monotone.py and mb_store_bounds.py.
Solves one golden scenario (tests/golden.py:SCENARIOS through golden.capture's own
input assembly) while recording every ThermalModel.simulate_trajectory_with_dhw /
simulate_trajectory call, then identifies the call that produced the published
trajectory (the result's room/slab trajectories, bit-equal) so it can be replayed
with perturbed inputs.
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import copy
import sys

sys.path.insert(0, "tests")
sys.path.insert(0, "custom_components")

import numpy as np  # noqa: E402

import golden  # noqa: E402
from heatpump_optimizer import thermal_model as tm  # noqa: E402

_ORIG_WD = tm.ThermalModel.simulate_trajectory_with_dhw
_ORIG_SP = tm.ThermalModel.simulate_trajectory
KEEP = 60


def _snap(v):
    if isinstance(v, np.ndarray):
        return v.copy()
    if isinstance(v, tm.ThermalState):
        return copy.deepcopy(v)
    return v


class Recorder:
    def __init__(self):
        self.calls = []
        self.active = True

    def wrap(self, orig, kind):
        rec = self

        def wrapper(model, *args, **kwargs):
            out = orig(model, *args, **kwargs)
            if rec.active:
                sa = tuple(_snap(a) for a in args)
                sk = {k: _snap(v) for k, v in kwargs.items() if k != "end_state"}
                rec.calls.append((kind, model, sa, sk, out))
                if len(rec.calls) > KEEP:
                    rec.calls.pop(0)
            return out
        return wrapper


def solve(name):
    """Run golden.capture's solve for ``name``; return (built, result, walk) where walk
    describes the published trajectory call: dict(kind, model, args, kwargs, out)."""
    spec = golden.SCENARIOS[name]
    rec = Recorder()
    tm.ThermalModel.simulate_trajectory_with_dhw = rec.wrap(_ORIG_WD, "with_dhw")
    tm.ThermalModel.simulate_trajectory = rec.wrap(_ORIG_SP, "space")
    holder = {}
    orig_opt = golden.HeatPumpOptimizer.optimize

    def opt_wrap(self, *a, **k):
        res = orig_opt(self, *a, **k)
        holder["result"] = res
        holder["opt"] = self
        return res
    golden.HeatPumpOptimizer.optimize = opt_wrap
    orig_make = golden.make

    def make_wrap(**kw):
        b = orig_make(**kw)
        holder["built"] = b
        holder["state0"] = copy.deepcopy(b["state"])
        return b
    golden.make = make_wrap
    try:
        payload = golden.capture(name, spec)
    finally:
        tm.ThermalModel.simulate_trajectory_with_dhw = _ORIG_WD
        tm.ThermalModel.simulate_trajectory = _ORIG_SP
        golden.HeatPumpOptimizer.optimize = orig_opt
        golden.make = orig_make
    res = holder["result"]
    room = np.asarray(res.room_temp_trajectory, dtype=float)
    slab = np.asarray(res.slab_temp_trajectory, dtype=float)
    match = None
    # Prefer the coordinated walk (it carries the DHW and wood stores); a later
    # space-only replay can reproduce the same room/slab bits.
    for want in ("with_dhw", "space"):
        for kind, model, a, k, out in reversed(rec.calls):
            if kind != want:
                continue
            r_, s_ = np.asarray(out[0]), np.asarray(out[1])
            if r_.shape == room.shape and np.array_equal(r_, room) and np.array_equal(s_, slab):
                match = dict(kind=kind, model=model, args=a, kwargs=k, out=out)
                break
        if match is not None:
            break
    return dict(name=name, built=holder["built"], state0=holder["state0"], opt=holder["opt"],
                result=res, payload=payload, walk=match)


def replay(walk, space=None, dhw=None, ext=None):
    """Re-run the published walk with a replaced space / DHW / external-heat series.
    Returns a dict store-name -> trajectory array (length n+1)."""
    import dataclasses
    kind, model, a, k = walk["kind"], walk["model"], walk["args"], dict(walk["kwargs"])
    k = {kk: _snap(v) for kk, v in k.items()}
    if a:
        raise RuntimeError("positional args recorded; harness expects keywords")
    if ext is not None:
        k["weather"] = dataclasses.replace(k["weather"], external_heat_kw=ext)
    if kind == "with_dhw":
        if space is not None:
            k["space_power_schedule"] = space
        if dhw is not None:
            k["dhw_power_schedule"] = dhw
        out = _ORIG_WD(model, **k)
        room, slab, upper, lower, dhw_t, buf, wood, _ = out
        d = dict(room=room, slab=slab, upper=upper, lower=lower, dhw=dhw_t, buffer=buf)
        if wood is not None:
            d["wood"] = wood
        return d
    if space is not None:
        k["power_schedule"] = space
    out = _ORIG_SP(model, **k)
    room, slab, upper, lower, buf, _ref, wood, _ = out
    d = dict(room=room, slab=slab, upper=upper, lower=lower, buffer=buf)
    if wood is not None:
        d["wood"] = wood
    return d


def walk_inputs(walk):
    k = walk["kwargs"]
    if walk["kind"] == "with_dhw":
        return np.asarray(k["space_power_schedule"], float), np.asarray(k["dhw_power_schedule"], float)
    return np.asarray(k["power_schedule"], float), None


def tail():
    import resource
    import time
    pc, tc = time.process_time(), time.thread_time()
    print(f"RESULT thread_factor={pc / max(tc, 1e-9):.3f}")
    try:
        print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    except OSError:
        print("RESULT load1=nan")
    sw = 0
    try:
        for line in open("/proc/vmstat"):
            if line.startswith("pswpin"):
                sw = int(line.split()[1])
    except OSError:
        pass
    print(f"RESULT swapins={sw}")
    _ = resource
