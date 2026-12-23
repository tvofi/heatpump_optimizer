# reviewer's own mutants; each runs in its own copy of the head tree; NULL first
import subprocess,sys,os,shutil,concurrent.futures as cf
S=sys.argv[1]; P="custom_components/heatpump_optimizer/"
M=[
("NULL",None,None,None,"manual_plan"),
("clamp_no_min",P+"away.py",'min(floor, max(ECONOMY_ABSOLUTE_FLOOR, floor - sum(widen_by)))','max(ECONOMY_ABSOLUTE_FLOOR, floor - sum(widen_by))',"features_model"),
("clamp_no_floor",P+"away.py",'min(floor, max(ECONOMY_ABSOLUTE_FLOOR, floor - sum(widen_by)))','floor - sum(widen_by)',"features_model"),
("night_floor_off",P+"optimizer.py",'if not day and self.unwidened_min_temp is not None:','if False:',"features_model"),
("comfort_at_ignored",P+"away.py",'target = comfort_temp if comfort_at is None else comfort_at(return_time)','target = comfort_temp',"features_model"),
("switch_no_comfort_at",P+"away.py",'comfort_temp, estimate_recovery, comfort_at\n        )\n        return state','comfort_temp, estimate_recovery\n        )\n        return state',"features_model"),
("local_conv",P+"away.py",'local = dt_util.as_local(when) if when.tzinfo is not None else when','local = when',"features_model"),
("coord_unwired",P+"coordinator.py",'            comfort_at=comfort_at,\n','',"features_model"),
("holiday_unwired",P+"away.py",'opt = replace(opt_config, holiday_dates=holiday_dates(hass, holiday_entity, now))','opt = opt_config',"features_model"),
("pin_ignored",P+"coordinator.py",'if self._mode != MODE_OFF and (override := self._manual_override) is not None:','if False:',"manual_plan"),
("raw_combi",P+"coordinator.py",'state.dhw_temperature < params.dhw_store.store_temp_for_tap(params.dhw_min_temp) if params.dhw_enabled else None','state.dhw_temperature < params.dhw_min_temp if params.dhw_enabled else None',"manual_plan"),
("raw_guard",P+"coordinator.py",'if params.dhw_enabled and state.dhw_temperature < params.dhw_store.store_temp_for_tap(params.dhw_min_temp):','if params.dhw_enabled and state.dhw_temperature < params.dhw_min_temp:',"guard_pins manual_plan"),
("cold_room_never",P+"manual_plan.py",'space == PIN_OFF and (not zones or any(t < space_floor for t in zones))','False',"manual_plan"),
("no_zone_cold",P+"manual_plan.py",'(not zones or any(t < space_floor for t in zones))','any(t < space_floor for t in zones)',"manual_plan"),
("cold_tank_never",P+"manual_plan.py",'cold_tank = dhw == PIN_OFF and bool(dhw_below_min)','cold_tank = False',"manual_plan"),
("off_reports",P+"manual_plan.py",'if mode == MODE_OFF or self.is_expired(solve_now):','if self.is_expired(solve_now):',"manual_plan"),
("due_dropped",P+"manual_plan.py",'hot_water = pins.dhw_due or pins.dhw == PIN_ON','hot_water = pins.dhw == PIN_ON',"manual_plan"),
("on_dropped",P+"manual_plan.py",'hot_water = pins.dhw_due or pins.dhw == PIN_ON','hot_water = pins.dhw_due',"manual_plan"),
("lease",P+"pump_arbiter.py",'not manual_plan.space_held(inp.mode, inp.action) and ','',"manual_plan"),
("hold_comfort",P+"pump_arbiter.py",'if duty == "space" and inp.mode == MODE_COMFORT:','if False:',"manual_plan"),
("feedback_mode",P+"pump_arbiter.py",'inp.mode not in (MODE_AUTO, MODE_ECONOMY) or not (cfg','not (cfg',"manual_plan"),
("holiday_start",P+"optimizer.py",'return self.holiday_comfort_day if start <= hour < end','return self.holiday_comfort_day if start < hour < end',"guard_pins"),
("holiday_end",P+"optimizer.py",'return self.holiday_comfort_day if start <= hour < end','return self.holiday_comfort_day if start <= hour <= end',"guard_pins"),
("recovery_target",P+"away.py",'if sim.room_temperature >= target_temp:','if False:',"features_model"),
("holiday_floored",P+"comfort_band.py",'CONF_HOLIDAY_DAY_END_HOUR), False),','CONF_HOLIDAY_DAY_END_HOUR), True),',"config_flow_steps"),
]
env={**os.environ,"PYTHONPATH":"tests/hastub","OMP_NUM_THREADS":"1","OPENBLAS_NUM_THREADS":"1"}
def run(m):
    n,f,o,w,ts=m; d=f"{S}/m/{n}"
    os.makedirs(d); subprocess.run(f"git -C {S}/head archive HEAD | tar -x -C {d}",shell=True,check=True)
    if f:
        t=open(f"{d}/{f}").read()
        if t.count(o)!=1: shutil.rmtree(d); return f"INVALID {n} count={t.count(o)}"
        open(f"{d}/{f}","w").write(t.replace(o,w))
    out=[];k=False
    for t in ts.split():
        r=subprocess.run([sys.executable,f"tests/{t}.py"],cwd=d,env=env,capture_output=True,text=True)
        L=(r.stdout+r.stderr).splitlines(); fails=[x for x in L if "FAIL" in x][:3]
        k|=r.returncode!=0; out.append(f"{t} rc={r.returncode} {fails or L[-1:]}"[:420])
    shutil.rmtree(d); return f"{'KILLED' if k else 'SURVIVED'} {n}: "+" | ".join(out)
with cf.ThreadPoolExecutor(int(sys.argv[2])) as ex:
    for r in ex.map(run,M): print(r,flush=True)
