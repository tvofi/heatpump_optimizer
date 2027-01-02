"""Throwaway: the thermostat law in a house without a valve, as part-1-solver.md points 1 to 3 state it, hung on the walk of
R13-SEAM-SPEED + R13-ONE-ENGINE-END. conf: ceil [n,K] or [B,n,K]; split 'share' | 'ua'; uas [K]; band; floor; cop (bool)."""
import math
import numpy as np
from heatpump_optimizer import cop_law
from heatpump_optimizer.zone_groups import sum_circuits
RATIO = 1.0  # zone_physics.EULER_MONOTONE_MAX_RATIO
LOG = {}


def parted3(ceil):
    d = (ceil[1:] != ceil[:-1]).any(axis=2)
    return np.concatenate([[0], np.where(d.any(axis=1), d.argmax(axis=1), d.shape[1])])


def uas(model, conf):
    return np.asarray(conf["uas"], float)


def substeps(model, zones, dt, conf):
    """The design's rule: conductance x greatest water-to-room difference / band / mass, beside what the node loses."""
    if conf.get("n_sub"):
        return conf["n_sub"]
    own = np.where(zones.is_slab, zones.k_slab, 0.0) + zones.conductance.sum(axis=1)
    rate = (uas(model, conf) * (1.0 + (conf["water_max"] - 15.0) / conf["band"] * ~zones.is_slab) + own) / zones.c_node
    n = max(1, math.ceil(float(rate.max()) * dt / RATIO)); LOG["n_sub"] = n
    return n


def openings(ceil, air, shares, floor, band):
    o = np.minimum(np.maximum((ceil - air) / band + 0.5, 0.0), 1.0)
    if floor:
        short = (shares[:, None] * o).sum(0) < floor
        if short.any():
            a, b = np.zeros(air.shape[1]), np.full(air.shape[1], 12.0)
            for _ in range(14):
                m = (a + b) / 2
                ok = (shares[:, None] * np.minimum(np.maximum((ceil + m - air) / band + 0.5, 0.0), 1.0)).sum(0) >= floor
                a, b = np.where(ok, a, m), np.where(ok, m, b)
            o = np.minimum(np.maximum((ceil + np.where(short, b, 0.0) - air) / band + 0.5, 0.0), 1.0)
    return o


def open_span(span, state, plan, books, conf):
    now, buffer, wood = state
    shares, K = plan.circuits.share, plan.n_air
    steps = range(span.first, span.last)
    after = np.empty((len(steps), *now.shape))
    driven = np.empty((plan.n_nodes + len(plan.places), now.shape[1]))
    ceils, band, G = conf["ceil"], conf["band"], np.asarray(conf["uas"], float)
    known, split, cop = plan.pump_heat.known, conf["split"], conf.get("cop", True)
    p = plan.p; Gt, Gs = G.sum(), G[:, None]
    wmax, held = conf["water_max"], plan.limits is not None and np.isfinite(plan.limits.ceiling_c)
    ref = p.cop_flow_reference_temp
    watch = conf.get("watch")
    for at, i in enumerate(steps):
        c = ceils[i][:, None] if ceils.ndim == 2 else ceils[span.rows, i].T
        pump = known[i][span.rows]
        law = cop_law.carnot_law(p.cop_reference_temp, plan.sky.outdoor[i], ref) if cop else None
        refused = 0.0
        for _ in range(plan.n_sub):
            driven[:plan.n_nodes] = now
            node = driven[plan.places]
            o = openings(c, now[:K], shares, conf.get("floor", 0.0), band)
            g = Gs * o; tot = sum_circuits(g); safe = np.maximum(tot, 1e-9); gn = sum_circuits(g * node)
            heat = pump + plan.sky.ext[i]
            all_open = (heat + sum_circuits(Gs * node)) / Gt
            if law is not None:
                up = (heat + gn) / safe
                hot = np.minimum(up, wmax)
                f = lambda w: np.where(w > ref, law(w), 1.0)
                heat = pump * np.where(hot > all_open, f(hot) / f(all_open), 1.0) + plan.sky.ext[i]
            room = np.maximum(tot * wmax - gn, 0.0)
            took = np.minimum(heat, room) if held else heat * (tot > 1e-9)
            if split == "share":
                w = shares[:, None] * o
                q = w / np.maximum(sum_circuits(w), 1e-12) * took
            else:
                q = g * ((took + gn) / safe - node) * (tot > 1e-9)
            refused = refused + heat - took
            if watch is not None:
                watch.append((i, o[:, 0].copy(), float(((took + gn) / safe)[0]), float(all_open[0]), float(heat[0]), float((heat - took)[0])))
            driven[plan.n_nodes:] = q
            now = np.einsum("kj,jb->kb", plan.laws[i], driven) + plan.rise[i]
        after[at] = now
        books[0][at] = refused
    return (now, buffer, wood), (after, None, None)
