import subprocess, sys, pathlib, os
W = pathlib.Path("/home/user/wt")
P = "custom_components/heatpump_optimizer/"
M = [
 ("M1 metered_run base line", "flow_meter.py", "    return RUN_UNSEEN if duty == DHW else None", "    return None if duty is None else RUN_UNSEEN"),
 ("M2 observe_water drops role", "flow_meter.py", "observed_duty(signals.mode.key, signals.mode_live, signals.duty)", "observed_duty(signals.mode.key, signals.mode_live)"),
 ("M3 shares elif->else", "heat_energy.py", "            elif seg.duty == DHW:\n", "            else:\n"),
 ("M4 shares no None on zero", "heat_energy.py", "        return (space, dhw) if space + dhw > 0.0 else None", "        return space, dhw"),
 ("M5 observed_duty ignores role", "heat_energy.py", "    if served is not None:\n        return", "    if False:\n        return"),
 ("M6 observed_duty NO_HEAT->None", "heat_energy.py", '.get(served, NO_HEAT)', '.get(served)'),
 ("M7 observe_mode ignores served_since", "heat_energy.py", "changed_at if served is None else served_since)", "changed_at)"),
 ("M8 observe_cycle drops role", "heat_energy.py", "signals.mode_changed_at, signals.duty, signals.duty_since)", "signals.mode_changed_at)"),
 ("M9 _disinfecting base line", "pump_arbiter.py", "(inp.disinfecting or pump_signals.own_charge(\n        _reader(inp.hass, inp.config), getattr(inp.params, \"dhw_enabled\", True)))", "inp.disinfecting"),
 ("M10 dhw_enabled default False", "pump_arbiter.py", 'getattr(inp.params, "dhw_enabled", True)', 'getattr(inp.params, "dhw_enabled", False)'),
 ("M11 own_charge ignores dhw_enabled", "pump_signals.py", 'return dhw_enabled is False and read_duty(reader)[0] == "dhw"', 'return read_duty(reader)[0] == "dhw"'),
 ("M12 own_charge always False", "pump_signals.py", 'return dhw_enabled is False and read_duty(reader)[0] == "dhw"', 'return False'),
 ("M13 own_charge any non-space", "pump_signals.py", 'read_duty(reader)[0] == "dhw"', 'read_duty(reader)[0] != "space"'),
 ("M14 floor_on_c hold always", "pump_arbiter.py", "    return _as_target(inp.config, FLOW_HOLD_C) if floor_c is None else floor_c", "    return _as_target(inp.config, FLOW_HOLD_C)"),
 ("M15 shares >= 0", "heat_energy.py", "if space + dhw > 0.0 else None", "if space + dhw >= 0.0 else None"),
]
tests = sys.argv[1:] or ["tests/features_inputs.py"]
env = dict(os.environ, PYTHONPATH="tests/hastub")
for name, f, old, new in M:
    fp = W / P / f; src = fp.read_text()
    if src.count(old) != 1:
        print(f"{name}: SITE-NOT-UNIQUE ({src.count(old)})"); continue
    fp.write_text(src.replace(old, new))
    try:
        res = []
        for t in tests:
            r = subprocess.run([sys.executable, t], cwd=W, env=env, capture_output=True, text=True, timeout=600)
            fails = [l.strip()[:150] for l in r.stdout.splitlines() if l.strip().startswith("FAIL")]
            tb = "Traceback" in r.stderr
            res.append(f"{t} rc={r.returncode} fails={len(fails)}{' TB' if tb else ''} {fails[:2]}")
        print(f"{name}: " + " | ".join(res), flush=True)
    finally:
        fp.write_text(src)
