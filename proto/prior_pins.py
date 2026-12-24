"""D3-s1-03: the told half-width of the #4564 night in tests/features_model.py, unmetered and metered, at the shipped priors and with
each doubled or halved. From the repository root: PYTHONPATH=tests/hastub:custom_components:tests python3 <this file>"""
import numpy as np
from heatpump_optimizer import sysid as S
from heatpump_optimizer.thermal_model import ThermalParameters
d = ThermalParameters(); ua, cr, pair, g = d.heat_loss_coefficient * d.house_heat_loss_scale, d.room_thermal_mass, (d.slab_thermal_mass, d.slab_heat_transfer), 0.3
pw = np.array([max(ua * 21.0 - g, 0.0)] * 6 + [5.0] * 12 + [0.0] * 12); out = np.zeros(pw.size + 1); dt = np.full(pw.size, 1 / 6)
rm = S._simulate_slab_path(ua, cr, g, pair, 21.0, out[:-1], pw, dt, None); x0 = np.array([np.log(ua), np.log(cr), g])
def hw(metered):
    told = S._told_path_error((rm, out, np.append(pw, 0.0), dt, np.full(rm.size, metered)), pair, None)
    return S._slab_ua_told_halfwidth(x0, told, g, S.SLAB_INTERCEPT_PRIOR_SD_KW)
base = {m: hw(m) for m in (False, True)}
print("RESULT shipped unmetered %.4f metered %.4f" % (base[False], base[True]))
for name in ("COP_PRIOR_LOG_SD", "OUTDOOR_BIAS_PRIOR_SD_K"):
    was = getattr(S, name)
    for k in (2.0, 0.5):
        setattr(S, name, was * k); print("RESULT", name, "x", k, "unmetered %.4f metered %.4f" % tuple(hw(m) / base[m] for m in (False, True))); setattr(S, name, was)
