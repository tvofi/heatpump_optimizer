import subprocess, sys, os, pathlib
WT = "/root/wt"; P = "custom_components/heatpump_optimizer/"
M = [
 ("m4", "room_source.py", "min(4.0, max(1e-3, utc_elapsed_seconds(now, prev.last_at) / 3600.0))", "max(1e-3, utc_elapsed_seconds(now, prev.last_at) / 3600.0)", ["features_inputs"]),
 ("m7", "optimizer.py", "room_step = float(rk[1]) if two_zone else float(rk[0] + rk[1])", "room_step = float(rk[0] + rk[1])", ["features_model"]),
 ("m8", "optimizer.py", "q_demand = _deduct_room_heat(q_raw, room_heat_kw, lower_only=True)", "q_demand = _deduct_room_heat(q_raw, room_heat_kw, lower_only=False)", ["features_model"]),
 ("m12", "coordinator.py", "heat_kw, coord._flow_bias.house_heat_kw, step, *((room_kw,) if room_kw is not None else ())))", "heat_kw, coord._flow_bias.house_heat_kw, step))", ["features_inputs"]),
 ("m13", "coordinator.py", "heat_kw, coord._flow_bias.house_heat_kw, *((None, room_kw) if room_kw is not None else ()),", "heat_kw, coord._flow_bias.house_heat_kw,", ["features_model"]),
 ("m14", "coordinator.py", "    if step is None or interval is None:\n        return None\n    room_kw = room_source.interval_kw(room_source.states_for(coord), (ctx := _ctx_of(coord))._config, ctx._thermal_params)", "    if step is None or interval is None:\n        return None\n    room_kw = (0.0, 0.0)", ["features_inputs"]),
]
only = sys.argv[1:]
env = dict(os.environ, PYTHONPATH="tests/hastub")
for mid, f, old, new, tests in M:
    if only and mid not in only: continue
    p = pathlib.Path(WT, P, f); src = p.read_text()
    n = src.count(old)
    if n != 1: print(f"{mid} MATCH x{n}", flush=True); continue
    p.write_text(src.replace(old, new))
    res = []
    try:
        for t in tests:
            r = subprocess.run(["timeout", "900", "python3", f"tests/{t}.py"], cwd=WT, env=env, capture_output=True, text=True)
            tail = [l for l in (r.stdout + r.stderr).splitlines() if "FAIL" in l or "PASSED" in l][-3:]
            res.append(f"{t} rc={r.returncode} {' | '.join(tail)[:500]}")
    finally:
        p.write_text(src)
    print(f"{mid} {f} x{n}: " + " ;; ".join(res), flush=True)
