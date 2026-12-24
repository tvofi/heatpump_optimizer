#!/usr/bin/env python3
"""Judge, round 12 D2.M5 catch-up: are D2-s3-81, D2-s3-82 and closed #4668 one defect or three?

Drives the finder's m5_joint_gains.run (live coordinator learner) under in-memory edits of production.
METRIC shape: mean shape_ratio over the finder's six shaped cells (D2-s3-81's number).
METRIC noise: mean scale_err over the finder's five w0.1 cells (D2-s3-82's number); gains: mean dark gain, true 0.3 kW.
Arms:
  none     production
  hourly   the joint fold, plus this interval's remaining residual folded into its own hour at HOUSE_LOSS_ALPHA
           (the repair D2-s3-81 proposes): shape must go up; noise must stay if the two are distinct
  unclip   _internal_gains_ceiling = inf (#4668's clip removed): noise must stay if D2-s3-82 is not #4668
  legacy   JOINT_GAINS_MIN_SAMPLES = inf
  cleandt  true dT in the moments (D2-s3-82's own perturbation)
Null: flat 0.6 kW with no noise (level and scale stay right under `hourly`).
Command (repository root, finder harness laid over the tree):
  PYTHONPATH=tests/hastub:custom_components:tests python3 <this file> <arm>
Seeded, tolerance 0.02.  Baseline c9e0387c, also run at main f9d635d9.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import math, sys, time
sys.path.insert(0, "dev/audit/rounds/round12/D2/s3-catchup")
import numpy as np
import m5_joint_gains as mj
fl = mj.fl
arm = sys.argv[1]
real = fl.fold_joint_heat_loss_and_gains


def hourly(m, scale, prof, p, t0, resid, dT, dt_h):
    out = real(m, scale, prof, p, t0, resid, dT, dt_h)
    if out is None or out[1] is None:
        return out
    sc, new = out; new = list(new); h = t0.hour
    u, c = fl.house_loss_terms(p)
    g = prof[h] if prof is not None else float(p.internal_gains)
    z = resid * c / dt_h - u * scale * dT + g
    new[h] = float(np.clip(new[h] + fl.HOUSE_LOSS_ALPHA * (z + u * sc * dT - new[h]), 0, fl._internal_gains_ceiling(p)))
    return sc, new


if arm == "hourly": fl.fold_joint_heat_loss_and_gains = hourly
elif arm == "unclip": fl._internal_gains_ceiling = lambda p: math.inf
elif arm == "legacy": fl.JOINT_GAINS_MIN_SAMPLES = math.inf
elif arm not in ("none", "cleandt"): sys.exit("arm?")
tp, tt = time.process_time(), time.thread_time()
pk = lambda e, n: [e if h in mj.EVE else n for h in range(24)]
cells = [(pk(.8, .2), 1.0, {}), (pk(.8, .2), 1.0, dict(seed=2)), (pk(.6, .2), 1.0, dict(seed=3)),
         (pk(.8, .2), 1.2, dict(seed=4)), (pk(.7, .3), .85, dict(seed=5)), (pk(.8, .2), 1.0, dict(seed=6, synoptic=3.0))]


def line(name, v, extra=""):
    v = sorted(v); print(f"RESULT {name}={np.mean(v):+.4f} min={v[0]:+.4f} max={v[-1]:+.4f} drop_top={np.mean(v[:-1]):+.4f} cells={len(v)} {extra}", flush=True)


r, se = [], []
for g, s, kw in cells:
    _, prof, scale, _ = mj.run(g, s, 42, **kw); r.append(mj.shape(prof) / mj.shape(g)); se.append(scale / s - 1)
line(f"{arm}_shape", r); line(f"{arm}_shaped_scale_err", se)
b, gs = [], []
for sy, sd in ((3.0, 11), (3.0, 12), (5.0, 13), (5.0, 14), (7.0, 15)):
    _, prof, scale, _ = mj.run(pk(.3, .3), 1.0, 42, sigma=.1, synoptic=sy, seed=sd, clean_dt=arm == "cleandt")
    b.append(scale - 1); gs.append(float(np.mean([prof[h] for h in mj.DARK])))
line(f"{arm}_noise", b, f"gains={np.mean(gs):.4f}")
_, prof, scale, _ = mj.run(pk(.6, .6), 1.0, 42, seed=2)
print(f"NULL {arm} flat0.6 gain={np.mean([prof[h] for h in mj.DARK]):.4f} spread={max(prof) - min(prof):.4f} scale_err={scale - 1:+.4f}")
print(f"RESULT thread_factor={(time.process_time()-tp)/max(time.thread_time()-tt,1e-9):.4f}\nRESULT load1={os.getloadavg()[0]:.2f}\nRESULT swapins={open('/proc/vmstat').read().split('pswpin ')[1].split()[0]}")
