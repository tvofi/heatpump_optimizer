Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# patch-brc-dead-tests-820242c6

Model: opus because it judges which old checks still state a truth about the new engine
Decision: the test repair of Batch R + Combi, taken over as a patch by its builder.

tvofi/heatpump_optimizer. Full history (`git fetch --unshallow --tags origin`). Head: 820242c65bb0f6e8631a0d9b985768e3d2442776 (refs/heads/handoff/r12-batch-r-combi, frozen); its base is a5b4956115a9a399e00bf0a157b2f22779569653. The batch removed production functions that tests and harnesses still call, so scripts crash: tests/features_plan.py stops at line 3311 (`optimizer._at_exo`), tests/guard_pins.py calls at least nine more. The list below is by a name search; false hits are possible (`_step_buffer_refused` and `_step_wood_refused` are still instance attributes).

For each use: what truth does the check state (read the base and the commit that added it)? Does that truth still hold for the new engine, and where does the behaviour live now? Then rewrite the check on the new code so that it fails when the behaviour is broken (show one mutant per rewritten check), or, only if the behaviour itself is gone on purpose, remove it and say why. If a check, once rewritten, fails because the product is wrong, leave the product alone and report it as a finding with a number: that is the most valuable result. Never weaken an expected value to make it pass. Harnesses under dev/audit/harnesses: repair where a call maps plainly to the new code, else make them refuse with one clear line; the two under tests (doc_claims, entities) are meant and stay.
Change tests/ and dev/audit/harnesses/ only. Then run whole, side by side: tests/features_plan.py, tests/guard_pins.py, tests/features_model.py, tests/harness_headers.py, tests/structure.py, tests/closure.py no-copies; loop until no script ends in a traceback. PYTHONPATH=tests/hastub.

Publish early and often to refs/heads/probe/pre-t-patch-brc-dead-tests: patch.diff (applies to the head above with `git apply`), RESULT.md: findings on the product first; then a table old check, truth, new check, mutant; every command with return code and last line; what was not run. First line `patch ready` or INCOMPLETE. You will not review this batch. Placeholders for home and temporary paths. Post DONE with the ref and end.

## The list

 COMBI_DHW_SPLIT ['entity']
    tests/doc_claims.py:5452 not hasattr(entity, "COMBI_DHW_SPLIT")
    tests/entities.py:7068 not hasattr(_entity_base, "COMBI_DHW_SPLIT")

 PlanLimits ['dhw_charges', 'dhw_planner:import', 'optimizer:import']
    tests/features_plan.py:11045 _cbs_rec = _dsp_om.PlanLimits(*(np.zeros(3, dtype=bool) for _ in range(3)), np.array([5.0, 4.0, 6.0]))

 _COMBI_EXCHANGE_ROUNDS ['optimizer']
    dev/audit/harnesses/r10_combi_tank.py:248 saved = optmod._COMBI_EXCHANGE_ROUNDS
    dev/audit/harnesses/r10_combi_tank.py:253 optmod._COMBI_EXCHANGE_ROUNDS = rounds
    dev/audit/harnesses/r10_combi_tank.py:263 optmod._COMBI_EXCHANGE_ROUNDS = saved
    dev/audit/harnesses/r10_combi_tank.py:329 for rounds in (optmod._COMBI_EXCHANGE_ROUNDS, 0):

 _at_exo ['optimizer']
    tests/features_plan.py:3311 _sa_exo = _sa_om._at_exo
    tests/features_plan.py:3313 _sa_mk.patch.object(_sa_om, "_at_exo", lambda exo, _price, *rest: _sa_exo(exo, None, *rest)), \
    tests/features_plan.py:7187 at_exo = _dsp_om._at_exo
    tests/features_plan.py:7189 _sa_mk.patch.object(_dsp_om, "_at_exo", at_exo if serve else lambda exo, _price, *rest: at_exo(exo, None, *res

 _coldest ['valve_store']
    tests/guard_pins.py:10542 and float(vs._coldest([22.0, 19.0])) == 19.0

 _combi_dhw_exo ['optimizer']
    dev/audit/harnesses/r10_combi_tank.py:205 exo = optmod._combi_dhw_exo(opt.model, h, shipped, draws, prior)

 _combi_flux_beside ['thermal_model']
    dev/audit/harnesses/disinfection_guarded.py:112 real_flux = TM._combi_flux_beside
    dev/audit/harnesses/disinfection_guarded.py:126 TM._combi_flux_beside = _spy_flux
    dev/audit/harnesses/disinfection_guarded.py:132 TM._combi_flux_beside = real_flux

 _combi_flux_exchange ['optimizer']
    dev/audit/harnesses/r10_combi_tank.py:218 real = optmod._combi_flux_exchange
    dev/audit/harnesses/r10_combi_tank.py:249 optmod._combi_flux_exchange = counted
    dev/audit/harnesses/r10_combi_tank.py:262 optmod._combi_flux_exchange = real
    dev/audit/harnesses/r11_honest_dhw_runs.py:379 real, build, calls = om._combi_flux_exchange, dp.DhwPlanner._build_dhw_requirements, []

 _emitter_need ['optimizer']
    tests/guard_pins.py:11506 en_rad = opt._emitter_need(tm.ThermalModel(p_rad), st_1z, 21.0, -5.0, 0.0, 0.0, 0.0, 0.25)
    tests/guard_pins.py:11512 en_multi = opt._emitter_need(m_1z, st_1z, 21.0, -5.0, 0.0, 0.0, 0.0, 0.25, house=h_2c_opt)

 _floor_demand_at_target ['optimizer']
    dev/audit/harnesses/r10_sav_null_terms.py:32 from heatpump_optimizer.optimizer import _floor_demand_at_target

 _held_flow ['valve_store']
    tests/guard_pins.py:10921 f_ds_held = vs._held_flow(p_ds, h_ds, h_ds.ua, 21.0, -5.0, (0.12, 0.08), None)

 _settled_two_zone ['valve_store']
    tests/guard_pins.py:10985 st_s_none, kw_s_none = vs._settled_two_zone(m_tz, st_tz, (-5.0, 1.0, 0.0, 0.0), None, 3.0)
    tests/guard_pins.py:10986 st_s_cap, kw_s_cap = vs._settled_two_zone(m_tz, st_tz, (-5.0, 1.0, 0.0, 0.0), dcs_high_top, 90.0)
    tests/guard_pins.py:10987 st_s_cold, kw_s_cold = vs._settled_two_zone(m_tz, st_tz, (25.0, 0.0, 0.0, 0.0), dcs_high_top, 10.0)

 _step_buffer_refused ['thermal_model.ThermalModel']
    custom_components/heatpump_optimizer/thermal_model.py:2781 self._step_buffer_refused = 0.0
    custom_components/heatpump_optimizer/thermal_model.py:3359 self._step_buffer_refused = 0.0
    custom_components/heatpump_optimizer/zone_physics.py:874 model._step_buffer_refused = refused
    custom_components/heatpump_optimizer/zone_physics.py:897 model._step_buffer_refused = refused

 _step_wood_refused ['thermal_model.ThermalModel']
    custom_components/heatpump_optimizer/thermal_model.py:2782 self._step_wood_refused = 0.0
    custom_components/heatpump_optimizer/thermal_model.py:3360 self._step_wood_refused = 0.0
    custom_components/heatpump_optimizer/zone_physics.py:950 (model._step_buffer_refused, model._step_wood_refused, model._step_source_kw, emitted_kw,
    tests/features.py:16704 losses += model._step_buffer_refused + model._step_wood_refused

 _store_short ['optimizer']
    tests/features_plan.py:11050 abs(_dsp_om._store_short(np.full(3, 50.0), 7.0, _cbs_tk) - 7.0 * 1.02) < 1e-9
    tests/features_plan.py:11051 and _dsp_om._store_short(np.full(3, 50.0), 7.0, np.array([_cbs_tk, _cbs_tk + 2.0])).tolist()
    tests/features_plan.py:11052 == [_dsp_om._store_short(np.full(3, 50.0), 7.0, _cbs_tk), 0.0])
    tests/features_plan.py:11067 batch = _dsp_om.partial(day, store_short=None if priced is None else _dsp_om._store_short)

 _substeps_and_loss ['thermal_model.ThermalModel']
    dev/audit/harnesses/thermal_parity.py:116 sub = getattr(m, "_substeps_and_loss", None)
    tests/features.py:6963 f"_substeps_and_loss gave min={min(subs)} max={max(subs)} "
    tests/guard_pins.py:11551 n_sub_stiff = tm.ThermalModel(p_stiff)._substeps_and_loss(0.0, 0.0, 0.5)[0]
    tests/guard_pins.py:11552 n_sub_norm = m_2sl._substeps_and_loss(0.0, 0.0, 0.5)[0]

 _thermostat_demand_single ['optimizer']
    tests/arch_score_head.py:81 "optimizer._thermostat_demand_single":
    tests/guard_pins.py:11501 td_neg = opt._thermostat_demand_single(m_1z, st_1z, 20.0, 20.0, 0.0, 0.0, 5000.0, 0.25, 0.5, 21.0, 5.0, slab_p
    tests/guard_pins.py:11502 td_full = opt._thermostat_demand_single(m_1z, st_1z, 21.0, -5.0, 0.0, 0.0, 0.0, 0.25, 0.5, 21.0, 5.0, slab_par
    tests/guard_pins.py:11503 td_half = opt._thermostat_demand_single(m_1z, st_1z, 21.0, -5.0, 0.0, 0.0, 0.0, 0.25, 0.5, 21.0, 5.0, slab_par

 _with_buffer_exo ['optimizer']
    dev/audit/harnesses/r10_combi_tank.py:208 weather=optmod._with_buffer_exo(optmod.WeatherSeries.from_horizon(h), exo), dt_hours=h.dt,

 batch_excess ['thermal_model:import', 'valve_store']
    tests/guard_pins.py:10585 be_none = vs.batch_excess(h_unv, lim_unv, 0.5, np.array([0.5, 0.5]), [np.array([21.0, 21.0])], 0.25)
    tests/guard_pins.py:10586 be_over = vs.batch_excess(h_unv, lim_unv, 50.0, np.array([50.0, 50.0]), [np.array([21.0, 21.0])], 0.25)
    tests/guard_pins.py:11010 be_eq = vs.batch_excess(h_unv, lim_unv, exact_kw, np.array([exact_kw]), [np.array([21.0])], 0.25)

 buffer_exo_kw ['thermal_model.WeatherSeries']
    tests/features_plan.py:9190 tuple(None if words.get(k) is None else np.asarray(words[k]).tobytes() for k in ("avail", "buffer_exo_kw")),

 combi_dhw_fraction ['heat_energy', 'optimizer.OptimizationResult', 'payload.CurrentAction']
    dev/audit/harnesses/r10_combi_tank.py:219 fraction_of = getattr(heat_energy, "combi_dhw_fraction", None)
    dev/audit/harnesses/r10_combi_tank.py:282 fraction = getattr(r, "combi_dhw_fraction", None)
    dev/audit/harnesses/r12_d2_m5_booking.py:311 combi = res.combi_dhw_fraction
    dev/audit/harnesses/r12_d2_m5_booking.py:388 pending["combi_dhw_fraction"] = combi

 combi_net_floored_kw ['thermal_model:import', 'valve_store', 'zone_physics:import']
    tests/physics_metamorphic.py:187 exo_eff = q_buf_exo if q_buf_exo >= 0.0 else float(valve_store.combi_net_floored_kw(p.dhw_store, state.buffer_

 combi_shortfall_steps ['dhw_charges', 'optimizer:import']
    tests/features_plan.py:11146 _cbs_sp_out, *_ = _cbs_dc.combi_shortfall_steps(

 combi_space_net_kw ['optimizer:import', 'thermal_model']
    dev/audit/harnesses/r10_combi_tank.py:210 return optmod.combi_space_net_kw(opt.model.params.dhw_store, temps, exo, h.dt)

 combi_tank_active ['thermal_model.ThermalParameters']
    dev/audit/harnesses/disinfection_cycle.py:173 return name,dict(on="".join(c for c,x in (("C",pp.combi_tank_active),("W",pp.dhw_coil_active)) if x),first=fir
    dev/audit/harnesses/disinfection_guarded.py:45 return held if getattr(params, "combi_tank_active", False) else held + params.buffer_tank_thermal_mass * state
    dev/audit/harnesses/disinfection_solve.py:69 combi = bool(getattr(params, "combi_tank_active", False))
    dev/audit/harnesses/disinfection_solve.py:109 "combi": bool(getattr(params, "combi_tank_active", False)), "space": keep(r.power_schedule),

 dhw_combi_tank_enabled ['thermal_model.ThermalParameters']
    custom_components/heatpump_optimizer/const.py:1109 CONF_DHW_COMBI_TANK_ENABLED: Final = "dhw_combi_tank_enabled"
    dev/audit/harnesses/disinfection_cycle.py:100 ("combi store, max outlet 57",{**FREE,"dhw_combi_tank_enabled":True,"buffer_tank_volume":300.0,"mixing_valve_m
    dev/audit/harnesses/disinfection_cycle.py:108 ("combi store",{**FREE,"dhw_combi_tank_enabled":True,"buffer_tank_volume":300.0,"mixing_valve_mode":"manual"},
    dev/audit/harnesses/disinfection_cycle.py:109 ("tank_in_tank combi store",{**FREE,"dhw_combi_tank_enabled":True,"dhw_combi_tank_type":"tank_in_tank","buffer

 dhw_split_attributes ['climate:import', 'entity', 'sensor:import']
    tests/entities.py:7069 and not hasattr(_entity_base, "dhw_split_attributes")

 emitter_delivery ['mixing_valve']
    tools/audit/classes/p2_fact_twice.py:486 if ("mixing_valve.py", "emitter_delivery") in by and ("thermal_model.py", "simulate_trajectory_batch") in by:
    tools/audit/classes/p2_fact_twice.py:487 f, s = by[("mixing_valve.py", "emitter_delivery")]
    tools/audit/classes/p2_fact_twice.py:491 checks.append(("mixing_valve.py", f, "emitter_delivery~simulate_trajectory_batch", floored == bfl,
    tools/audit/classes/p2_fact_twice.py:639 ("D2-s1-02", "F15_twin_formula", "mixing_valve.py", "emitter_delivery"),

 lift_delivery ['valve_store', 'zone_physics:import']
    tests/guard_pins.py:10570 ld_res = vs.lift_delivery(p_tz, _dc_replace(st_tz, buffer_tank_temperature=24.0), [0.5, 0.5], 0.0, 0.1, 42.0, 

 limited ['thermal_model.DhwStore']
    custom_components/heatpump_optimizer/dhw_charges.py:542 return math.ceil(DHW_LEGIONELLA_HOLD_MINUTES / 60.0 / dt) if getattr(store, "limited", False) else 0
    tests/features.py:26568 _ctile2_limited_seen["limited"] = limited
    tests/features.py:26578 _ctile2_limited_seen.get("limited") is False
    tests/features.py:26762 _ctile3_route["limited"] = limited

 recount_dhw ['dhw_planner:import', 'heat_energy']
    tests/features_model.py:16063 and not hasattr(_cr_he, "recount_dhw")

 shared_heat ['thermal_model:import', 'valve_store', 'zone_physics:import']
    tests/guard_pins.py:10136 sh_n = tc_vs.shared_heat(c_r2, 4.0, None)
    tests/guard_pins.py:10137 sh_e = tc_vs.shared_heat(c_r2, 4.0, [0.5, 0.2])

 single_valve_rates ['thermal_model:import', 'valve_store']
    tests/guard_pins.py:10533 h1_sh, _, _, _ = vs.single_valve_rates(p_sv, 50.0, [21.0], 2.0, 0.0, 0.15, 21.0, 0.25, rooms_c=(19.0,))
    tests/guard_pins.py:10534 h1_no, _, _, _ = vs.single_valve_rates(p_sv, 50.0, [21.0], 2.0, 0.0, 0.15, 21.0, 0.25, rooms_c=(24.0,))
    tests/guard_pins.py:10535 h1_src, dT_src, _, s_kw = vs.single_valve_rates(p_sv, 25.0, [21.0], 0.0, -10.0, 0.25, 21.0, 0.25, source=src_s
    tests/guard_pins.py:10537 h2_short, _, _, _ = vs.single_valve_rates(p_sv, 22.0, [21.5, 20.0], 0.0, -10.0, 0.2, 21.0, 0.25, house=h_2c)

 step_legacy_two_zone ['thermal_model:import', 'zone_physics']
    tests/guard_pins.py:11201 _zp.step_legacy_two_zone(mdl_l0, st_l0, (0.0, 2.0, 0.0), (0.0, 0.0, None, None), 0.25, (0.1, 0.1))
    tests/guard_pins.py:11202 checks["zone_physics.step_legacy_two_zone lifted=0 leaves _step_source_kw==0"] = mdl_l0._step_source_kw == 0.0

 step_single_direct ['thermal_model:import', 'zone_physics']
    tests/guard_pins.py:15790 """Coverage & behavioral pins for worker_pipe, zone_physics.step_single_direct, and config_flow legionella gua

 step_two_zone_excess ['thermal_model:import', 'valve_store', 'zone_physics:import']
    tests/guard_pins.py:10583 se_none = vs.step_two_zone_excess(p_base, lim_unv, False, 0.5, [21.0], 0.25, h_unv)
    tests/guard_pins.py:10584 se_over = vs.step_two_zone_excess(p_base, lim_unv, False, 50.0, [21.0], 0.25, h_unv)
    tests/guard_pins.py:11009 se_eq = vs.step_two_zone_excess(p_base, lim_unv, False, exact_kw, [21.0], 0.25, h_unv)

 tank_exo_kw ['dhw_planner._DhwPlanContext']
    dev/audit/harnesses/r10_combi_tank.py:230 seen["settled"] = k.get("tank_exo_kw")
    tests/plants.py:1339 if runs and k.get("tank_exo_kw") is not None:

 two_zone_flow_set ['thermal_model:import', 'valve_store']
    tests/guard_pins.py:10111 f_r2 = tc_vs.two_zone_flow_set(p_rad2, 21.0, -5.0, (0.2, 0.25))
    tests/guard_pins.py:10112 f_r2_g = tc_vs.two_zone_flow_set(p_rad2, 21.0, -5.0, (0.2, 0.25), room_heat_kw=(0.3, 0.2))
    tests/guard_pins.py:10113 f_r2_hi = tc_vs.two_zone_flow_set(p_rad2, 21.0, 20.5, (0.2, 0.25), room_heat_kw=(5.0, 5.0))
    tests/guard_pins.py:10114 f_l2 = tc_vs.two_zone_flow_set(p_lin2, 21.0, -5.0, (0.2, 0.25))

 valve_flow_set ['thermal_model:import', 'valve_store', 'zone_physics:import']
    tests/features_model.py:14020 R.check("valve_flow_set caps written flow at 55 C without a floor circuit behind the valve and 45 C with one",
    tests/guard_pins.py:10515 f_ds = vs.valve_flow_set(p_ds, 21.0, -5.0, 0.12, h_ds.ua, 0.08, house=h_ds)
    tests/guard_pins.py:10516 f_ds_b = vs.valve_flow_set(p_ds, 21.0, -5.0, 0.12, h_ds.ua, 0.08, house=h_ds_bent)
    tests/guard_pins.py:10517 f_cap_fl = vs.valve_flow_set(p_bent_fl, 21.0, -35.0, 0.40, h_bent_fl.ua, room_heat_kw=(0.2, 0.1), house=h_bent

 valve_two_zone_batch ['thermal_model:import', 'valve_store']
    tests/guard_pins.py:10573 v2b_short = vs.valve_two_zone_batch(
    tests/guard_pins.py:10577 v2b_ok = vs.valve_two_zone_batch(

 valve_two_zone_delivery ['valve_store', 'zone_physics:import']
    tests/guard_pins.py:10128 d_cold = tc_vs.valve_two_zone_delivery(p_rad2, st_cold_tk, 0.0, 0.0, 0.1, 45.0, 0.25, False)
    tests/guard_pins.py:10129 d_hot = tc_vs.valve_two_zone_delivery(p_rad2, st_hot_tk, 6.0, 0.0, 0.1, 45.0, 0.25, False)
    tests/guard_pins.py:10130 d_dir = tc_vs.valve_two_zone_delivery(p_v2_dir, st_hot_tk, 4.0, 0.0, 0.1, 40.0, 0.25, False)
    tests/guard_pins.py:10571 v2d_zero = vs.valve_two_zone_delivery(p_tz, _dc_replace(st_tz, buffer_tank_temperature=15.0), 0.0, 0.0, 0.1, 4


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `patch-brc-dead-tests-820242c6`