import json, os, re
H = os.environ["HOME"]; O = H + "/rerun-D2-4"; W = H + "/work/"
rows = {r["id"]: r for n in (1, 2) for r in json.load(open(W + f"rows{n}.json"))}
retake = {r["id"]: r for r in json.load(open(W + "rows3.json"))}
json.dump([rows[k] for k in sorted(rows)] + [dict(r, id=r["id"] + " (re-take)") for r in retake.values()], open(O + "/rows.json", "w"), indent=1)
open(O + "/rows.md", "w").write("\n".join(open(W + f"rows{n}.md").read() for n in (1, 2, 3)))
inp = {f["id"]: f for f in json.load(open(O + "/INPUT.json"))}
def raw(t, name):
    return [l.split("=", 1)[1].split()[0] for l in open(W + "raw/" + t + ".log") if re.match("RESULT " + name + "=", l)]
cts = ("external_station", "internal_coil", "tank_in_tank")
due = [raw(a, c + "_scenB_due_replayed")[0] for a in ("75-run", "75-pert") for c in cts]
adm = [raw(a, c + "_scenC2_frozen_open_admitted_kwh")[0] for a in ("76-run", "76-pert") for c in cts]
flag = "The --perturb flag also changes more than the stated change (read from the harness source): "
spec = {  # id: tolerance, leave-one-out, note
 "01": ("+-0.5", "max with one cell dropped stays 23.26 (gain 0.98 gives it in plain, frequency and on_off); with every gain-0.98 cell dropped 14.21; harness mean 11.67, drop-best mean 8.78 (from per-arm scales)", "Value = largest max of the three power.* amplification lines. Null: heat plant 1.00. Under --gain1 the harness still divides by the arm's original ln(gain). Re-take: thread_factor 1.086, same numbers (first run 1.064)."),
 "02": ("exact", "2.50 at 0.5 C step (harness drop-best of 6 cells); 4.74 at 1 C step", "Value = mean at 0.5 C step. At 1 C step 5.61. Perturbed 0.98 at 0.5 C step. Null: step 0 gives 1.00. Re-take: thread_factor 1.152, same numbers (first run 1.157); the harness runs a 3-process pool."),
 "03": ("exact", "single scale, no aggregate", "Value = moved.outlet.published_scale_at_reload. Null: control.honest_probe.scale 1.003."),
 "04": ("+-0.01", "0.241 (lowest remaining cell once the 0.239 cell is dropped); cells_narrowed 6/24", "Value = censored.min_top_ratio. Null: uncensored.top_ratio 1.0. Perturbed with --tol 0.6."),
 "05": ("exact", "0 (the one violation dropped; arithmetic)", "Perturbed with --guard."),
 "71": ("+-0.5 pct", "single cell, no aggregate", "Null: slab_clean_ua_err_pct 0.00. " + flag + "slab drift half-width, reading-noise attenuation, power_bias and out_bias together; one run shared with D2-s4-72."),
 "72": ("+-0.001", "single ratio, no aggregate", "Null: quant_attenuation_clean 0.262500. " + flag + "same shared run as D2-s4-71."),
 "73": ("+-0.5 pct", "single cell, no aggregate", "Value = aperture_const_clean_n30_err_pct. Null: aperture_white_ua100_cop100_scale 0.9657. " + flag + "also substitutes true residuals in the joint and aperture-cross arms."),
 "74": ("exact", "single count for the return sensor, no aggregate", "Value = flow return swapped_count 0; perturbed 6 (supply 6, flow meter 6, power 7, thermal 6, solar 2)."),
 "75": ("exact", "dropping one of the 3 tank types leaves the same per-type value", "Per type (run then perturbed, external_station, internal_coil, tank_in_tank): " + ", ".join(due) + ". " + flag + "scenarios C and C2 change in the same run; run shared with D2-s4-76."),
 "76": ("+-0.001 kWh", "dropping one of the 3 tank types leaves the same per-type value", "Per type (run then perturbed, external_station, internal_coil, tank_in_tank): " + ", ".join(adm) + ". Run shared with D2-s4-75."),
 "77": ("exact", "single basis string, no aggregate", "By hand: the value is a string; metered (rank 1) to commanded (rank 0) is the stated downward move."),
 "78": ("exact", "2 (one of the 3 violations dropped; arithmetic)", flag + "tl_hi_cop is called with 1.2 instead of 100.0."),
 "79": ("exact", "single flag, no aggregate", flag + "p_min 1.6 becomes 0.8 and the ceiling deviant 3.8 becomes 2.4."),
}
out = []
for fid in sorted(rows):
    k = fid.split("-")[-1]; f = inp[fid]; r = retake.get(fid, rows[fid]); tol, loo, note = spec[k]
    ev = str(f["evidence"]["value"]).split()[0]; got = r["got"]
    if k == "77": ok = got == ev.strip('"'); exp = ev.strip('"'); pv = r["perturbed"]; g = got
    else:
        exp = float(ev); g = float(got); pv = float(r["perturbed"])
        t = 0 if tol == "exact" else float(tol.split()[0].lstrip("+-"))
        ok = abs(g - exp) <= t + 1e-9
    has_null = "null" in f["judge_batch"]; nv = r.get("null_value")
    if has_null:
        stated = f["null_control"]["value"]; holds = "holds" if abs(float(nv) - float(stated)) <= 0.001 else "fails"; nv = float(nv)
    else: holds, nv = "not stated", "finding states no null control"
    tf = r.get("thread_factor")
    out.append({"id": fid, "reproduced": "yes" if ok else "no", "expected": exp, "got": g, "tolerance": tol,
        "perturbation": "moved" if k == "77" and pv == "commanded" else r["perturbation"], "perturbed": pv,
        "null": holds, "null_value": nv, "leave_one_out": loo, "load1": float(r["load1"]),
        "thread_factor": float(tf) if tf else "harness prints none", "how": "hand" if k == "77" else "batch",
        "command": " ;; ".join(f"{a}: {f['judge_batch'][a]}" for a in ("run", "perturb", "null") if a in f["judge_batch"]).replace(H, "$HOME"),
        "note": note + " judge_batch flagged 'tree unchecked' (tree is not a git worktree)."})
json.dump({"unit": "rerun-D2-4", "rows": out}, open(O + "/REPORT.json", "w"), indent=1)
for x in out: print(x["id"], x["reproduced"], x["got"], x["perturbation"], x["perturbed"], x["null"])
