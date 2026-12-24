"""Reviewer's mutants: one edit at a time on a private worktree, features_inputs.py + features_cycle.py."""
import subprocess,sys,os,re
S=sys.argv[1]; k,n=int(sys.argv[2]),int(sys.argv[3]); T=f"{S}/m{k}"
P="custom_components/heatpump_optimizer/"
C=P+"coordinator.py"; K=P+"const.py"
M=[("null-comment",C,"        # Pyranometer wins;","        # The pyranometer wins;"),
("solar-hold",C,"            self._solar_radiation = irradiance\n            state.solar_radiation = 0.0 if irradiance is None else irradiance","            if irradiance is not None:\n                self._solar_radiation = irradiance\n                state.solar_radiation = irradiance"),
("fab-5C",C,"    return [r for r in rows if r[\"temperature\"] is not None]","    return [r if r[\"temperature\"] is not None else {**r, \"temperature\": 5.0} for r in rows]"),
("fab-solar-len",C,"[0.0] * len(self._weather_forecast)","[0.0] * 48"),
("solar-horizon",C,"([getattr(self, \"_ctx\", self)._current_state.solar_radiation] + [0.0] * (n_steps - 1))[:n_steps]","[getattr(self, \"_ctx\", self)._current_state.solar_radiation] * n_steps"),
("fee-zero",C,"return None if schedule.mode == MODE_ENTITY and entity_value is None else schedule","return schedule"),
("fee-health-read",C,"            reader.read(CONF_GRID_FEE_ENTITY)\n","            pass\n"),
("price-ok",C,"return None if not reading.ok or reading.value is None else price_per_kwh","return None if reading.value is None else price_per_kwh"),
("inlet-ok",C,"    return reading.value if reading.ok else None\n\n\ndef _live_sensor","    return reading.value\n\n\ndef _live_sensor"),
("inlet-no-reader",C,"config.dhw_inlet_entity, reader=reader)","config.dhw_inlet_entity)"),
("ext-reader",C,"self._update_external_heat_detection(reader)\n","self._update_external_heat_detection()\n"),
("solve-reader",C,"cap_reasons=cap_reasons, reader=reader)","cap_reasons=cap_reasons)"),
("whatif-reader",C,"optimizer_active=self._mode != MODE_OFF, reader=_reader)","optimizer_active=self._mode != MODE_OFF)"),
("freq-coord-reader",C,"                               reader=_live_reader(self))","                               )"),
("fee-ledger-nan",C,"pending.get(\"grid_fee\"), float(\"nan\"))\n","pending.get(\"grid_fee\"), 0.1)\n"),
("savings-fee",P+"ledger.py","finite_float(pending[\"grid_fee\"], float(\"nan\"))","finite_float(pending[\"grid_fee\"], 0.0)"),
("scenario-fee",P+"scenario_savings.py","    if fee is None:\n        return\n","    if fee is None:\n        fee = 0.0\n"),
("freq-ok",P+"freq_control.py","reading.value if reading.ok else None","reading.value"),
("compose-fwd",P+"quiet_windows.py","silent_cap_kw(config, get_state, p_max, reader=reader)","silent_cap_kw(config, get_state, p_max)"),
("cws-fwd",P+"quiet_windows.py","cap_reasons=reasons, reader=reader,","cap_reasons=reasons,"),
("run-meter",P+"running_signal.py","kw = r.read_state_power_kw(CONF_POWER_ENTITY, entity_id=meter, sign=\"clamp\") if meter else None","from .inputs import state_power_kw; kw = state_power_kw(states.get(meter), \"clamp\")"),
("run-freq",P+"running_signal.py","0.0, 0.0, reader=r)","0.0, 0.0)"),
("future-gate",P+"inputs.py","            self.enabled and future,","            self.enabled and limit is not None and future,"),
("t-inlet",K,"        CONF_DHW_INLET_ENTITY, CONF_COMPRESSOR_FREQ_ENTITY, CONF_PV_EXPORT_PRICE_ENTITY,","        CONF_COMPRESSOR_FREQ_ENTITY, CONF_PV_EXPORT_PRICE_ENTITY,"),
("t-freq",K,"        CONF_DHW_INLET_ENTITY, CONF_COMPRESSOR_FREQ_ENTITY, CONF_PV_EXPORT_PRICE_ENTITY,","        CONF_DHW_INLET_ENTITY, CONF_PV_EXPORT_PRICE_ENTITY,"),
("t-export",K,"        CONF_DHW_INLET_ENTITY, CONF_COMPRESSOR_FREQ_ENTITY, CONF_PV_EXPORT_PRICE_ENTITY,","        CONF_DHW_INLET_ENTITY, CONF_COMPRESSOR_FREQ_ENTITY,"),
("t-fee",K,"        CONF_GRID_FEE_ENTITY, CONF_ROOM_SOURCE_A_POWER","        CONF_ROOM_SOURCE_A_POWER"),
("t-roomB",K,"CONF_ROOM_SOURCE_A_POWER_ENTITY, CONF_ROOM_SOURCE_B_POWER_ENTITY,\n    ), math.inf)","CONF_ROOM_SOURCE_A_POWER_ENTITY,\n    ), math.inf)"),
("t-surfB",K,"CONF_ROOM_SOURCE_A_SURFACE_ENTITY, CONF_ROOM_SOURCE_B_SURFACE_ENTITY), QUIET","CONF_ROOM_SOURCE_A_SURFACE_ENTITY), QUIET"),
("range-inlet",K,"FLOOR_WATER_RANGE_C, CONF_DHW_INLET_ENTITY: DHW_INLET_RANGE_C,","FLOOR_WATER_RANGE_C,"),
]
a="        self._update_external_heat_detection(reader)\n"; 
M.append(("ext-order",C,None,None))
env={**os.environ,"PYTHONPATH":"tests/hastub","OMP_NUM_THREADS":"1"}
for i,(name,f,o,w) in enumerate([m for m in M if m[0] in ('null-comment','solar-hold','future-gate','fee-zero')]):
    if i%n!=k: continue
    p=f"{T}/{f}"; s=open(p).read()
    if name=="ext-order":
        b="        self._input_health = reader.health\n        self._input_returns.arm(reader.health)\n"
        assert s.count(a)==1 and s.count(b)==1; t=s.replace(b,"").replace(a,b+a)
    else:
        if s.count(o)!=1: print(name,"BAD-ANCHOR",s.count(o),flush=True); continue
        t=s.replace(o,w)
    open(p,"w").write(t); out=[]
    try:
        for d in ("features_inputs","features_cycle"):
            r=subprocess.run([sys.executable,f"tests/{d}.py"],cwd=T,env=env,capture_output=True,text=True)
            fails=[l.strip()[:150] for l in r.stdout.splitlines() if re.match(r"\s*(FAIL|✗|not ok)",l)]
            out.append(f"{d} rc={r.returncode} {fails[:2] or (r.stderr.strip().splitlines()[-1:] if r.returncode else '')}")
            if r.returncode: break
    finally: open(p,"w").write(s)
    print(name,"KILLED" if "rc=1" in out[-1] else "SURVIVED"," | ".join(out),flush=True)
