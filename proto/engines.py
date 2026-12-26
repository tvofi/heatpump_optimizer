"""Prototype of one engine, as an arm on an unchanged tree: a house that stores no zone groups runs on the list legacy_zone_groups makes.

Arms: `today` the explicit one- and two-zone steps; `one` the released zone engine (backward Euler) over that list; `exact` the same engine with
the air and slab step solved exactly for inputs held over the step (matrix exponential) in place of backward Euler.
`fine()` is the reference plant: today's own equations at 30 s, so no arm's time step is the judge.
"""
import dataclasses
import numpy as np
from heatpump_optimizer import thermal_model as TM, zone_physics as ZP
from heatpump_optimizer.zone_groups import legacy_zone_groups

BUILD, STEP = ZP.build_step_operators, ZP.step_air_slab


@dataclasses.dataclass(frozen=True)
class Exact:
    phi: np.ndarray    # [n, 2K, 2K]
    gain: np.ndarray   # [n, 2K, 2K]
    u_eff: np.ndarray
    is_slab: np.ndarray


def build_exact(zones, u_eff, dt):
    k = len(zones.c_air)
    c = np.concatenate([zones.c_air, np.where(zones.is_slab, zones.c_slab, 1.0)])
    g = np.zeros((len(u_eff), 2 * k, 2 * k))
    i = np.arange(k)
    g[:, :k, :k] = -zones.conductance
    g[:, i, i] += u_eff + zones.conductance.sum(axis=1) + zones.k_slab
    g[:, i, i + k] = g[:, i + k, i] = -zones.k_slab
    g[:, i + k, i + k] = zones.k_slab
    r = 1.0 / np.sqrt(c)
    w, v = np.linalg.eigh(g * r[:, None] * r)
    e = np.exp(-w * dt)
    held = np.where(np.abs(w * dt) < 1e-9, dt, -np.expm1(-w * dt) / np.where(w == 0.0, 1.0, w))
    left, right = v * r[:, None], np.swapaxes(v, 1, 2)
    return Exact(np.einsum("nij,nj,njk->nik", left, e, right * (1.0 / r)), np.einsum("nij,nj,njk->nik", left, held, right * r), u_eff, zones.is_slab)


def step_exact(ops, i, air, slab, emitter_kw, free_kw, outdoor):
    k = air.shape[1]
    q = np.concatenate([np.where(ops.is_slab, 0.0, emitter_kw) + free_kw + ops.u_eff[i] * outdoor, np.where(ops.is_slab, emitter_kw, 0.0)], axis=1)
    x = np.einsum("kj,bj->bk", ops.phi[i], np.concatenate([air, slab], axis=1)) + np.einsum("kj,bj->bk", ops.gain[i], q)
    return x[:, :k], x[:, k:]


def arm(params, name):
    ZP.build_step_operators, ZP.step_air_slab = (build_exact, step_exact) if name == "exact" else (BUILD, STEP)
    if name == "today":
        return params
    p = dataclasses.replace(params)
    p.zone_groups = legacy_zone_groups(p)
    p.zone_loss_ratios = (1.0,) * len(p.zone_groups)
    return p


class Fine(TM.ThermalModel):
    """Today's equations with every step cut in M: the reference both plans are judged in."""
    M = 30

    def _cut(self, n, weather, kw):
        def rep(x):
            return None if x is None else np.repeat(np.asarray(x)[:n], self.M, axis=0)
        w = dataclasses.replace(weather, **{f.name: rep(getattr(weather, f.name)) for f in dataclasses.fields(weather)
                                            if isinstance(getattr(weather, f.name), (np.ndarray, list, tuple))})
        kw = {**kw, "dt_hours": kw.get("dt_hours", 0.25) / self.M}
        for key in ("valve_targets", "step_hours"):
            if kw.get(key) is not None:
                kw[key] = rep(kw[key])
        return w, kw

    def simulate_trajectory_batch(self, initial_state, power_matrix, weather, **kw):
        a = np.asarray(power_matrix, dtype=float)
        n = a.shape[1]
        w, kw = self._cut(n, weather, kw)
        out = super().simulate_trajectory_batch(initial_state, np.repeat(a, self.M, axis=1), w, **kw)
        return {k: None if v is None else v[:, ::self.M] if v.shape[-1] == n * self.M + 1 else v.reshape(len(a), n, self.M).mean(axis=2) for k, v in out.items()}

    def simulate_trajectory(self, initial_state, power_schedule, weather, **kw):
        r = self.simulate_trajectory_batch(initial_state, np.asarray(power_schedule, dtype=float)[None], weather, **kw)
        return tuple(None if r[k] is None else r[k][0] for k in ("room", "slab", "upper", "lower", "buffer", "refused", "wood", "source"))
