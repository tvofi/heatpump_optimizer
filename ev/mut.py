import sys, subprocess, pathlib, shutil
H = "02dde25a955672e11622d68d8fc84fa05e21699c"
F = "custom_components/heatpump_optimizer/optimizer.py"
M = {
 "M1_flag_off": ("    return (opt.config.start_price > 0 and _priced_stops(opt) is not None and space_pins is None", "    return False and (opt.config.start_price > 0 and _priced_stops(opt) is not None and space_pins is None"),
 "M2_entry_restore_off": ("        opt._space_avail, opt._dhw_requirement = entry\n", "        pass\n"),
 "M3_winner_restore_off": ("    opt._space_avail, opt._dhw_requirement = shipped.kept\n", "    pass\n"),
 "M4_no_reuse": ("        shipped = _better_objective(shipped, through(arm, first))", "        shipped = _better_objective(shipped, through(arm, None))"),
 "M5_last_arm_wins": ("        shipped = _better_objective(shipped, through(arm, first))", "        shipped = through(arm, first)"),
 "M6_slices_swapped": ("first[0][1][:1] if arm == _OPERAND else first[0][1][-1:]", "first[0][1][-1:] if arm == _OPERAND else first[0][1][:1]"),
 "M7_repairs_no_throttle": ("        repairs_caps = power_caps is not None and throttling\n", "        repairs_caps = power_caps is not None\n"),
 "M8_drop_dhwpins": ("            and dhw_pins is None and not repairs_caps)", "            and not repairs_caps)"),
 "M10_boolop_4604": ("        repairs_caps = power_caps is not None and throttling\n", "        repairs_caps = power_caps is not None or throttling\n"),
 "M9_tie_to_arm": ("    for arm in (_OPERAND, _UNPRICED) if first else ():", "    for arm in (_UNPRICED, _OPERAND) if first else ():"),
}
name = sys.argv[1]; old, new = M[name]
d = pathlib.Path(f"/root/mut-{name}")
if d.exists(): subprocess.run(["git","worktree","remove","--force",str(d)],cwd="/home/user/heatpump_optimizer")
subprocess.run(["git","worktree","add","-q","--detach",str(d),H],cwd="/home/user/heatpump_optimizer",check=True)
p = d/F; s = p.read_text(); assert s.count(old)==1, (name, s.count(old)); p.write_text(s.replace(old,new))
r = subprocess.run("PYTHONPATH=tests/hastub python3 tests/features_plan.py", shell=True, cwd=d, capture_output=True, text=True)
out = r.stdout + r.stderr
fails = [l for l in out.splitlines() if l.strip().startswith("FAIL")]
summ = [l for l in out.splitlines() if "FEATURE CHECKS" in l]
print(f"{name}: rc={r.returncode} {'KILLED' if r.returncode else 'SURVIVED'} {summ}")
for l in fails: print("   ", l[:200])
subprocess.run(["git","worktree","remove","--force",str(d)],cwd="/home/user/heatpump_optimizer")
