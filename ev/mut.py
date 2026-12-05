import subprocess, sys, pathlib, json
wt = pathlib.Path(sys.argv[1]); cmd = sys.argv[2]
P = "custom_components/heatpump_optimizer/"
M = [
 ("space_let_go_no_cooling", P+"coordinator.py", "    return _plan_let_go(coord) or pump_arbiter.cooling_mode(coord.arbiter_inputs(), coord._pump_signals) is not None", "    return _plan_let_go(coord)"),
 ("pump_gate_revert", P+"coordinator.py", "    if _space_let_go(coord):\n        return None", "    if _plan_let_go(coord):\n        return None"),
 ("publish_gate_revert", P+"coordinator.py", "self._mode == MODE_OFF or _space_let_go(self):\n            return\n        nudge", "self._mode == MODE_OFF or _plan_let_go(self):\n            return\n        nudge"),
 ("valve_gate_revert", P+"coordinator.py", "mixing_valve.MODE_SMART_WRITE or self._mode == MODE_OFF or _space_let_go(self):", "mixing_valve.MODE_SMART_WRITE or self._mode == MODE_OFF or _plan_let_go(self):"),
 ("handback_deleted", P+"supply_hold.py", "        await off_restore.async_cycle(inp.hass, entry, inp.config, off=False, stale=False, cooling=True)", "        pass"),
 ("handback_no_fault", P+"supply_hold.py", " is not None and not fault_hold.held(entry):", " is not None:"),
 ("handback_always", P+"supply_hold.py", "    if note_cooling(held, inp, signals) is not None and not fault_hold.held(entry):", "    note_cooling(held, inp, signals)\n    if not fault_hold.held(entry):"),
 ("space_flag_off", P+"circulation.py", "_register(SPACE, stale=True, cooling=True)", "_register(SPACE, stale=True, cooling=False)"),
 ("dhw_flag_on", P+"circulation.py", "_register(DHW, stale=False, cooling=False)", "_register(DHW, stale=False, cooling=True)"),
 ("curve_flag_off", P+"heat_curve.py", "write=write_setpoint, cooling=True)", "write=write_setpoint, cooling=False)"),
 ("mqtt_flag_off", P+"heat_curve.py", "_mqtt_restorer, cooling=True)", "_mqtt_restorer, cooling=False)"),
 ("valve_flag_off", P+"number_restore.py", "                         cooling=True)  # the space", "                         cooling=False)  # the space"),
 ("freq_flag_on", P+"number_restore.py", "                         cooling=False)  # the compressor", "                         cooling=True)  # the compressor"),
 ("filter_cool_all", P+"off_restore.py", "(cooling and _COOLING_RESTORES[k])", "(cooling)"),
 ("filter_stale_all", P+"off_restore.py", "(stale and _STALE[k])", "(stale)"),
 ("filter_cool_dropped", P+"off_restore.py", " or (cooling and _COOLING_RESTORES[k])", ""),
 ("only_ignored", P+"off_restore.py", "(only is not None and not only.get(key))", "(False)"),
 ("release_cool_true", P+"off_restore.py", "    _STALE[key] = False\n    _COOLING_RESTORES[key] = False", "    _STALE[key] = False\n    _COOLING_RESTORES[key] = True"),
 ("cycle_guard_stale_only", P+"off_restore.py", "if not (off or stale or cooling) or", "if not (off or stale) or"),
]
sel = sys.argv[3].split(",") if len(sys.argv) > 3 else None
for name, f, old, new in M:
    if sel and name not in sel: continue
    p = wt / f; src = p.read_text()
    if src.count(old) != 1: print(f"{name}: ANCHOR count={src.count(old)}"); continue
    p.write_text(src.replace(old, new))
    try:
        r = subprocess.run(cmd, shell=True, cwd=wt, capture_output=True, text=True, timeout=3000)
        out = r.stdout + r.stderr
        fails = [l.strip()[:150] for l in out.splitlines() if l.strip().startswith("FAIL")]
        print(f"{name}: rc={r.returncode} {'KILLED' if r.returncode else 'SURVIVED'} fails={len(fails)}")
        for l in fails[:4]: print("   ", l)
        if r.returncode and not fails: print("    tail:", out.strip().splitlines()[-1][:200] if out.strip() else "")
    finally:
        p.write_text(src)
