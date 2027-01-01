import json, os
H = os.path.expanduser("~")
F = json.load(open(H + "/FINDINGS.json"))
W = H + "/rerun-D0-1/pick.py"
PY = H + "/venv-ci/bin/python3"
D = "dev/audit/rounds/round13/D0/"
env = "PYTHONPATH=tests/hastub "
def pick(new, unit, old, cmd, pre=""):
    return f"{env}{pre}{PY} {W} {new} {unit} '{old}' {PY} {cmd}"
c1 = "winter_extreme/winter_mild/single-zone/dhw/plain/24h"; f1 = "flat/winter_mild/single-zone/dhw/plain/24h"
c2 = "winter_narrow/winter_cold/two-zone/dhw/valve-storage/24h"; f2 = "flat/winter_cold/two-zone/dhw/valve-storage/24h"
h1 = D + "s1/dhw_dp.py --out $(mktemp -d) --cells "; h2 = D + "s1/race.py --out $(mktemp -d) --cells "
t = D + "s1-twin/"
k1, k2, k3, k4 = (t + n + ".py" for n in ("f1_dhw_twozone_continuation", "f2_resolved_candidates_cap", "f3_unclipped_pin_start_ranking", "f4_peak_tariff_hinge"))
J = {
 "D0-s1-01": dict(run=pick("gain", "SEK", f"dhw_gain[{c1}]", h1 + f"{c1},{f1}"), perturb=pick("gain", "SEK", f"dhw_gain[{c1}]", h1 + f"{c1},{f1} --floor-power 0.17"), null=pick("gain", "SEK", f"dhw_gain[{f1}]", h1 + f1), metric="gain", tolerance="±0.01"),
 "D0-s1-02": dict(run=pick("gap", "score", f"starts_gap[{c2}]", h2 + f"{c2},{f2}"), perturb=pick("gap", "score", f"starts_gap[{c2}]", h2 + f"{c2},{f2} --drop-seeds"), null=pick("gap", "score", f"starts_gap[{f2}]", h2 + f2), metric="gap", tolerance="±0.01"),
 "D0-s1-71": dict(run=f"{env}{PY} {k1}", perturb=f"{env}DESCEND_WITH_CONT=0 {PY} {k1}", null=pick("max_gap_non_flat", "SEK", "mean_gap_flat_null", k1), metric="max_gap_non_flat", tolerance="+/-0.15"),
 "D0-s1-72": dict(run=f"{env}{PY} {k2}", perturb=f"{env}RESOLVED_CAP_PERTURB=2 {PY} {k2}", null=pick("max_gap_non_flat", "SEK", "mean_gap_flat_null", k2), metric="max_gap_non_flat", tolerance="+/-0.15"),
 "D0-s1-73": dict(run=f"{env}{PY} {k3}", null=pick("max_score_distortion_abs", "SEK", "null_no_pins_distort", k3), metric="max_score_distortion_abs", tolerance="exact"),
 "D0-s1-74": dict(run=f"{env}{PY} {k4}", perturb=f"{env}PEAK_HINGE_PERTURB=0 {PY} {k4}", null=pick("max_gap_non_flat", "SEK", "mean_gap_flat_null", k4), metric="max_gap_non_flat", tolerance="+/-0.20"),
}
for x in F:
    x["judge_batch"] = J[x["id"]]
json.dump(F, open(H + "/rerun-D0-1/INPUT.json", "w"), indent=1)
