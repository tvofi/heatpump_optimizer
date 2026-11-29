import subprocess, sys, pathlib
S = sys.argv[1]
P = "custom_components/heatpump_optimizer/"
M = [
 ("M1 _hold_sweep never forgets", P+"pump_arbiter.py", "    if _experiment_kind(inp) != KIND_SWEEP:\n        held.sweep_floor_c = None\n    elif", "    if _experiment_kind(inp) != KIND_SWEEP:\n        pass\n    elif"),
 ("M2 _map_inputs ignores held sweep floor", P+"pump_arbiter.py", "for c in (live, anchor)) if sweep_floor_c is None else sweep_floor_c", "for c in (live, anchor))"),
 ("M3 sweep button arms no sweep", P+"button.py", "    _sweep = True\n", "    _sweep = False\n"),
 ("M4 _sweep_tank_cold never", P+"pump_arbiter.py", "    if _sweep_tank_cold(inp):\n        return \"dhw\"", "    if False:\n        return \"dhw\""),
 ("M5 [CE]2 probe-before-fit dropped", P+"sysid.py", "    if probe is not None and waits is None and probe.learned_max_kw(now_s) is None:\n        return KIND_PROBE", "    if False:\n        return KIND_PROBE"),
 ("M6 sweep min levels guard off", P+"sysid.py", "    if len(sweep) < SWEEP_MIN_LEVELS:\n        return None", "    if False:\n        return None"),
 ("M7 ceiling source always probe", P+"draw_range.py", "SOURCE_SWEEP if sweep else SOURCE_PROBE", "SOURCE_PROBE"),
 ("M8 idle reading not sweep-excluded", P+"draw_range.py", "    if not sweep and is_idle_reading(", "    if is_idle_reading("),
 ("M9 ceiling_frozen guard off", P+"draw_range.py", "        if not ceiling_frozen:\n            draw.observe_ceiling", "        if True:\n            draw.observe_ceiling"),
]
B1 = "# --- R10-DRAW-MAP-EVIDENCE part B (design"; B2 = 'R.section("Room history and the identifiability report")'
for name, f, old, new in M:
    p = pathlib.Path(f); src = p.read_text()
    if src.count(old) != 1:
        print(f"{name}: SITE NOT UNIQUE ({src.count(old)})"); continue
    p.write_text(src.replace(old, new))
    try:
        r = subprocess.run(["python3", "tools/audit/seat/features_block.py", "--prelude", f"exec(open('{S}/prelude.py').read())", B1, B2],
                           capture_output=True, text=True, env={"PYTHONPATH": "tests/hastub", "PATH": "/opt/hpo/venv-ci/bin:/usr/bin:/bin"}, timeout=600)
        out = r.stdout + r.stderr
        fails = [l.strip()[:160] for l in out.splitlines() if l.strip().startswith("FAIL")]
        last = [l for l in out.splitlines() if "FEATURES BLOCK" in l]
        print(f"{name}: rc={r.returncode} {last[-1] if last else out[-300:]}")
        for l in fails[:6]: print("   ", l)
    finally:
        p.write_text(src)
