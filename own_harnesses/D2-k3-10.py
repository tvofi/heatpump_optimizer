"""Own harness, D2-k3-10 (lens 2). From repo root:
OMP_NUM_THREADS=1 PYTHONPATH=tests/hastub:custom_components:tests python3 SCR/own/D2-k3-10.py [--perturb] [--nodrift]
Own protocol (differs from the finder's): outdoor -3 C, 5-min cadence, settle 1 h at hold, step 2 h at
hold+2.5 kW, relax 2 h at 0; plants UA scale {0.9,1.1} x room capacity {0.8,1.2}; true free heat 0.3 kW = prior.
Truth rolled with the production model class (sysid._candidate_model + sysid._valve_drive). Sensor = truth +
N(0, 0.003 C) + ramp r*t, r in {-0.02,-0.01,+0.01,+0.02} C/h (r=0 with --nodrift), 12 seeds each.
Fit: production SystemIdentification.identify_slab; gate: production adoption_decision.
Metric: among ADMITTED fits, count |ln(UA_fit/UA_true)| > slab_ua_adoption_halfwidth(result) ("miscovered"),
and > ln 1.10; plus the median published hw of miscovered vs covered fits.
--perturb: UA_ADOPTION_HALFWIDTH_BAR ln1.10 -> ln1.30 (the finder's perturbation).
"""
import os, sys
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(v, "1")
from datetime import datetime, timedelta, timezone
from unittest import mock
import numpy as np
import harness  # noqa
from heatpump_optimizer import sysid
from heatpump_optimizer.thermal_model import ThermalParameters
P = ThermalParameters()
UA0 = P.heat_loss_coefficient * P.house_heat_loss_scale; CR0 = P.room_thermal_mass
CS, KS = P.slab_thermal_mass, P.slab_heat_transfer
OUT = -3.0; CAD = 5 / 60; T0 = datetime(2026, 2, 3, 23, 0, tzinfo=timezone.utc)
DRIFTS = [0.0] if "--nodrift" in sys.argv else [-0.02, -0.01, 0.01, 0.02]

def plant(us, cm):
    ua, cr = UA0 * us, CR0 * cm
    m = sysid._candidate_model(ua, cr, 0.3, CS, KS, None)
    st = sysid._held_state(m, 21.0, OUT)
    hold = max(ua * (21.0 - OUT) - 0.3, 0.0)
    rows, t = [], 0.0
    sub = int(np.ceil(CAD / sysid.SYSID_ROLLOUT_STEP_HOURS - 1e-9))
    for ph, q, n in ((sysid.PHASE_SETTLING, hold, 12), (sysid.PHASE_STEP, hold + 2.5, 24), (sysid.PHASE_RELAX, 0.0, 24)):
        for _ in range(n):
            rows.append((t, st.room_temperature, q, ph))
            for _ in range(sub):
                st = sysid._valve_drive(m, st, q, OUT, CAD / sub)
            t += CAD
    rows.append((t, st.room_temperature, 0.0, sysid.PHASE_RELAX))
    return rows, ua

def main():
    ctx = mock.patch.object(sysid, "UA_ADOPTION_HALFWIDTH_BAR", float(np.log(1.30))) if "--perturb" in sys.argv else mock.MagicMock()
    with ctx:
        n = adm = mis = bar = 0; hw_mis, hw_cov, worst = [], [], 0.0
        for us in (0.9, 1.1):
            for cm in (0.8, 1.2):
                rows, ua = plant(us, cm)
                for r in DRIFTS:
                    for seed in range(12):
                        rng = np.random.default_rng(7919 * seed + int(1000 * r) + int(100 * us) + int(10 * cm))
                        si = sysid.SystemIdentification(sysid.SysIdConfig())
                        si._slab_pair = (CS, KS); si._slab_prior = (UA0, CR0); si.config.gains_prior_kw = 0.3
                        for t, room, q, ph in rows:
                            si.samples.append(sysid.SysIdSample(T0 + timedelta(hours=t), float(room + rng.normal(0, 0.003) + r * t), OUT, q, ph))
                        res = si.identify_slab(); n += 1
                        d = sysid.adoption_decision(res, P)
                        if not d.admit:
                            continue
                        adm += 1
                        b = abs(float(np.log(res.heat_loss_kw_per_c / ua)))
                        hw = sysid.slab_ua_adoption_halfwidth(res.ua_profile_halfwidth, res.ua_prior_halfwidth, res.ua_told_halfwidth, res.ua_noise_halfwidth)
                        worst = max(worst, b)
                        if b > hw:
                            mis += 1; hw_mis.append(hw)
                        else:
                            hw_cov.append(hw)
                        bar += b > np.log(1.10)
        print(f"RESULT drifts={DRIFTS} perturb={'--perturb' in sys.argv}")
        print(f"RESULT own_fits={n} admitted={adm} miscovered={mis} outside_bar={bar} worst_abs_bias={np.expm1(worst)*100:.2f}pct")
        print(f"RESULT own_median_hw_miscovered={np.median(hw_mis) if hw_mis else float('nan'):.4f} median_hw_covered={np.median(hw_cov) if hw_cov else float('nan'):.4f}")
        print(f"RESULT load1={os.getloadavg()[0]:.2f}")
main()
