"""Adversary for 99dfd93331 (parse_weekly_windows). Run from the repository root; reads both versions from git.
Exit 1 = an attack succeeded on a property main has and the patch loses; 0 = none did (effects printed)."""
import os, sys
sys.dont_write_bytecode = True
sys.path[:0] = [os.path.abspath(p) for p in ("tests/hastub", "tests", "custom_components")]
import random, subprocess, types, datetime as dt
import heatpump_optimizer
from heatpump_optimizer import quiet_windows as Q

def load(rev, name):
    src = subprocess.run(["git", "show", f"{rev}:custom_components/heatpump_optimizer/dhw_schedule.py"], capture_output=True, text=True, check=True).stdout
    mod = types.ModuleType(f"heatpump_optimizer.{name}"); mod.__package__ = "heatpump_optimizer"; sys.modules[mod.__name__] = mod
    exec(compile(src, name, "exec"), mod.__dict__)
    return mod
old, new = load("99dfd93331~1", "old"), load("99dfd93331", "new")
pw_old, pw_new, fmt = old.parse_weekly_windows, new.parse_weekly_windows, new.format_weekly_windows
broken = []
def hours(week): return None if week is None else [{m for a, b in day for m in range(int(a * 60), int(b * 60))} for day in week]

# 1. random specs: never fewer hours; no change unless a dayless range precedes the first selector; render round-trips
random.seed(1)
SEL = ["", "", "daily ", "weekdays ", "weekend ", "Mo ", "Tu-Fr ", "Sa,Su ", "Mo-Su "]
def rng(): a, b = random.sample(range(0, 48), 2); return f"{a//2:02d}:{a%2*30:02d}-{b//2:02d}:{b%2*30:02d}"
changed = 0
for _ in range(20000):
    parts = [random.choice(SEL) + rng() for _ in range(random.randint(1, 4))]
    spec = ", ".join(parts); o, n = pw_old(spec), pw_new(spec)
    if (o is None) != (n is None): broken.append(("weekly-ness", spec)); continue
    if o is None: continue
    if not all(x <= y for x, y in zip(hours(o), hours(n))): broken.append(("lost hours", spec))
    lead_dayless, sel = False, False
    for p in parts:
        weekly_sel = p.split(" ")[0] in ("weekdays", "weekend", "Mo", "Tu-Fr", "Sa,Su")
        if weekly_sel: sel = True
        elif not sel: lead_dayless = True
    if o != n:
        changed += 1
        if not lead_dayless: broken.append(("changed without a leading dayless range", spec))
    if hours(pw_new(fmt(n)) or [[w for w in new.parse_windows(fmt(n))]] * 7) != hours(n): broken.append(("round-trip", spec))
print("1 random: 20000 specs, changed", changed, "violations", len(broken), broken[:3])

# 2. upgrade of a stored config: off rows accepted by main now stop the pump inside a stored hot-water window
DHW, OFF = "weekdays 12:00-13:00, weekend 08:00-09:00", "11:00-15:00, weekend 23:00-06:00"
stored = {"dhw_enabled": True, "dhw_tank_volume": 200.0, "dhw_windows": DHW, "quiet_off_windows": OFF}
monday = dt.datetime(2026, 1, 5, tzinfo=dt.timezone.utc)
def judged(mod):
    Q.parse_weekly_windows = mod.parse_weekly_windows
    acts = Q.step_actions(monday, 96, 0.25, "", OFF)
    off_h = 0.0 if acts is None else float((acts == Q.ACTION_OFF).sum()) * 0.25
    at_dhw = acts is not None and int(acts[48]) == Q.ACTION_OFF
    at_save = Q.save_overlap({"dhw_enabled": True, "dhw_tank_volume": 200.0}, stored)
    resave = Q.save_overlap(stored, {"quiet_off_windows": OFF})
    unrelated = Q.save_overlap(stored, {"comfort_temp_day": 21.5})
    return off_h, at_dhw, at_save and str(at_save), resave and str(resave), unrelated
for tag, mod in (("main", old), ("patch", new)):
    off_h, at_dhw, at_save, resave, unrelated = judged(mod)
    print(f"2 {tag}: Monday off hours {off_h}, pump off at 12:00 hot water {at_dhw}; first save refused: {at_save}; re-save of the same rows refused: {resave}; unrelated save: {unrelated}")
Q.parse_weekly_windows = new.parse_weekly_windows

# 3. 'X, weekend Y' read as weekdays X / weekends Y
spec = "06:00-08:00, weekend 09:00-10:00"
print("3 main :", pw_old(spec)[0], pw_old(spec)[5]); print("3 patch:", pw_new(spec)[0], pw_new(spec)[5])
raise SystemExit(bool(broken))
