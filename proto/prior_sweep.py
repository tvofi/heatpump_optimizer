"""D3-s1-03: the R9-P5 sweep of tests/features.py (96 nights, its magnitudes scaled by the priors as there) with one prior scaled.
Prints nights adopted over 10 % wrong, which is what that check refuses. From the repository root:
  PYTHONPATH=tests/hastub:custom_components:tests python3 <this file> <COP factor> <outdoor factor> [literal]
literal: the injected errors stay at the shipped priors' size."""
import math, os, runpy, sys
fc, fo, lit = float(sys.argv[1]), float(sys.argv[2]), "literal" in sys.argv
sys.argv = sys.argv[:1]
g = runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), "stress_nights.py"), run_name="lib")
S, run = g["S"], g["ns"]["_z1524_run"]
c0, o0 = S.COP_PRIOR_LOG_SD, S.OUTDOOR_BIAS_PRIOR_SD_K
S.COP_PRIOR_LOG_SD, S.OUTDOOR_BIAS_PRIOR_SD_K = c0 * fc, o0 * fo
c, o = 1.96 * (c0 if lit else S.COP_PRIOR_LOG_SD), 1.96 * (o0 if lit else S.OUTDOOR_BIAS_PRIOR_SD_K)
ax = [("true_ua", 1.15), ("true_mass", 1.5), ("true_gains", -.196), ("true_gains", .196), ("true_gains", .4), ("true_gains", .8)] + [(k, m) for k in ("true_slab_mass", "true_slab_transfer") for m in (.5, 2.)] + [
    ("cop_ratio", math.exp(-c)), ("cop_ratio", math.exp(c)), ("outdoor_bias", -o), ("outdoor_bias", o), ("cop_ratio", math.exp(-c)), ("drift", .1)]
adopted, bad = 0, []
for zone in (False, True):
    for name in g["BUILDINGS"]:
        for k, m in ax:
            d, _, _ = run(name, zone, learned=True, **{k: m}); adopted += d.admit
            if d.admit and abs(d.scale / (m if k == "true_ua" else 1.0) - 1) > .10: bad.append((name, zone, k, round(m, 3), round(d.scale, 3)))
print("RESULT cop x", fc, "outdoor x", fo, "literal" if lit else "scaled", "adopted", adopted, "of", 6 * len(ax), "over 10 %:", len(bad), bad)
