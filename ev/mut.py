import subprocess, sys, os, pathlib
WT = pathlib.Path(os.environ["HOME"]) / "wt2"
RS = "custom_components/heatpump_optimizer/room_source.py"
PP = "custom_components/heatpump_optimizer/process_plant.py"
FI = "tests/features_inputs.py"; FS = "tests/features_surface.py"
M = [
 ("coeff-update-del", RS, "            coeff = _clamp(coeff + COEFF_ALPHA * ((mxz - mx * mz) / var - coeff), COEFF_RANGE_KW_PER_K)", "            pass", FI),
 ("coeff-clamp-drop", RS, "            coeff = _clamp(coeff + COEFF_ALPHA * ((mxz - mx * mz) / var - coeff), COEFF_RANGE_KW_PER_K)", "            coeff = coeff + COEFF_ALPHA * ((mxz - mx * mz) / var - coeff)", FI),
 ("coeff-clamp-hi-drop", RS, "COEFF_RANGE_KW_PER_K = (0.005, 2.0)", "COEFF_RANGE_KW_PER_K = (0.005, 1e9)", FI),
 ("coeff-clamp-lo-drop", RS, "COEFF_RANGE_KW_PER_K = (0.005, 2.0)", "COEFF_RANGE_KW_PER_K = (-1e9, 2.0)", FI),
 ("tau-update-del", RS, "    tau = _clamp(tau + TAU_ALPHA * (_clamp(dt_h / math.log(x0 / x1), TAU_RANGE_H) - tau), TAU_RANGE_H)", "    pass", FI),
 ("tau-outer-clamp-drop", RS, "    tau = _clamp(tau + TAU_ALPHA * (_clamp(dt_h / math.log(x0 / x1), TAU_RANGE_H) - tau), TAU_RANGE_H)", "    tau = tau + TAU_ALPHA * (_clamp(dt_h / math.log(x0 / x1), TAU_RANGE_H) - tau)", FI),
 ("tau-inner-clamp-drop", RS, "    tau = _clamp(tau + TAU_ALPHA * (_clamp(dt_h / math.log(x0 / x1), TAU_RANGE_H) - tau), TAU_RANGE_H)", "    tau = _clamp(tau + TAU_ALPHA * (dt_h / math.log(x0 / x1) - tau), TAU_RANGE_H)", FI),
 ("tau-range-hi", RS, "TAU_RANGE_H = (0.25, 48.0)", "TAU_RANGE_H = (0.25, 1e6)", FI),
 ("tau-range-lo", RS, "TAU_RANGE_H = (0.25, 48.0)", "TAU_RANGE_H = (1e-6, 48.0)", FI),
 ("null-coeff-entered-learns", RS, "and not flg and coeff is None,", "and not flg,", FI),
 ("null-tau-entered-learns", RS, "and bool(flg) and decay is None,", "and bool(flg),", FI),
 ("learned-spec-ignored", RS, "    if st is None:\n        return spec\n    coeff", "    if True:\n        return spec\n    coeff", FI),
 ("restore-learned-drop", RS, "        learned = _restore_learned(rec)\n", "        learned = {}\n", FI),
 ("dump-learned-drop", RS, "            **learned,\n        }\n    return out", "        }\n    return out", FI),
 ("zone-weight-guard-off", RS, "or weight < COEFF_MIN_ZONE_WEIGHT:", ":", FI),
 ("one-releasing-guard", RS, "if sum(_is_releasing(st) for _spec, st, _wu, _wl in rows) != 1:", "if sum(_is_releasing(st) for _spec, st, _wu, _wl in rows) < 1:", FI),
 ("min-excess-guard-off", RS, "or st.mean_excess_k < COEFF_MIN_EXCESS_K or", "or", FI),
 ("plant-lower-off", PP, "host=\"lower_zone\" if lower else \"upper_zone\"", "host=\"upper_zone\"", FS),
 ("plant-lower-all-any", PP, "all(spec.zone == \"lower\" for spec in rooms)", "any(spec.zone == \"lower\" for spec in rooms)", FS),
 ("plant-lower-places-off", PP, "and \"lower_zone\" in places and", "and", FS),
]
only = sys.argv[1:]
for name, f, old, new, test in M:
    if only and name not in only: continue
    p = WT / f; src = p.read_text()
    if src.count(old) != 1:
        print(f"MUTANT {name}: ANCHOR-COUNT {src.count(old)}", flush=True); continue
    p.write_text(src.replace(old, new))
    try:
        r = subprocess.run([sys.executable, test], cwd=WT, env={**os.environ, "PYTHONPATH": "tests/hastub"}, capture_output=True, text=True, timeout=900)
        fails = [l for l in (r.stdout + r.stderr).splitlines() if "FAIL" in l or "Error" in l][:3]
        print(f"MUTANT {name}: {'KILLED' if r.returncode else 'SURVIVED'} rc={r.returncode} by {test} | " + " || ".join(x.strip()[:160] for x in fails), flush=True)
    finally:
        p.write_text(src)
