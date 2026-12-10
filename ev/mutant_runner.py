import subprocess, sys, os, pathlib
H="3c64fa83e1722e58332ce5e436f4c52f00c17d8d"
P="custom_components/heatpump_optimizer/"
M={
 "M1_fix_revert": ("duty_legs.py","dhw_min=leg_minimum(max(dhw_min, approach)) if dhw_min > 0.0 else 0.0","dhw_min=dhw_min"),
 "M2_off_guard": ("duty_legs.py","dhw_min=leg_minimum(max(dhw_min, approach)) if dhw_min > 0.0 else 0.0","dhw_min=leg_minimum(max(dhw_min, approach))"),
 "M3_void_combi": ("duty_switch.py","return self.combi or self.void_cause() not in","return self.void_cause() not in"),
 "M4_void_fb": ("duty_switch.py",'self.void_cause() not in (None, "feedback_loop")',"self.void_cause() is not None"),
 "M5_lt_le": ("duty_switch.py","and ctx.tank_c is not None and ctx.supply_c < ctx.tank_c","and ctx.tank_c is not None and ctx.supply_c <= ctx.tank_c"),
 "M6_fields_combi": ("duty_switch.py","approach = 0.0 if rec is None or rec.combi else","approach = 0.0 if rec is None else"),
 "M7_censor_neg": ("duty_switch.py","        if minutes >= 0.0:\n            rec.learner.approach.book_leg(minutes, False","        if True:\n            rec.learner.approach.book_leg(minutes, False"),
 "M8_pass_zero": ("dhw_approach.py","return minutes if minutes > 0.0 else None","return minutes if minutes >= 0.0 else None"),
 "M9_from_stop": ("duty_switch.py","running_signal.running_now(rec.signal) is False, rec.served_dhw_min)","running_signal.running_now(rec.signal) is True, rec.served_dhw_min)"),
 "M10_rec_combi": ("duty_switch.py","    rec.combi = ctx.combi\n","    rec.combi = False\n"),
 "M11_inputs_combi": ("duty_switch.py",'"combi": bool(getattr(params, "combi_tank_active", False))','"combi": False'),
 "M12_arbiter_wire": ("pump_arbiter.py","        **duty_switch.approach_inputs(_reader(inp.hass, inp.config), inp.params),\n",""),
 "M13_served_latch": ("duty_switch.py","rec.served_dhw_min = duty_legs.entry_rule(duty_legs.DEFAULT_RULE, cfg, before, stopped, approach).dhw_min","rec.served_dhw_min = duty_legs.entry_rule(duty_legs.DEFAULT_RULE, cfg, before, stopped, 0.0).dhw_min"),
 "M14_tank_polls": ("duty_switch.py",'"tank_polls": _polls(reader, tank)','"tank_polls": False'),
 "M15_stamp_max": ("dhw_approach.py","minutes = (max(supply_at, tank_at) - ep.at)","minutes = (min(supply_at, tank_at) - ep.at)"),
 "M16_short": ("dhw_approach.py","        if not passed and minutes < served:\n            self.short += 1\n            return\n",""),
 "M17_episode_reentry": ("duty_switch.py","entering = new == pump_mode.MODE_DHW and (rec.leg is None or rec.leg[0] != new)","entering = new == pump_mode.MODE_DHW"),
}
name=sys.argv[1]; f,old,new=M[name]
wt=f"/root/rv/mut/wt_{name}"
if not os.path.isdir(wt):
    subprocess.run(["git","-C","/home/user/heatpump_optimizer","worktree","add","-q","--detach",wt,H],check=True)
p=pathlib.Path(wt,P,f); s=p.read_text()
assert s.count(old)==1,(name,s.count(old)); p.write_text(s.replace(old,new))
r=subprocess.run("PYTHONPATH=tests/hastub python3 tests/features_plan.py",shell=True,cwd=wt,capture_output=True,text=True)
fails=[l for l in r.stdout.splitlines() if l.lstrip().startswith("FAIL")]
print(f"{name} rc={r.returncode} fails={len(fails)} :: "+(" | ".join(x[:140] for x in fails[:3]) or (r.stdout+r.stderr).strip().splitlines()[-1][:200]))
