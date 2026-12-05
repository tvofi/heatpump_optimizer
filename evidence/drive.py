import subprocess, sys, os, json, pathlib
WT = pathlib.Path(os.environ.get("WT", os.path.join(os.environ["HOME"], "wt")))
C = "custom_components/heatpump_optimizer/"
MUTANTS = [
 ("manual_placeholders_dropped", C+"services.py", "translation_placeholders=err.placeholders,", "translation_placeholders={},"),
 ("windows_token_dropped", C+"services.py", 'translation_placeholders={"token": token},', 'translation_placeholders={},'),
 ("overlap_kind_fixed", C+"services.py", 'translation_key=f"quiet_windows_overlap_{overlap.kind}",', 'translation_key="quiet_windows_overlap_silent",'),
 ("wood_key_lost", C+"services.py", 'if error in WOOD_SLOT_ERRORS else "simulate_plan_failed"', 'if False else "simulate_plan_failed"'),
 ("coord_detail_dropped", C+"coordinator.py", 'return {"error": str(err), "rate_limited": False, **err.detail}', 'return {"error": str(err), "rate_limited": False}'),
 ("whatif_detail_none", C+"whatif.py", '{"error_reason": err.reason, "error_token": err.token},', 'None,'),
 ("overlap_day_english", C+"quiet_windows.py", "format_day_selector([day]), _DAY_NAMES[day],", "_DAY_NAMES[day], _DAY_NAMES[day],"),
 ("dhw_reason_minute_as_hour", C+"dhw_schedule.py", 'f"Invalid minute in \'{token}\'", reason="invalid_minute", token=token', 'f"Invalid minute in \'{token}\'", reason="invalid_hour", token=token'),
 ("dhw_token_message", C+"dhw_schedule.py", 'f"Invalid hour in \'{token}\'", reason="invalid_hour", token=token', 'f"Invalid hour in \'{token}\'", reason="invalid_hour", token=f"Invalid hour in \'{token}\'"'),
 ("manual_end_reason_as_slot", C+"manual_plan.py", 'reason="end_not_after_start", start=str(item["start"]), end=str(item["end"]),', 'reason="invalid_slot", slot=str(item),'),
 ("button_error_placeholder_back", C+"button.py", 'translation_placeholders={"entry_ids": self._entry.entry_id},', 'translation_placeholders={"entry_ids": self._entry.entry_id, "error": str(err)},'),
 ("diag_service_error_back", C+"services.py", 'translation_placeholders={"entry_ids": entry_ids},\n        )\n    return {"diagnosis": reports}', 'translation_placeholders={"entry_ids": entry_ids, "error": error},\n        )\n    return {"diagnosis": reports}'),
 ("overlap_silent_as_hot_water", C+"quiet_windows.py", '("silent", windows_for_day(s_weekly, day, s_win))', '("hot_water", windows_for_day(s_weekly, day, s_win))'),
 ("null_comment", C+"services.py", "def _windows_refused(", "# null\ndef _windows_refused("),
]
TESTS = sys.argv[1].split(",")
only = sys.argv[2].split(",") if len(sys.argv) > 2 else None
for name, path, old, new in MUTANTS:
    if only and name not in only: continue
    p = WT / path; src = p.read_text()
    n = src.count(old)
    if n != 1:
        print(f"MUTANT {name}: SKIP old occurs {n} times", flush=True); continue
    p.write_text(src.replace(old, new))
    try:
        res = []
        for t in TESTS:
            r = subprocess.run(["timeout", "1800", "python3", t], cwd=WT, env={**os.environ, "PYTHONPATH": "tests/hastub"}, capture_output=True, text=True)
            out = r.stdout + r.stderr
            fails = [l.strip()[:200] for l in out.splitlines() if l.lstrip().startswith(("FAIL", "✗", "Traceback")) or " FAIL " in l]
            res.append((t, r.returncode, fails[:3]))
        killed = any(rc != 0 for _, rc, _ in res)
        print(f"MUTANT {name}: {'KILLED' if killed else 'SURVIVED'}", flush=True)
        for t, rc, f in res:
            print(f"   {t} rc={rc} {f}", flush=True)
    finally:
        p.write_text(src)
subprocess.run(["git", "-C", str(WT), "status", "--short"])
