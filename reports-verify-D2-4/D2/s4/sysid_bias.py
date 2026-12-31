"""D2.M5 sysid-bias: UA bias of the production two-state fit and of the fits its adoption gate admits.

Metric: 100*(fitted UA/true UA - 1) per simulated experiment, over all completed fits and over the
        fits adoption_decision admits; violation = admitted fit with |bias| > 10 % (the gate's own bar).
Command: PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D2/s4/sysid_bias.py
Expected: seeded, exact counts. Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; Linux x86-64, 4 cpu.
Hooks: sysid.SystemIdentification.identify_slab, sysid.adoption_decision, seed_from_plant.
Perturbation: --bar 10 multiplies UA_ADOPTION_HALFWIDTH_BAR; admitted count must rise.
The truth is integrated here (matrix exponential of the two-state house), not by production code.
"""
import _pin
from _pin import result, close
import sys, itertools
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from datetime import datetime, timedelta, timezone
import numpy as np
from scipy.linalg import expm
from heatpump_optimizer import sysid, thermal_model as tm

BAR = float(sys.argv[sys.argv.index("--bar") + 1]) if "--bar" in sys.argv else 1.0
SEEDS = 2
HOUSES = {"light": (0.12, 3.0, 5.0, 0.6), "mid": (0.18, 6.0, 8.0, 1.0), "leaky": (0.30, 6.0, 8.0, 1.0),
          "heavy": (0.15, 12.0, 15.0, 1.5), "tight": (0.08, 8.0, 10.0, 1.0)}
NOISE = ("none", "white", "quantised_0.1C", "drifting")
OFFS = (0.7, 1.0, 1.4)            # declared UA / true UA
GERR = (0.0, 0.1)                 # true gains less the told prior, kW

def params(ua, cr, cs, ks, g):
    p = tm.ThermalParameters()
    return replace(p, heat_loss_coefficient=ua, room_thermal_mass=cr, slab_thermal_mass=cs,
                   slab_heat_transfer=ks, internal_gains=g)

def cell(a):
    house, noise, off, gerr, seed = a
    ua, cr, cs, ks = HOUSES[house]
    rng = np.random.default_rng([seed, NOISE.index(noise), int(off * 10), int(gerr * 100)])
    prior = 0.3; g = prior + gerr; tout = 0.0; dt = 1 / 6
    p = params(ua * off, cr, cs, ks, prior)
    s = sysid.SystemIdentification(sysid.SysIdConfig(gains_prior_kw=prior))
    why = s.seed_from_plant(sysid.KIND_FIT, p)
    if why is not None:
        return a, None, False, "seed: " + str(why)[:60]
    q0 = max(ua * 21.0 - g, 0.0)
    A = np.array([[-(ks + ua) / cr, ks / cr], [ks / cs, -ks / cs]])
    def adv(x, q, h):
        M = np.zeros((3, 3)); M[:2, :2] = A; M[:2, 2] = [(g + ua * tout) / cr, q / cs]
        return (expm(M * h) @ np.append(x, 1.0))[:2]
    def run(dq):
        x = np.array([21.0, 21.0 + q0 / ks]); out = []
        for i in range(int(round(5 / dt)) + 1):
            h = i * dt
            ph, q = (sysid.PHASE_SETTLING, q0) if h < 1 - 1e-9 else (sysid.PHASE_STEP, q0 + dq) if h < 3 - 1e-9 else (sysid.PHASE_RELAX, 0.0)
            out.append((h, x[0], q, ph)); x = adv(x, q, dt)
        return out
    peak = max(r[1] for r in run(1.0)) - 21.0
    dq = min(0.65 / max(peak, 1e-3), 8.0)
    t0 = datetime(2026, 1, 10, 23, tzinfo=timezone.utc); samples = []
    ph0 = rng.uniform(0, 0.1); sgn = rng.choice([-1, 1])
    for h, r, q, ph in run(dq):
        if noise == "white": r += rng.normal(0, 0.03)
        elif noise == "quantised_0.1C": r = round((r + ph0) * 10) / 10
        elif noise == "drifting": r += sgn * 0.02 * h
        samples.append(sysid.SysIdSample(t0 + timedelta(hours=h), r, tout, q, ph))
    s.samples = samples
    res = s.identify_slab()
    if not res.completed:
        return a, None, False, res.reason[:60]
    d = sysid.adoption_decision(res, p)
    return a, 100 * (res.heat_loss_kw_per_c / ua - 1), d.admit, d.reason[:40]

def init(b):
    sysid.UA_ADOPTION_HALFWIDTH_BAR *= b

if __name__ == "__main__":
    grid = [c for c in itertools.product(HOUSES, NOISE, OFFS, GERR, range(SEEDS)) if c[1] != "none" or c[4] == 0]
    with ProcessPoolExecutor(3, initializer=init, initargs=(BAR,)) as ex:
        rows = list(ex.map(cell, grid, chunksize=4))
    for n in NOISE:
        rs = [r for r in rows if r[0][1] == n]
        b = np.array([r[1] for r in rs if r[1] is not None]); ad = [(r[0], r[1]) for r in rs if r[2]]
        result(f"{n}.runs", len(rs)); result(f"{n}.completed", len(b))
        if len(b): result(f"{n}.bias_p5_p50_p95", "/".join(f"{v:.1f}" for v in np.percentile(b, [5, 50, 95])), "%")
        result(f"{n}.admitted", len(ad))
        if ad: result(f"{n}.admitted_abs_bias_max", round(max(abs(x[1]) for x in ad), 2), "%")
        result(f"{n}.admitted_over_10pct", sum(abs(x[1]) > 10 for x in ad))
        for x in sorted(ad, key=lambda x: -abs(x[1]))[:4]: print("  worst admitted", x)
        why = {}
        for r in rs:
            if not r[2]: why[r[3]] = why.get(r[3], 0) + 1
        print("  refusals", sorted(why.items(), key=lambda k: -k[1])[:6])
    close()
