import subprocess, sys, os, pathlib
WT = "/root/wt"; P = "custom_components/heatpump_optimizer/"
M = [
 ("m1", "room_source.py", "rem = [st.stored_kwh * FORECAST_ENERGY_FRACTION]", "rem = [st.stored_kwh]", ["features_inputs"]),
 ("m2", "room_source.py", "cap_h = min(3.0 * tau, FORECAST_HORIZON_CAP_HOURS)", "cap_h = 3.0 * tau", ["features_inputs"]),
 ("m3", "room_source.py", "upper = sum(st.mean_kw * wu for", "upper = sum(st.mean_kw for", ["features_inputs"]),
 ("m4", "room_source.py", "min(4.0, max(1e-3, utc_elapsed_seconds(now, prev.last_at) / 3600.0))", "max(1e-3, utc_elapsed_seconds(now, prev.last_at) / 3600.0)", ["features_inputs"]),
 ("m5", "boost.py", "if utc_elapsed_seconds(now, prev) < 3600.0:", "if utc_elapsed_seconds(now, prev) < 0.0:", ["features_inputs"]),
 ("m6", "learning_freeze.py", "lambda f, e: f.room_source_releasing and e.room_heat == ROOM_HEAT_UNSEEN),", "lambda f, e: False),", ["features_inputs", "features_model"]),
 ("m7", "optimizer.py", "room_step = float(rk[1]) if two_zone else float(rk[0] + rk[1])", "room_step = float(rk[0] + rk[1])", ["features_model"]),
 ("m8", "optimizer.py", "q_demand = _deduct_room_heat(q_raw, room_heat_kw, lower_only=True)", "q_demand = _deduct_room_heat(q_raw, room_heat_kw, lower_only=False)", ["features_model"]),
 ("m9", "optimizer.py", "demand = max(0.0, demand - room_mean)", "demand = demand", ["features_model"]),
 ("m10", "learning_freeze.py", "lambda f, e: f.room_source_unknown and e.room_heat != ROOM_HEAT_EXCLUDED),", "lambda f, e: False),", ["features_inputs", "features_model"]),
 ("m11", "room_source.py", "return out if bool(np.any(out > 0.0)) else None", "return out", ["features_inputs"]),
]
only = sys.argv[1:]
OVR = os.environ.get("TESTS")
env = dict(os.environ, PYTHONPATH="tests/hastub")
for mid, f, old, new, tests in M:
    if only and mid not in only: continue
    p = pathlib.Path(WT, P, f); src = p.read_text()
    n = src.count(old)
    if n == 0: print(f"{mid} NOMATCH", flush=True); continue
    p.write_text(src.replace(old, new))
    res = []
    try:
        for t in (OVR.split(",") if OVR else tests):
            r = subprocess.run(["timeout", "600", "python3", f"tests/{t}.py"], cwd=WT, env=env, capture_output=True, text=True)
            tail = [l for l in (r.stdout + r.stderr).splitlines() if "FAIL" in l or "PASSED" in l][-3:]
            res.append(f"{t} rc={r.returncode} {' | '.join(tail)[:400]}")
    finally:
        p.write_text(src)
    print(f"{mid} {f} x{n}: " + " ;; ".join(res), flush=True)
