"""Write mutants.py with the round's list, over the cut features_plan."""
import pathlib, sys
s = (pathlib.Path(__file__).parent / "mutants.py").read_text()
a, b = s.index("M = ["), s.index("tests = [")
M = '''M = [
    ("duty_switch.py", "return min(rec.charge_kw[0], _room_kw(plan, i) or 0.0)", "return rec.charge_kw[0]"),
    ("duty_switch.py", "return min(rec.charge_kw[0], _room_kw(plan, i) or 0.0)", "return rec.charge_kw[0] if _room_kw(plan, i) else 0.0"),
    ("duty_switch.py", "_room_kw(plan, i) or 0.0)", "rec.charge_kw[0] if _room_kw(plan, i) is None else _room_kw(plan, i))"),
    ("duty_switch.py", 'shut = duty == "space" and _room_kw(result, i) == 0.0', "shut = False"),
    ("duty_switch.py", "i = None if plan is None or blocked else", "i = None if plan is None else"),
    ("dhw_charges.py", "blocked or not params.dhw_enabled, off_steps, n_steps)", "blocked, off_steps, n_steps)"),
    ("dhw_charges.py", "forced_off_steps(pins, blocked or", "forced_off_steps(None, blocked or"),
    ("dhw_charges.py", "forced_off_steps(pins, blocked or not params.dhw_enabled, off_steps, n_steps)", "forced_off_steps(pins, blocked or not params.dhw_enabled, None, n_steps)"),
    ("dhw_charges.py", "room = np.full(n_steps, top) if caps is None else np.fmin(padded(caps, n_steps), top)", "room = np.full(n_steps, top)"),
    ("optimizer.py", "room_kw(limits.dhw_pins, dhw_blocked,", "room_kw(limits.dhw_pins, False,"),
]
'''
out = s[:a] + M + s[b:].replace('["guard_pins", "features_plan"]', '["guard_pins", "zz_cut"]').replace('"FAIL" in x', '"FAIL " in x')
pathlib.Path(sys.argv[1]).write_text(out)
