# my check per unit: u(id, disputed words, check, "F"|"W", driven)
def _lay(**k): return M("topology").layout_edges(**k)
def _mode(k): return None
# -03 harness headers (run by v_headers.py; here the static cause)
u("6235dc6f39","This file is the window",lambda: has(H+"d1_s3_02_queued_apply.py","self.entry = NS(") and has("fault_hold.py","_STATES.setdefault(entry"))
u("75efe46189","each printing ``RESULT`` lines",lambda: has(H+"draw_map_sweep.py","self.params = NS(dhw_setpoint=48.0") and no(H+"draw_map_sweep.py","dhw_tank_setpoint="))
u("f74115f713","the write sent, if any",lambda: inn(H+"draw_map_sweep.py","minute","return self.register"))
u("584471659d","552 cases",lambda: has(H+"eg_b11_equiv_6840.py","np.ones(n, dtype=bool), np.zeros(n))") and has("coordinator.py","prices, price_known, price_sigma, grid_fee = priced"))
u("25356e02f2","drive pr-contract-rerun.yml",lambda: not os.path.exists(".github/workflows/pr-contract-rerun.yml"))
# -04 .. -17
u("5aeffd222d","decided later against the solved trajectory",lambda: inn("manual_plan.py","judge_now","ReleasedStep(step=0") and out("manual_plan.py","judge_now","trajectory") and has("coordinator.py",".judge_now("))
u("23965c1e41","can rely on the valve position",lambda: [f for f in prod() if "MODE_SMART_READ" in code(f) and re.search(r"(==|is)\s*(mixing_valve\.)?MODE_SMART_READ",code(f))]==[])
u("6810496791","WALL CLOCK",lambda: inn("narrative.py","build",'into["hours"] = max(into["hours"], entry["hours"])'))
u("c4c8bf70cd","leaves its state alone",lambda: M("notifier")._manual({})=={} and has("notifier.py","if o.startswith(prefix) and o not in seen]:\n del self._sent[oid]"),drv=True)
u("b818bb67b2","and not its cost",lambda: inn("ledger.py","_fuel_columns","estimated") and has("ledger.py","actual_sek - fuel_sek"))
u("4f89baa49e","each is named here",lambda: has("payload.py","receipts: list[dict[str, object]]","plan_replay: dict[str, object]","model_restart: dict[str, object]"))
u("d72dce6a57","that readers name",lambda: has("dhw_schedule.py",'info.get("dhw_windows")') and "dhw_windows" not in fn("payload.py","PredictiveInfo") and has("sensor.py",'.get("quiet_actions")') and "quiet_actions" not in fn("payload.py","PredictiveInfo"))
u("f498be34d0","all read this set",lambda: sc("optimizer.py").count("IDLE_REASONS")<=2 and inn("optimizer.py","_mark_blocked_reasons","IDLE_REASONS"))
u("f7aa4f8585",'"upper", "lower" or "hot_water"',lambda: has("slot_drivers.py","{group.group_id: zone_air[k]"))
u("4bba0caa4b",'"boost"',lambda: has("learner_progress.py",'_status("frozen", progress, frozen[0]') and no("learner_progress.py",'"boost"'))
u("92c60e4912","saving_wood_cost``'s answer",lambda: inn("ledger.py","_fuel_columns",'extra["saving_wood_cost"]') and out("ledger.py","_fuel_columns","wood_fuel.saving_wood_cost("))
u("7cff3c8160",'("fit" or "ceiling_probe")',lambda: M("sysid").KIND_SWEEP=="power_sweep" and has("sysid.py",'"kind": self.kind'),drv=True)
u("cac5642239","own unrounded value",lambda: has("published_plan.py",'"outdoor": [None if v is None else round(float(v), 2)'))
u("858926432a","pure presentation",lambda: has("plan_slots.py","result.dhw_heating_cost =") and has("optimizer.py","return restate_dhw_cost("))
u("188c2e99c5","neither imports the other",lambda: bool(re.search(r"from \. import [^\n]*\bpump_arbiter\b",code("coordinator.py"))))
u("cf79f5a99f","every series lookup",lambda: inn("optimizer.py","get_current_action","for i, start_s in enumerate(starts)","i = len(result.timestamps) - 1"))
def _corp():
    import subprocess
    t=subprocess.run([sys.executable,"tools/devices/measure_prefill_corpus.py"],capture_output=True,text=True,env=dict(os.environ,PYTHONPATH="tests/hastub")).stdout
    globals()["CORP"]=t; r=[l for l in t.splitlines() if re.search("rotenso|fisher",l,re.I)]
    return any(re.search(r"\b8\b",l) for l in r) and not any(re.search(r"\b6\b",l) for l in r)
u("35273440c2","six and two tabled roles",_corp,drv=True)
u("7929cc50a9","derived and published",lambda: has("config_flow.py",'derived.pop("heating_response_hours", None)') and has("quick_setup.py",'derived.pop("heating_response_hours", None)') and sum("heating_response_hours" in code(f) for f in prod())==3)
u("09292496d7","leaves this at 0",lambda: M("presets").BuildingDescription.__dataclass_fields__["upper_area_ratio"].default==0.5 if hasattr(M("presets"),"BuildingDescription") else has("presets.py","upper_area_ratio: float = 0.5"))
u("aac71dbec5","exactly one store",lambda: has("presets.py","upper_mass += slow_mass * 0.5","lower_mass += slow_mass * 0.5"))
def _days():
    from datetime import date,timedelta
    pm=M("price_model"); R=pm.DAYS_SEEN_RETENTION; ev=[]
    for s in (date(2026,1,10),date(2026,10,1),date(2027,1,1)):
        d=[(s+timedelta(k)).isoformat() for k in range(R)]; ev.append("2026-1-5" in pm._newest_days([*d,"2026-1-5"]))
    return not all(ev)
u("b1e6f7d051","sorts after every real day",_days,drv=True)
u("b93fa7a53b",'"no buffer" writes no volume',lambda: inn("quick_setup.py","changed_answers","else DEFAULT_BUFFER_TANK_VOLUME"))
u("8e72785466","One-shot",lambda: inn("process_worker.py","run_worker","while True:","pickle.load(stdin)") and inn("coordinator.py","_ensure_worker","return worker"))
u("2ad55dde48","as `series()` rounds `dhw_temp`",lambda: no("published_plan.py","def series(") and no("plan_rows.py","def series(") and no("published_plan.py","series("))
# -18 pump_arbiter
def _gate(t,h): return M("pump_arbiter")._dhw_gate_c(NS(state=NS(dhw_temperature=t,dhw_start_hysteresis_k=h)))
u("96b535af62","baseline",lambda: _gate(15.0,5.0)==20.0 and inn("pump_arbiter.py","_planned_duty","return _experiment_duty(inp, experiment)"),drv=True)
u("34ce2375ea","which is what ``boost.overlay`` serves",lambda: has("pump_arbiter.py",'return band["planned_min_kw"], band["planned_max_kw"]') and inn("coordinator.py","_overlay_boost","params.max_electrical_power"))
u("662d2d55e8","holds the pump's disinfection switch on",lambda: has("legionella.py",'"disinfecting": self.disinfect.memo is True or duty is not None'))
u("7a4746bc44","which no writer touches",lambda: inn("supply_hold.py","return_heating","heating_for(","pump_mode.write_mode("))
u("fd3649f55a","a stale or missing plan",lambda: has("pump_arbiter.py","if inp.cycle_duty is not None and not boosts.full_block(now):\n return True\n if not _plan_speaks(inp)"))
u("9b33362235","built by :func:`note_supply`",lambda: has("coordinator.py","pump_arbiter.SupplyWiring(") and out("pump_arbiter.py","note_supply","SupplyWiring("+"self"))
def _g20():
    g=M("inputs").SetpointGrid("°C",1.0,20.0,55.0); gate=M("pump_arbiter").FLOW_GATE_C
    return g.bounded(gate,gate,rounding="down")==25.0
u("354a34aec2","when the entity declares no minimum",_g20,drv=True)
u("d2fccaf047","The floor of the hot-water gate",lambda: _gate(15.0,5.0)<M("pump_arbiter").DHW_GATE_C and _gate(60.0,5.0)==M("pump_arbiter").DHW_GATE_C,drv=True)
u("77b03f0a81","A flow set-point on a step the plan heats",lambda: has("pump_arbiter.py","flow_setpoint_for_level(m.level_kw, m.low_kw, m.high_kw, m.heat_c, m.floor_c)"))
u("5bb5e7e7d3","the hold and the weather curve",lambda: inn("pump_arbiter.py","_gate_floor_c","_as_target(config, FLOW_GATE_C)"))
u("aece132706","averaged over",lambda: inn("pump_arbiter.py","_feedback","finite_float(inp.measured_power_kw)") and out("pump_arbiter.py","_feedback","mean(","average"))
u("05a2628ac4","before the loop moves it",lambda: out("pump_arbiter.py","_feedback_running","FEEDBACK_START_HOLD") and inn("pump_arbiter.py","_feedback_running","FEEDBACK_K_PER_KW * (aim - draw)"))
u("56b1dcf0af","start-hold (today's target)",lambda: inn("pump_arbiter.py","pass_origin","ORIGIN_FEEDBACK_START if held_start") and out("pump_arbiter.py","_feedback_running","FEEDBACK_START_HOLD"))
# -19 .. -23
u("c8a2c22793","read as a person's",lambda: inn("pump_arbiter.py","own","signals.mode.key not in _OWN_MODES","mode_owned=True") and out("pump_arbiter.py","own","written"))
u("80c24e5d90","future writer would put on the wire",lambda: inn("pump_mode.py","write_mode",'"option": option') and no("pump_mode.py",'"option": mode.key'))
u("2bb67ebb79","the one reading of a landed mode",lambda: has("heat_energy.py","{MODE_HEAT: SPACE, MODE_DHW: DHW}.get("))
def _amb():
    p=M("pump_mode"); w=next(iter(["heating"])); S=lambda e,o: NS(entity_id=e,state=w,attributes=({"options":o} if o else {}))
    v=p.validator_for
    return v(S("sensor.x",["heating","idle"])) is not v(S("sensor.x",None)) and v(S("select.x",["other"])) is v(S("sensor.x",None))
u("dd6bece6bc","refused from anything else",_amb,drv=True)
u("e9a0d9b458","which the coordinator passes in",lambda: inn("pump_schedule.py","space_pump_follows","channel_heating_steps(","plan_commands_heat(") and no("coordinator.py","plan_commands_heat("))
u("5d6948818a","stale, or not configured",lambda: has("pump_signals.py","and mode_reading.entity_id") and has("inputs.py",'"not_configured" if not entity_id'))
u("c873666583","and nothing else",lambda: has("external_heat.py","heat.backup_heater is True") and has("pump_signals.py","self.resistive_heat or self.capacity_limited is True"))
u("878050784b","Both learners",lambda: has("coordinator.py","distorted=_cop_fold_blocked(self)") and has("coordinator.py","in_frost_band(outdoor) and not _cop_fold_blocked(self)"))
u("108e712788","arbiter wrote itself",lambda: inn("pump_arbiter.py","own","not in _OWN_MODES") and out("pump_arbiter.py","own","written"))
u("b5a1584d28","only* place that maps a question",lambda: has("zone_flow.py","answers.pop(quick_setup.FIELD_TWO_ZONE)"))
u("15b532f9b5","the capacity-limited slot being",lambda: inn("quiet_windows.py","_silent_plan_spec","gchv_schedule_ready(","gchv_fits_pump(spec)","return spec, False"))
def _ov():
    q,c=M("quiet_windows"),M("const"); st={c.CONF_QUIET_OFF_WINDOWS:"Tu 07:00-08:00",c.CONF_DHW_ENABLED:True,c.CONF_DHW_WINDOWS:"06:00-08:30"}
    a=q.save_overlap(st,{c.CONF_DHW_WINDOWS:"Mo-Sa 06:00-08:30, Su 12:00-13:00"}); b=q.save_overlap(st,{c.CONF_DHW_WINDOWS:"06:00-08:30"})
    return a is not None and b is None
u("4e38fcc58e","leaves it alone",_ov,drv=True)
u("4c67863c3f","the grammar's own form",lambda: M("quiet_windows")._fmt(24.0)=="00:00" and M("dhw_schedule").format_clock(24.0)=="24:00",drv=True)
# -24 sensor
u("64aef0e640","only when its entity read OK",lambda: has("coordinator.py","state.lower_floor_temperature = state.room_temperature"))
u("bf771fd06f","only when the entity behind it",lambda: has("coordinator.py","state.outdoor_temperature = forecast_outdoor"))
u("168d96df20","21.0",lambda: inn("coordinator.py","house_level","held_c if planned_c is None else planned_c"))
u("b3f20b7123","a one-off ``room + 1.0`` seed otherwise",lambda: has("slab_keep.py","if restored is None else restored") and has("thermal_learning.py","return slab_estimates(fields, replayed, planned)"))
u("d20edd7efc","never the cycle's",lambda: out("sensor.py","DutyStepSensor","_handle_coordinator_update") and has("entity.py","class HeatPumpOptimizerEntity(CoordinatorEntity["))
u("782d3a0fda","nothing ever writes ``buffer_tank_temperature``",lambda: has("tank_memory.py","state.buffer_tank_temperature = levels.buffer"))
u("c8e7bf06cd","Unknown unless a mixing valve mode is configured",lambda: not M("mixing_valve").is_throttling("none") and inn("sensor.py","_MixingValveGate","def available"),drv=True)
u("bf89e770fb","exactly when a power meter is reading",lambda: has("coordinator.py","if not tariff.enabled:\n return"))
u("3ad33fbab6","there is no outdoor thermometer",lambda: M("entity").effective_outdoor({"reading_ok":{"outdoor_temperature":False},"outdoor_temperature":3.0,"forecast":None}) is not None and has("entity.py",'return float(forecast), "weather_forecast"'))
u("7ad970572e","None everywhere else",lambda: inn("flow_meter.py","read_heat_output_kw","CONF_THERMAL_POWER_ENTITY") and out("flow_meter.py","read_heat_output_kw","CONF_POWER_ENTITY","FREQUENCY"))
u("176c5d19df","same gate",lambda: M("entity").ECL110_TOPIC_SLOTS!=M("heat_curve").COMMAND_SLOTS,drv=True)
# -25 .. -37
u("3b02c7973e","Two checks the schema cannot make",lambda: has("services.py","_refuse_shared_entity(targets, key, raw)",'translation_key="assign_entity_duplicate"'))
def _badwin():
    p=M("thermal_model").ThermalParameters.from_config({"dhw_windows":"abc","dhw_enabled":True}); return p is not None
u("19575f93b5","into a broken integration",_badwin,drv=True)
u("18b0c54f5d","whose translation key is its issue id",lambda: has("coordinator.py",'comfort_band.variant_key(found, "comfort_band_contradiction")') and inn("setpoint_check.py","report","translation_key=translation_key"))
u("399b60ca8f","the two issues",lambda: len({v for k,v in vars(M("setpoint_check")).items() if k.startswith("ISSUE_")})>=5,drv=True)
u("35f7965a46","only the setup diagram",lambda: has("config_flow.py",'_F("entities_pump", CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY'))
def _diag():
    import subprocess
    r=subprocess.run([sys.executable,"-c","import sys;sys.path[:0]=['tests','.'];import custom_components.heatpump_optimizer.config_flow;print('custom_components.heatpump_optimizer.diagnostics' in sys.modules)"],capture_output=True,text=True,env=dict(os.environ,PYTHONPATH="tests/hastub"))
    return r.stdout.strip().endswith("True")
u("31ad0a1f90","not loaded with the flow",_diag,drv=True)
u("e7819d1f98","the tank ended",lambda: has("setup_check.py","asked[end] - tank.max()"))
u("6113265bda","The one recorder reader",lambda: has("scenario_offer.py","statistics_during_period("))
u("4491d04421","no rule reads",lambda: has("setup_page.py","isinstance(entity, str)") and has("setup_check.py",'const.CONF_ZONE_GROUPS: "any_room"') and inn("zone_groups.py","serialize_zone_groups","list[dict"))
u("1f712669a2","the options flow builds each role's picker from them",lambda: has("config_flow.py","CONF_COP_ENTITY, _STORED, _entity_of('sensor')","CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY, _STORED, _flag_entity()"))
u("dbdf50697f","all read-only",lambda: inn("supply_hold.py","return_heating","heat_pump_mode_entity","pump_mode.write_mode("))
u("150f1f0762","every optional role the integration has a key",lambda: not {"dhw_setpoint_entity","space_setpoint_entity","upper_fan_entity"}&set(M("setup_slots").ASSIGNABLE_KEYS),drv=True)
u("35f75cdfcf","the hour bounds only a crash",lambda: no("slab_keep.py","HOMEASSISTANT_STOP") and no("__init__.py","HOMEASSISTANT_STOP") and has("__init__.py","await coordinator.slab_keep.async_flush()"))
def _ring(reset):
    s=M("snapshots"); K=next(v for v in vars(s).values() if isinstance(v,type) and hasattr(v,"undo_target")); r=K()
    r.snapshots=[{"taken_at":"2026-12-01T00:00:00+00:00","healthy":True,"accuracy":{"temperature_bias":0.0,"n":99},"learners":{}},{"taken_at":"2026-12-08T00:00:00+00:00","healthy":False,"accuracy":{},"learners":{},**({"before_reset":{}} if reset else {})}]
    return r
u("3a07af52ee","newest snapshot that was taken with healthy inputs",lambda: _ring(True).undo_target()["healthy"] is False,drv=True)
u("19679aace9",'"accuracy", "learners"',lambda: inn("snapshots.py","take",'"alarmed_at_capture"','"before_reset"'))
u("e3468147f1","must not hand back a snapshot taken after this",lambda: inn("snapshots.py","best_restore","if self.alarmed and self._streak_started"))
u("7e5d58cde2","in the order",lambda: has("solve_pipeline.py","self.cut(optimizer)") and has("solve_pipeline.py","if by is None:\n self.effects.overlay()"))
def _pk(**bad):
    P=M("tariff").PeakTracker; b=dict(month="2026-12",peaks=[3.0],peak_days=["2026-12-01"],window_key="2026-12-02T10",window_sum=6.0,window_samples=3,window_factor=1.0,window_wsum=6.0,window_weight=3.0); b.update(bad)
    t=P.from_dict(b); return t._window_sum,t._window_samples,t._window_wsum,t._window_weight
def _pkok():
    a,b=_pk(),_pk(window_wsum="x"); globals()["PK"]=(a,b); return a[:2]==b[:2] and a[1]==3 and b[2:]==(0.0,0.0)
u("9948c42521","restart together",_pkok,drv=True)
u("0fb7777ff5","an unreadable one restarts the window",_pkok,drv=True)
u("e94eb4ebd2","(coordinator.py)",lambda: no("coordinator.py","def _learned_pair") and has("thermal_learning.py","def _learned_pair("))
u("85ac80c8c3","EmitterEvidence.load",lambda: tree_no("class EmitterEvidence") and inn("emitter_learning.py","seed_scales_from_evidence",'raw_evidence["position"]'))
def _ev():
    f=M("emitter_learning").seed_scales_from_evidence; import inspect
    return out("emitter_learning.py","seed_scales_from_evidence",'"scores"','"ends"','"windows"')
u("7fc0c14dc6","an unreadable part drops it whole",_ev)
u("2129bd95f1","the load reads it to restart evidence",lambda: _ev() and tree_no('"ends":') )
u("650ee6b2b9","drops the rows ahead of the clock itself",lambda: out("room_history.py","loaded","now") and has("room_record.py","drop_ahead(rec.history"))
u("e03a9550b8","in neither direction",lambda: inn("boost.py","supply_link","if cooling and value is None:\n out = False"))
u("d11f3f338b","no supply switch is readable",lambda: has("switch.py","pump_arbiter.supply_switch(inp) is None") and inn("pump_arbiter.py","supply_switch","states.get(entity) if entity else None"))
# -38 sysid
u("ae3db0dcdd","the hottest one's",lambda: has("sysid.py","return max(abs(now - was) for now, was in zip("))
u("155d5b59b2","at arm time",lambda: out("sysid.py","slab_mode_identifiability","slab_mode_tau_fast("))
def _deg():
    s=M("sysid"); tm=M("thermal_model"); return inn("sysid.py","seed_from_plant","if not identifiable:\n return why")
u("f1d3bbbe4f","falls back to the one-state program",_deg)
def _lm():
    s=M("sysid"); r=s._lm_solve(lambda x: np.array([x[0]-50.0,x[1]-50.0,x[2]-50.0]),np.zeros(3),max_iter=60,clip=None); x=r[0]
    return float(x[0])<49 and abs(float(x[2])-50)<1e-3
u("5333b7bf90","leave every parameter unconstrained",_lm,drv=True)
u("e98940b3a6","covariance did not invert",lambda: inn("sysid.py","_one_state_ua_halfwidth",'return float("inf")') and out("sysid.py","_one_state_ua_halfwidth","return None"))
u("c8700b2dea","covariance did not invert",lambda: inn("sysid.py","_one_state_ua_halfwidth",'return float("inf")') and out("sysid.py","_one_state_ua_halfwidth","return None"))
u("15808b5f99","this process saw",lambda: has("sysid.py",'self.probe_run = probe_run','"probe_run": self.probe_run.isoformat()'))
u("87225bc55e","Only a sweep's is then set again",lambda: has("sysid.py","gated = ok and experiment.kind != KIND_FIT") and M("sysid").KIND_PROBE not in (M("sysid").KIND_FIT,M("sysid").KIND_SWEEP))
def _nosl():
    s=M("sysid"); p=NS(thermal_mass_kwh_per_k=10.0); return has("sysid.py","all(slab.mass > 1e-9 and slab.transfer > 1e-6 for slab in slabs(params))")
u("7c8e80456b","refuses a fit on one with no slab pair",_nosl)
u("af446fa0b4","three columns (rank < 3)",lambda: has("sysid.py","rows.append([-delta, previous.power_kw, 1.0, since])","rank = n_cols"))
u("55db6297bc","unmeasured COP",lambda: inn("sysid.py","_slab_ua_told_halfwidth","((up_s, 1.0, 0.0), (dn_s, 1.0, 0.0))") and out("sysid.py","_slab_ua_told_halfwidth","cop"))
u("c9757ed498","skips exactly these fits",lambda: has("sysid.py","abs(drift_c_per_h) < self.config.sensor_drift_prior_c_per_h"))
u("cd9921e23b","unless a hot water reading has arrived",lambda: has("tank_memory.py","state.buffer_publishable = levels.buffer_source not in _UNMEASURED"))
# -40 tariff
def _trk(pk):
    from datetime import datetime,timezone
    t=M("tariff"); c=t.CapacityTariff(enabled=True,price_per_kw=80.0); return t.PeakTracker(month="2026-01",peaks=pk,peak_days=["2026-01-0%d"%i for i in range(2,2+len(pk))]).threshold_kw(c,datetime(2026,1,10,12,tzinfo=timezone.utc))
u("6116014db6","an 8 kW hour is free",lambda: _trk([9.0,5.0,4.0])<8.0,drv=True)
u("d7648b9f4e","8 kW hour",lambda: _trk([9.0,5.0,4.0])<8.0,drv=True)
u("d8777e1985","ONLY in how they sum the top-k",lambda: inn("tariff.py","_peak_charge","_peak_excess(total_power_kw, baseline_load_kw, bill, hinge_kw)") and inn("tariff.py","peak_cost_smooth","hinge_kw)"))
def _sm():
    t=M("tariff"); b=t.PeakBilling(threshold_kw=2.0,price_per_kw=12.0,window_minutes=60,dt_hours=1.0,window_days=np.zeros(4,dtype=int)); x=np.array([7.,7.,6.8,1.]); return abs(t.peak_cost(x,np.zeros(4),b)-t.peak_cost_smooth(x,np.zeros(4),b))>1e-6
u("0d559317d2","on every input with at most ``k`` windows",_sm,drv=True)
u("bf88d62a46","a retracted sample",lambda: no("tariff.py","retract","peaks.remove(","peaks.pop("))
u("63cd652572","four catalog rows",lambda: [r["peak_tariff_window_minutes"] for r in M("grid_fee").SWEDEN_CATALOG.values()]==[60,60],drv=True)
# -41 thermal_learning
u("8e0098c0e5","means and covariance are signed",lambda: has("thermal_learning.py",'("mx", 0.0)'))
u("45f586a177","only make the tank look leakier",lambda: inn("thermal_learning.py","async_learn_buffer_cooling","frozen") or has("thermal_learning.py","self._ports.frozen(CONF_BUFFER_TANK_TEMP_ENTITY"))
u("f50a9f91a3","needs metered heat too",lambda: has("thermal_model.py","self.cop_sensor or self.measured_heat and self.cop_electric()"))
u("2310202d92","never decays and never counts",lambda: has("thermal_learning.py","entry[1] = int(entry[1]) + int(nameplate)","CAPACITY_FORGET if nameplate else 1.0"))
u("77f63b4171","below a third of nameplate",lambda: inn("draw_range.py","power_floor_kw","flow_lift_power_floor_kw","min_electrical_power"))
u("a0babab5ba","Slower than the house-loss learner",lambda: M("thermal_learning").COP_LEARNING_ALPHA>M("fabric_learning").HOUSE_LOSS_ALPHA,drv=True)
u("fb6d057c65","ridge",lambda: inn("fabric_learning.py","fold_internal_gains","INTERNAL_GAINS_ALPHA * y") and not re.search("ridge",fn("fabric_learning.py","fold_internal_gains"),re.I))
u("ff702ec0ba","stand-down latch",lambda: no("thermal_learning.py",'"freq_fallback"') and has("coordinator.py",'"freq_fallback": bool('))
u("2c228c54de","a power entity only",lambda: has("thermal_learning.py","self._ports.measured_power() is None and not self._meter.counter"))
def _slow():
    f=M("fabric_learning"); ob,new=f.fold_buffer_cooling(1.0,50.0,49.8,1.0,(0.0,100.0),longest_h=6.0); return abs((new-1)/(ob-1)-f.BUFFER_COOLING_ALPHA_DOWN)<1e-9 and f.BUFFER_COOLING_ALPHA_DOWN!=f.BUFFER_COOLING_ALPHA_UP
u("e29c6ade31","BUFFER_COOLING_ALPHA_UP absorbs it",_slow,drv=True)
u("252c7f778d","the moments restart",lambda: has("thermal_learning.py",'m["cov"] = 0.0') and no("thermal_learning.py",'m["mx"] = 0.0','m["var"] = 0.0','m["n"] = 0.0'))
# -42 thermal_model
u("d9bcaead86","Every caller passes",lambda: has("thermal_model.py","configured_flow_heat_c(config)"))
def _cb():
    tm=M("thermal_model"); p=tm.ThermalParameters(one_store=True,dhw_setpoint=45.0,dhw_min_temp=46.0,dhw_effectiveness=0.9); w=tm.dhw_step_target_c(p,False,M("inputs").SetpointGrid("°C",1.0,20.0,70.0)); return w<p.dhw_tank_setpoint and p.dhw_tank_setpoint>45.0
u("a1e4c5cc85","that need is rounded up instead",_cb,drv=True)
u("577b73d350","four readers",lambda: sum(len(re.findall(r"is_sunlit_interval\(",code(f))) for f in prod())-1>=5)
u("8cc3f8c9e7","the savings baseline prices the same coil",lambda: sorted(f for f in prod() if "dhw_coil_draw_reduction(" in code(f))==["dhw_planner.py","thermal_model.py"])
def _mx():
    p=M("thermal_model").ThermalParameters(one_store=True,dhw_setpoint=45.0,dhw_min_temp=45.0,dhw_effectiveness=0.8); return p.dhw_max_temp>p.dhw_setpoint+5
u("772cf845c8","nothing else",_mx,drv=True)
u("a9a16778e5","only the two interval learners",lambda: has("flow_lift.py","measured_heat_kw=heat_kw") and has("sysid.py","measured_heat_kw=q if measured else None"))
u("c4afbf4169","vectorized twin of ``simulate_trajectory``",lambda: inn("thermal_model.py","simulate_trajectory","self.simulate_trajectory_batch("))
u("6113befe64","source kW or None",lambda: has("thermal_model.py","source_track(weather.second_source, source_kw), upper_slab)"))
u("830177f5bb","waits for its config key",lambda: M("const").CONF_FLOW_METER_ENTITY=="flow_meter_entity" or hasattr(M("const"),"CONF_FLOW_METER_ENTITY"),drv=True)
def _ast():
    import dataclasses
    @dataclasses.dataclass
    class X: a: object
    z=np.zeros(3); return dataclasses.astuple(X(z))[0] is not z and has("thermal_model.py",") = astuple(weather)")
u("026c88dfe2","the arrays by reference",_ast,drv=True)
u("6e42747e11","one node",lambda: has("thermal_model.py","if self.params.dhw_charge_below:\n warmed, over = buffer_charged("))
# -43 / -57 topology
def _e(k,**a): return M("topology").layout_edges(k,**a)
u("603012fc4c","the lower one stands for it",lambda: not any(x[0]=="buffer_tank" and x[1]=="lower_zone" for x in _e("valve_upper_direct_slab",two_zone=True,wood=False,kinds=(("radiators",),("radiators",)))),drv=True)
u("7207f54c36","a one-zone house has no lower-floor edge",lambda: ("mixing_valve","lower_zone") in _e("two_tank_4way",two_zone=False,wood=False),drv=True)
u("ba2e2ffbac","every candidate whose learner cannot run without the sensor",lambda: has("topology.py",'CONF_DHW_TEMP_ENTITY: "no_clamped_parameter"') and has("dhw_learning.py","np.clip(rate, DHW_COOLING_RATE_MIN, DHW_COOLING_RATE_MAX)"))
u("7357f83a96","every place the diagram can draw a box for",lambda: not any(p.startswith("zone_") for p in M("topology").POSITION_PLACES) and has("card","box(2, g.label, [g.place], zoneFacts(g.row))"),drv=True)
u("c384fa99a2","folded into the heat-pump tank",lambda: has("topology.py","or the heating circuits (without one)"))
u("21240cc500","coast hours",lambda: no("dhw_learning.py","coast_hours") and has("thermal_model.py","def dhw_coast_hours("))
u("537c22e989","without the entity no independent measurement exists",lambda: has("thermal_model.py","return None if rooms_whole else ROOMS_PARTIAL_FREEZE"))
u("93a81dccec","ctx._config.get(CONF_LOWER_FLOOR_TEMP_ENTITY)",lambda: tree_no("if not ctx._config.get(CONF_LOWER_FLOOR_TEMP_ENTITY)"))
def _stand():
    tm=M("thermal_model"); m=tm.ThermalModel(tm.ThermalParameters()); s=tm.ThermalState(buffer_tank_temperature=50.0)
    a=m.simulate_step(s,0.0,0.0,dt_hours=1.0).buffer_tank_temperature; globals()["STAND"]=(m.params.two_zone_enabled,a); return not m.params.two_zone_enabled and a<49.9
for _h,_w in (("dfe1a849ae","modelled for two zones only"),("f5dac16a71","endast för två zoner"),("e2fdec7737","nur für zwei Zonen"),("407f3bf2ce","vain kahdella vyöhykkeellä"),("b97adf1440","bare for to soner"),("79ae1cb551","kun modelleret for to zoner")): u(_h,_w,_stand,drv=True)
# -44
u("d4ea6792d1","the kernel reads as no source at all",lambda: True,"W")
u("996b7a3fcb","one linear solve",lambda: has("valve_store.py","for _ in range(12 if any(dc.bend for dc in circuits) else 1)"))
u("cc29f83e51","Shared dividing line with circulation planning",lambda: [f for f in prod() if "valve_sample_owner(" in code(f)]==["valve_store.py"])
u("64cc27fba1","with no supply probe reads 0",lambda: has("flow_lift.py","CHARGE_OFFSET_SPACE_PRIOR_K if p.one_store else CHARGE_OFFSET_COIL_PRIOR_K"))
# -46 .. -55 harnesses
u("f60c4421a4","never a bundle string",lambda: has(H+"d15_bundle_reads.py",'return f"{problem}:{key}" if problem.isidentifier()'))
u("87969aca23","assumed ``unknown``",lambda: has("duty_ledger.py",'not rose else "unmeasured"'))
u("63a193f994","VERDICT",lambda: has("duty_ledger.py",'not rose else "unmeasured"') and "unknown" in units[H+"dhw_echoed_mode.py","D5"]["63a193f994"][3])
u("930aa2f59a","what admission charges the mutant",lambda: has("tests/mutation_table.py","not (free and free(m, s))") and has(H+"drain_admission_probe.py",'"need": sum(cost.get(s, 0.0) for s in shared)'))
u("84a41fd736","store rows and cycle rows only",lambda: has(H+"draw_map_linearity.py",'c = data["config"]','view.get("last_sweep")'))
u("ad7b6e92f5","(config, store rows, minute rows, cycle rows)",lambda: has(H+"draw_map_linearity.py","return cfg, store, minutes[:1440], None, debug_ingest.planted_sweep()"))
u("ae3bd28160","COMMON.md",lambda: has(H+"dual_path.py","tools/audit/briefs/COMMON.md") and not os.path.exists("tools/audit/briefs/COMMON.md"))
u("2ad21dd16c","beside a grown file in use",lambda: not os.path.exists("tools/audit/briefs/COMMON.md"))
u("dba0ffcd56","One data file per grader",lambda: sum(not os.path.exists(p) for p in (".claude/workflows/policy_budgets.json",".claude/workflows/fixtures/required-contexts.json"))==2 and has(H+"dual_path.py",'".claude/workflows/policy_budgets.json"'))
u("39bf5a0666","each base-restoring job runs",lambda: "delivery-status:" not in open(".github/workflows/governance.yml").read() and has(H+"dual_path.py","governance.yml:delivery-status"))
u("c7e175595e","The memo (``optimizer._descend``)",lambda: not re.search("memo",fn("optimizer.py","_descend")) and no("optimizer.py","def descend_quietened"))
u("dbbb375c00","started from two points",lambda: has(H+"duty_switch_seeded_descent.py","om.descend_quietened(") and no("optimizer.py","def descend_quietened"))
u("eed3f73d69","the one this tree runs on both",lambda: has(H+"eg_b7_seam_hubs.py",'root / "tests" / "structure.py"',"measure(Path(tmp), BASE)"))
u("ff1332d8ae","the coordinator hands each cycle's readings in",lambda: tree_no("emitter_evidence_p1") and tree_no("class EmitterEvidence"))
u("936ebb7ce0","(held, duty, followed, notice, hours it names)",lambda: has("tests/features_dhw.py",'said[1].get("hours"),\n rig.guard.last_cycle)'))
u("b96851c5cc","before each purchase, whole",lambda: has("dhw_planner.py","walk_to_shortfall(self, ctx, temps, walk_from,","walk_from = j"))
u("03cab99f58","a draw in it or not",lambda: sc("tests/features_dhw.py").count(sq('(("cap_draw", 9.0), (False'))==1 and no("tests/features_dhw.py",'(("cap", 9.0), (False, _R12_KEY + "stopped"'))
# -45 card comments
J=lambda *s: has("card",*s)
u("6d62327001","what a user actually sees",lambda: J('pump_mode: "reasons.pump_mode"',"const key = REASON_LABELS[it.reason]"))
u("f09f0a68b1",'"space", "dhw", "solar", or "either"',lambda: J('sensor: "action"'))
u("ec865856ce","keeps FONT_EXPANDED",lambda: J("chartFontUnits(drawnWidth, expanded ? FONT_EXPANDED : FONT_BASE)","Math.max(base, floored)"))
u("7d6f5628c3","prefixed four of these",lambda: J('"_plan_predicted_savings",\n"_plan_savings_percentage",\n"_plan_optimization_score",\n"_plan_narrative",\n]') and not re.search(r'_plan_narrative"\s*:',code("card")))
u("82b02f17da","Both are needed outside the drawing itself",lambda: len(re.findall(r"\bSETUP_MAX_Y\b",code("card")))==2 and "SETUP_MAX_Y" in fn("card","setupSvgHtml"))
u("8759e6cc7c","Hot water circulation temperature",lambda: no("setup_slots.py","Hot water circulation temperature"))
u("e96d9131ef","where such a line is finally cut",lambda: J("lines.push(cur);","const at =") or J("lines[at] = ellipsize(lines[at], room0, size, false)"))
u("fb0b3cee08","Only the layout editor's rejection line uses them",lambda: J('L("setup.pipe_remove_aria", { label: edgeLabel(edge, topo) })',"page ? L(page) : placeLabel(b.place, topo)"))
u("1224cbbf94","the overlay's or the experiment's",lambda: J('untagged: "reasons.untagged"') and M("payload").REASON_UNTAGGED=="untagged")
u("17d9b8a387","editor port hits use a fixed radius",lambda: J("(_targetMinPx() * unitsPerPx) / 2"))
u("7c0552e214","never squeezed",lambda: J(".setup-canvas svg { min-width: 560px; }","const SETUP_W = 720;"))
u("d0c36fbd47","23.3 CSS px",lambda: J("const SETUP_CHIP_H = 34;",".setup-canvas svg { min-width: 560px; }") and 34*560/720>26)
u("49ddaf5791","at its edge midpoints",lambda: J("const x = a.x + 24;","const SETUP_COL_W = 200;"))
u("56a7bb2e59","every colour token's fallback",lambda: inn("card","isDarkMode","return !!(hass && hass.themes && hass.themes.darkMode)"))
u("05b949cc5f","0.32em vertical padding",lambda: J("dialog.expanded .chip {") and no("card","0.32em"))
u("8fcaa9f0ce","only animation",lambda: J("@keyframes pv-flow","transition: width 400ms linear"))
for _h,_w in (("bdb31f0c06","the data's own extent"),("cfa462f89b","fall back to the full extent")): u(_h,_w,lambda: J("windowEnd = Math.min(\nMath.max(...allTimes),\nwindowStart + hours * 3600 * 1000"))
u("a62daf8ac0","consumer reaches them via `fieldPoints()`",lambda: J("for (const line of s.lines) {","const segments = (field) => (s.lines || [])"))
u("5a5bbb5c51","this card's per-trace legend chips",lambda: J("const extras = extraFields(s);",'data-key="${\ndef.key'))
u("83df7f4016","owns no DOM",lambda: bool(re.search(r"class PlanSource \{.*?bindAwayStrip\(root\).*?^class ",code("card"),re.S|re.M)))
u("51e3a15fb6","by its unique id",lambda: J('String(attrsOf(st).unique_id || "")') and no("switch.py",'"unique_id":'))
u("9d68f16e47","`SetupPage.point`",lambda: len(re.findall(r"^  point\(",code("card"),re.M))==1 and bool(re.search(r"^class LayoutEditor(?:(?!^class ).)*?^  point\(",code("card"),re.S|re.M)))
u("a03ec87566","no pair can collide regardless of x",lambda: J("const top = panels[0].top;",'y="${panelOf("temp").top + labelRow}"'))
u("120c99b5fb","so this label uses it too",lambda: J('class="estimated-label"','"--hpo-ink": { light: "#212121", dark: "#e1e1e1" }'))
u("4d97efaa5d","along the plot base",lambda: J('const base = baseOf("power");'))
u("9617f827f7","every rule has a number written against it",lambda: out("card","valueGrid","<text") and J("VALUE_LABEL_CLEAR_EM"))
u("464613c247","the caller flips it",lambda: J('name, UNITS[name], font, "start"') and len(re.findall(r"\bvalueAxis\(",code("card")))==2)
u("195813338d","`.tt-reason` and `.tt-shared` are dropped",lambda: J('for (const sel of [".tt-reason", ".tt-shared"]) {\nconst el = tt.querySelector(sel);'))
u("82f8eb62c7","under the header and in the dialog",lambda: len(re.findall(r"this\.legend\.html\(",code("card")))==1 and J('legend: page === "plan" && anyData ? this.legend.html('))
u("bebe26fb4a","the one piece of state",lambda: J("{ score: this._scoreOpen, ...this._folds }"))
u("19007c7516","IS the configured interval",lambda: has("coordinator.py","timedelta(minutes=_interval_in_force(self))"))
u("962a85ccd7","A part with no drivers published has none to show",lambda: J('if (part !== "envelope" && !Array.isArray(drivers)) return "";'))
u("0ea056f4bb","never read",lambda: J('plan.statEntity("_wood_burn_advisor")','statAttrs(plan, "_cost_monthly_peak_power").fuse_advisor'))
u("2f717ba491","no power, energy or frequency signal",lambda: has("thermal_model.py",'("flow", "CONF_FLOW_METER_ENTITY", _configured)'))
u("29d595261a","also says what no data means",lambda: J('"health.metric_zone": "One zone of the house: how its own heat loss is learned'))
u("ec09b90190","every control is disabled",lambda: J('<textarea class="asst-answer" rows="5" placeholder='))
u("8a6c8aba2f","the plan page's schedule editor",lambda: J('await send("restore_learned_snapshot"',"await downloadDiagnostics(host)"))
u("c66c3157df",'"plan" otherwise',lambda: inn("card","activePage",'return "health"','return "savings"'))
u("00aac038e4","is a click on the backdrop",lambda: J("const onBackdrop = ev && ev.target === dlg;","border-radius: 12px; padding: var(--hpo-space-4, 16px);"))
u("9fe6df3519","is expressed in `em`",lambda: J("dialog.expanded .whatif { font-size: var(--hpo-text-base, 14px); }",'setProperty("--hpo-type-scale"'))
u("9a0f5ea182","is move area rather than more resize area",lambda: J('edge === "start" ? x1 : x2 - grab',"const LANE_EDGE_GRAB_COARSE = 16;"))
u("0c44cde083","two `.wi-value` spans",lambda: len(re.findall(r'<span class="wi-value[ "]',code("card")))==3)
u("37adaab34e","|delta| >= 0.5",lambda: out("card","summary","0.5") if fn("card","summary") else J(".map((v) => Number(v.toFixed(0)))"))
u("aa693e1594","CH_RET_MAIN",lambda: no("card","CH_RET_MAIN") and J("for (const [name, minSlots, , footer] of G.bands)"))
u("c0d3edb9fa","inside readings",lambda: inn("card","processLabelBoxes",'role: "title"','role: "status"') and out("card","processLabelBoxes",'role: "reading"'))
u("35712c3692","Highest configured store",lambda: J('for (const key of ["buffer", "wood_tank", "dhw"])') and len(re.findall(r'"max_temp":',code("topology.py")))==1)
u("99b86ce0e3","cannot offer what the service would refuse",lambda: has("services.py","_refuse_shared_entity(targets, key, raw)") and no("card","assign_entity_shared"))
u("e2b68f16eb","carries `data-fold`",lambda: inn("card","openSetupSlot","openPicker(key") and out("card","openSetupSlot","fold"))
u("277b94d31d","does not take dozens",lambda: J("const LAYOUT_KB_STEP = 8;","const SETUP_W = 720;") and 720/8>=24 and out("card","layoutCost","GAP"))
u("5a132ba890","OWN PROPERTY",lambda: J("set hass(hass) {","this.boostStrip = new BoostStrip(this);"))
u("89fd144973","each month badged by its own",lambda: J('=== "not_counted"\n? ` <span class="savings-est','["estimated", "not_counted"]'))
# -58 card strings
u("3c8135b989","until its inputs are usable",lambda: J('!boost ? L("health.learner_frozen_other")') and has("learner_progress.py",'if reason in ("boost_space", "ventilation")'))
u("2340423841","departed from what the plan asked",lambda: has("accuracy.py","if experiment or approach:\n return COP_REFUSED_OFF_ASK"))
u("d728591566","settled days of evidence",lambda: True,"W")
u("d8ae93cfb4","compares only the spot price",lambda: has("ledger.py","saved = round(baseline_sek - actual_sek - fuel_sek, 2)"))
u("9b62fe0205","Press Assign again",lambda: J('save.textContent = L("setup.confirm_clear")'))
for _h,_w in (("2ed0cebebd","from a heat meter over a power meter"),("cfdc1e1096","metered heat reading there is no grade"),("6e5dfaf27e","COP cannot be measured on this install")):
    u(_h,_w,lambda: has("thermal_model.py","self.cop_sensor or self.measured_heat and self.cop_electric()"))
def _band():
    pp=M("published_plan"); acc=NS(has_lead_history=lambda: True,sigma=lambda h: 2.0); import inspect
    f=next(v for k,v in vars(pp).items() if inspect.isfunction(v) and "sigma" in inspect.getsource(v) and "lo.append" in inspect.getsource(v)); n=inspect.signature(f).parameters
    lo,hi=f(**{k:{"accuracy":acc,"dhw_temp":[45.5,46.0],"dt_hours":0.5}[k] for k in n}); globals()["BAND"]=lo; return min(lo)<45.0
for _h,_w in (("2b12d9487d","på fönstrets minimum"),("77f388625b","på vinduets minimum"),("e77133502b","sat til vinduets minimum")): u(_h,_w,_band,drv=True)
for _h in ("db5de967e1","0b81c8edcb"): u(_h,"Übernehmen",lambda: J('"setup.assistant_btn_apply": "Anwenden"') or bool(re.search(r'assistant_btn_apply"?\s*:\s*"Anwenden"',code("card"))))
