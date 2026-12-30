import subprocess,sys,os,re
S=sys.argv[1]; slot=sys.argv[2]; names=sys.argv[3:]; T=f"{S}/mut{slot}"; P="custom_components/heatpump_optimizer/"
C="www/heatpump-optimizer-card.js"
M={
"null":("worker_pipe.py","",""),
"killed_key_off":("coordinator.py","killed = isinstance(err, worker_pipe.ProcessWorkerKilled)","killed = False"),
"broken_plain_timeout":("worker_pipe.py","return ProcessWorkerKilled(","return ProcessWorkerTimeout("),
"diag_row_gone":("diagnostics.py",'    ("solve_pace", _solve_pace_view),\n',""),
"debug_dropped_gone":("debugger.py",'(dict(gate.work_dropped) or None) if gate is not None else None','None'),
"gate_not_recorded":("solve_gate.py","    gate.work_spent = float(result.work_spent or 0.0)\n",""),
"schema_dropped_gone":("store_schema.py",'            "work_dropped/*": _COUNT,\n',""),
"schema_budget_gone":("store_schema.py",', "work_budget", "work_spent")',")"),
"sv_key_gone":("topology.py",'        "(modelleras som vedvärme in i bufferten (med ventil) eller värmekretsarna (utan))",\n','        "(modelled as wood heat into the buffer (with a valve) or the heating circuits (without one))",\n'),
"unmetered_off_counts":("emitter_learning.py","if s.has_heat_meter or (not s.pump_on and s.pump_heat_kw is not None):","if s.has_heat_meter or not s.pump_on:"),
"unknown_running_is_off":("thermal_learning.py","    if pump_running is False:\n","    if not pump_running:\n"),
"running_never_kept":("thermal_learning.py","        self._pump_running = running\n",""),
"stay_not_named":("emitter_learning.py",'"stands_still": stay or lr.reason','"stands_still": lr.reason'),
"nz_second_source":("emitter_learning.py",'return "second_source" if p.second_source else None','return None'),
"flow_ignored":("emitters.py","return bool(flow.ok and val is not None and val < LOOP_MIN_FLOW_KG_S)","return False"),
"residuals_kept":("emitter_learning.py","maximum(prev_scales, 1e-6)):\n            self.on_residuals.clear()\n            self.off_residuals.clear()\n","maximum(prev_scales, 1e-6)):\n            pass\n"),
"residuals_always_cleared":("emitter_learning.py","> 0.15 * np.maximum(prev_scales, 1e-6)","> 0.001 * np.maximum(prev_scales, 1e-6)"),
"card_admin_gate_off":(C,"if (endpoint && !(hass && hass.user && hass.user.is_admin === false)) {","if (endpoint) {"),
"card_caption_old":(C,"(with a valve) or the heating circuits (without one)","(with a valve) or slab (without one)"),
"card_caption_sv_old":(C,"eller värmekretsarna (utan)","eller plattan (utan)"),
}
env=dict(os.environ,PYTHONPATH="tests/hastub")
for n in names:
    f,a,b=M[n]; p=f"{T}/{P}{f}"; src=open(p,encoding="utf8").read()
    assert not a or src.count(a)==1,(n,src.count(a))
    open(p,"w",encoding="utf8").write(src.replace(a,b) if a else src)
    cmds=[["node","tests/card.mjs"]] if f==C else [["python3","tests/guard_pins.py"]]+([["python3","tests/finite_boundary.py"]] if n.startswith("schema") else [])
    try:
        for c in cmds:
            r=subprocess.run(c,cwd=T,env=env,capture_output=True,text=True); o=r.stdout+r.stderr
            fails=[l.strip()[:170] for l in o.splitlines() if re.match(r"\s*FAIL",l)]
            print(f"MUTANT {n} | {c[1]} | rc={r.returncode} | failing={len(fails)} | {fails[:3]}",flush=True)
    finally: open(p,"w",encoding="utf8").write(src)
