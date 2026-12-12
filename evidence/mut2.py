import subprocess, sys, os, pathlib
os.chdir("/home/user/wt2")
P="custom_components/heatpump_optimizer/"
M = {
 "M1 planner mask": (P+"dhw_planner.py", "return binding_windows(_dhw_windows_at(params, step_weekdays, index, windows, holiday_flags), dt)", "return _dhw_windows_at(params, step_weekdays, index, windows, holiday_flags)"),
 "M2 countdown": (P+"dhw_planner.py", "hours_until_next_window(start, binding_windows(today, dt), binding_windows(tomorrow, dt))", "hours_until_next_window(start, today, tomorrow)"),
 "M3 ready-energy label": (P+"dhw_planner.py", "draw_window_label(float(hours_mod[start_idx]), windows, dt)", "draw_window_label(float(hours_mod[start_idx]), windows)"),
 "M4 boost": (P+"boost.py", "now, holidays, binding=True)", "now, holidays)"),
 "M5 coordinator": (P+"coordinator.py", "holidays, days, binding=True)", "holidays, days)"),
 "M6 label start": (P+"dhw_draws.py", "inside = opens <= hour < end", "inside = start <= hour < end"),
 "M7 label wrap": (P+"dhw_draws.py", "inside = hour >= opens or hour < end", "inside = hour >= start or hour < end"),
 "M8 bind identity": (P+"dhw_schedule.py", "out.append((start, end) if opens == minutes else (opens / 60.0, end))", "out.append((start, end))"),
 "M9 bind ceil": (P+"dhw_schedule.py", "opens = minutes - minutes % step", "opens = minutes + (-minutes) % step"),
 "M10 step 30min default": (P+"dhw_schedule.py", "step_hours: float = PLAN_STEP_HOURS", "step_hours: float = 0.5"),
 "M11 binding flag ignored": (P+"dhw_schedule.py", "return binding_windows(windows) if binding else windows", "return windows"),
 "M12 binding always": (P+"dhw_schedule.py", "return binding_windows(windows) if binding else windows", "return binding_windows(windows)"),
}
M.update({
 "M13 planner:91 signature revert": (P+"dhw_planner.py", "params: ThermalParameters, holiday_flags: np.ndarray | None, dt: float,", "params: ThermalParameters, holiday_flags: np.ndarray | None,"),
 "M14 planner:1249 call revert": (P+"dhw_planner.py", "step_weekdays, windows, params, holiday_flags, dt)", "step_weekdays, windows, params, holiday_flags)"),
 "M15 schedule:476 revert": (P+"dhw_schedule.py", "    windows = windows_for_day(\n        getattr(params, \"dhw_weekly_windows\"", "    return windows_for_day(\n        getattr(params, \"dhw_weekly_windows\""),
})
sel = sys.argv[1:] or list(M)
env = dict(os.environ, PYTHONPATH="tests/hastub", HASTUB_TZ="Europe/Stockholm")
for k in sel:
    f, old, new = M[k]
    p = pathlib.Path(f); src = p.read_text()
    assert src.count(old) == 1, (k, src.count(old))
    p.write_text(src.replace(old, new))
    try:
        r = subprocess.run(["python3", "tests/dst_checks.py"], env=env, capture_output=True, text=True)
        fails = [l.strip() for l in (r.stdout+r.stderr).splitlines() if l.strip().startswith("FAIL") or "Traceback" in l or "Error" in l][:6]
        print(f"MUTANT {k}: rc={r.returncode} {'KILLED' if r.returncode else 'SURVIVED'}", *fails, sep="\n   ", flush=True)
    finally:
        p.write_text(src)
