import subprocess, sys, pathlib, os
os.chdir(os.path.expanduser("~/wt"))
C="custom_components/heatpump_optimizer/"
M=[
("CAP_ZERO",C+"valve_store.py","METERED_CORRECTIONS = 3","METERED_CORRECTIONS = 0"),
("NO_PRODUCT",C+"valve_store.py","factor *= house_kw / delivered_kw","factor = house_kw / delivered_kw"),
("DIRECT_SLAB_GUARD",C+"valve_store.py"," or (p.two_zone_enabled and p.slab_fed_direct):",":"),
("TWOZONE_SRC_LEDGER",C+"thermal_model.py","(q_rad_from_buf + q_floor_from_buf + src_rad + src_floor) * dt_hours","(q_rad_from_buf + q_floor_from_buf) * dt_hours"),
("SINGLE_LEDGER",C+"thermal_model.py","            self._step_emitter_kwh += thermal_power * dt_hours\n",""),
("FLOOR_FACTOR",C+"thermal_model.py","        ua=ua_floor,\n    ) * emitter_factor","        ua=ua_floor,\n    )"),
("RAD_FACTOR",C+"thermal_model.py","mix_temp=t_mix, zone_temp=T_upper, ua=ua_rad\n    ) * emitter_factor","mix_temp=t_mix, zone_temp=T_upper, ua=ua_rad\n    )"),
("LIFT_FACTOR",C+"thermal_model.py","flow_set, dt_hours, source, emitter_factor=self._emitter_factor)","flow_set, dt_hours, source)"),
("SRC_SINGLE_FACTOR",C+"valve_store.py","[(np.maximum(0.0, ua * (flow_set - T_slab)) * emitter_factor, T_slab)]","[(np.maximum(0.0, ua * (flow_set - T_slab)), T_slab)]"),
("FACTOR_LEAK",C+"valve_store.py","    finally:\n        model._emitter_factor = 1.0\n","    finally:\n        pass\n"),
("BOOK_RELAX",C+"sysid.py"," and self.samples[-1].phase in (PHASE_SETTLING, PHASE_STEP)",""),
("BOOK_NONE",C+"sysid.py","    experiment.book_measured(kwargs.pop(\"measured_heat_kw\", None))","    kwargs.pop(\"measured_heat_kw\", None)"),
("DRIVE_UNMEASURED",C+"sysid.py","measured_heat_kw=q if measured else None","measured_heat_kw=None"),
("ROLLOUT_FLAG_OFF",C+"sysid.py","float(dt) / n_sub, bool(flag))","float(dt) / n_sub, False)"),
("RUN_FLOOR",C+"flow_meter.py","    if flow.value < MIN_RUN_FLOW_KG_S:\n        return 0.0\n",""),
("PAGE_DROP",C+"flow_meter.py","        return {k: v for k, v in page.items() if k not in probes or not v}\n","        return page\n"),
("REFUSE_PROBES",C+"flow_meter.py","    if not all(map(saved.get, probes)):\n","    if False:\n"),
("REPLAY_HOUSE",C+"coordinator.py","            heat_kw, house_kw,\n","            heat_kw, None,\n"),
("FABRIC_HOUSE",C+"coordinator.py","interval.start, interval.dt_h, label, heat_kw,\n                                  coord._flow_bias.house_heat_kw)","interval.start, interval.dt_h, label, heat_kw)"),
("SLAB_HOUSE",C+"coordinator.py","_interval_measured_heat_kw(coord), coord._flow_bias.house_heat_kw,","_interval_measured_heat_kw(coord),"),
("OBSERVE_HOUSE",C+"flow_meter.py","        house_heat_kw=read_house_heat_kw(reader, config, cooling),\n",""),
("COOLING_ARG",C+"coordinator.py",", self._pump_signals, pump_arbiter.cooling_mode(self.arbiter_inputs(), self._pump_signals) is not None)",", self._pump_signals)"),
("SUGGEST_OFF",C+"config_flow.py"," else house_probe_suggestions(current).get(row.key))"," else None)"),
("UNCONV_FLAG",C+"valve_store.py","abs(shortfall) > METERED_TOLERANCE * house_kw, passes)","False, passes)"),
]
cmds={"fm":"env PYTHONPATH=tests/hastub python3 tests/features_model.py","cf":"env PYTHONPATH=tests/hastub python3 tests/config_flow_steps.py","sy":"env PYTHONPATH=tests/hastub:custom_components:tests python3 dev/audit/harnesses/r11_sysid_measured_heat.py"}
sel=sys.argv[1:] or [m[0] for m in M]
for name,f,a,b in M:
    if name not in sel: continue
    p=pathlib.Path(f); src=p.read_text()
    n=src.count(a)
    if n!=1: print(f"{name}: SPEC-MISS count={n}",flush=True); continue
    p.write_text(src.replace(a,b))
    try:
        res=[]
        for k,c in cmds.items():
            r=subprocess.run(c,shell=True,capture_output=True,text=True,timeout=600)
            res.append(f"{k}={'RED' if r.returncode else 'green'}")
        print(name, " ".join(res), flush=True)
    finally:
        p.write_text(src)
