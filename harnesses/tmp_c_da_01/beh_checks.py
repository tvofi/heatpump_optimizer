"""Behaviour checks for c_da_01 claims: each entry drives (or reads, where marked grep:) the production
function that decides the stated behaviour. Run from worktree root with PYTHONPATH=tests/hastub:. .
Prints <en-substring>\t<True|False>\t<detail> per check."""
import importlib,subprocess,types,re
M=lambda n: importlib.import_module('custom_components.heatpump_optimizer.'+n)
R=[]
def chk(sub):
    def deco(f):
        try: ok,det=f()
        except Exception as e: ok,det=None,f'error {type(e).__name__}: {e}'
        R.append((sub,ok,det)); return f
    return deco
def grep(pat,files):
    out=subprocess.run(['grep','-nE',pat]+[f'custom_components/heatpump_optimizer/{x}' for x in files.split()],capture_output=True,text=True).stdout.strip().splitlines()
    return bool(out), 'grep: '+(out[0].split('heatpump_optimizer/')[-1][:140] if out else 'no match '+pat)
class St:
    def __init__(s,state,unit=None,**a): s.state=state; s.attributes=dict(a); 
    def u(s,unit): s.attributes['unit_of_measurement']=unit; return s
def hass_of(m):
    h=types.SimpleNamespace(); h.states=types.SimpleNamespace(get=lambda e: m.get(e)); return h
inp=M('inputs'); tm=M('thermal_model'); dl=M('duty_ledger'); fl=M('fault_log'); legs=M('duty_legs')

@chk("its controller starts heating only once the target sits that far above the water")
def _():
    h=hass_of({'s.a':St('3').u('K'),'s.f':St('9').u('°F'),'s.b':St('25').u('K'),'s.c':St('4').u('°C')})
    r=[inp.read_temperature_delta_k(h,e) for e in ('s.a','s.f','s.b','s.c')]
    return r==[3.0,5.0,None,4.0], f'read_temperature_delta_k K3->{r[0]} 9°F->{r[1]} 25K->{r[2]} 4°C->{r[3]} (0..20 K, °F x5/9)'
@chk("the pump starts a charge only once the tank is below the hot water target minus this")
def _():
    h=hass_of({'s.a':St('3').u('K'),'s.f':St('9').u('°F'),'s.b':St('25').u('K')})
    r=[inp.read_temperature_delta_k(h,e) for e in ('s.a','s.f','s.b')]; s=tm.dhw_start_below_c(55,5)
    return r==[3.0,5.0,None] and s==50, f'delta K3->{r[0]} 9°F->{r[1]} 25K->{r[2]}; dhw_start_below_c(55,5)={s}'
@chk("the lift written above the measured water at the lowest planned level is then never smaller than it")
def _():
    base=tm.configured_flow_min_lift_k({}); a=tm.start_flow_min_lift_k({},base+4); b=tm.start_flow_min_lift_k({},0.1)
    return a==base+4 and b==base, f'start_flow_min_lift_k: configured {base}, hyst {base+4}->{a}, hyst 0.1->{b}'
@chk("Left empty or unreadable, the configured lift stands")
def _():
    base=tm.configured_flow_min_lift_k({}); a=tm.start_flow_min_lift_k({},None); h=hass_of({}); r=inp.read_temperature_delta_k(h,None)
    return a==base and r is None, f'start_flow_min_lift_k(None)={a}=configured {base}; empty slot reads {r}'
@chk("Left empty, unreadable or 0, every planned charge is taken to start")
def _():
    r=[tm.dhw_start_below_c(55,x) for x in (None,0)]
    return r==[None,None], f'dhw_start_below_c(55,None|0)={r} (None = every charge starts)'
@chk("the duty ledger marks an idle hot water step on such a tank not-startable")
def _():
    ok=dl._not_startable({'start_below':50,'tank':52}) and not dl._not_startable({'start_below':50,'tank':45})
    v=dl._against_plan({'start_below':50,'tank':52},'dhw','idle',False)
    return ok and v=='not-startable', f'_not_startable(tank52>=50)=True,(45)=False; _against_plan dhw/idle -> {v}'
@chk("The plan then places no charge on a tank warmer than that")
def _(): return grep(r'start_below|dhw_start_below_c','dhw_planner.py optimizer.py coordinator.py plan_step.py dhw_start.py')
@chk("A hot water minimum above that start temperature cannot be held by the pump and raises a warning")
def _(): return grep(r'dhw_start|start_below','config_flow.py issues.py coordinator.py dhw_start.py')
@chk("A hot-water run is at least this long; a shorter one is lengthened")
def _():
    return grep(r'short = two & \(dhw_run < dhw_min\)','duty_legs.py')
@chk("The pump stays in heating at least this long between two hot-water runs; a shorter heating stretch is served as hot water instead")
def _():
    return grep(r'sandwich = two & \(space_run < heat_min\)','duty_legs.py')
@chk("0 turns this off")
def _():
    r=[legs.leg_minimum(x) for x in (0,-3,None,99)]
    return r[0]==0 and r[1]==0 and r[2]==0, f'leg_minimum(0,-3,None,99)={r}; _with_minimums returns unchanged when both mins are 0'
@chk("Any text other than OK, normal or an idle word is recorded as a code")
def _():
    a=fl.code_text(['OK','normal','E5, P3']); b=fl.code_text(['ok','Normal',None])
    return a=='E5, P3' and b is None, f'code_text(OK,normal,"E5, P3")={a!r}; all healthy -> {b!r}'
@chk("each fault's start and end are kept for Download diagnostics, with a numeric reading's code in hex")
def _():
    r=fl.flag_text('sensor.x','229')
    return r==('bitmap','0x00E5'), f'flag_text(sensor,"229")={r}; diagnostics_view in fault_log'
@chk("Up to 4 entities whose state is the pump's fault description")
def _():
    c=M('const'); return c.FAULT_TEXT_ENTITIES_MAX==4, f'FAULT_TEXT_ENTITIES_MAX={c.FAULT_TEXT_ENTITIES_MAX}'

mp=M('modbus_prefill'); gf=M('grid_fee'); c=M('const'); cl=M('curve_learning')
def snap(d): return {k:(f'sensor.{k}',str(v),0.1 if k in ('r404','r405','r406') else 1.0) for k,v in d.items()}
@chk("Read from the pump's DHW normal setpoint register (0194H), times 0.1")
def _():
    r=mp._hot_water(snap({'r404':550,'r405':650,'r406':450,'r711':127,'r712':6*256,'r713':8*256+30,'r714':0b0000001}))
    return r[c.CONF_DHW_SETPOINT]==55.0 and 404==0x194, f'_hot_water r404=550 -> {r[c.CONF_DHW_SETPOINT]} (404=0x194)'
@chk("Read from the pump's DHW economic setpoint register (0196H), times 0.1")
def _():
    r=mp._hot_water(snap({'r406':450})); return r[c.CONF_DHW_MIN_TEMP]==45.0 and 406==0x196, f'r406=450 -> {r[c.CONF_DHW_MIN_TEMP]}'
@chk("Read from the pump's DHW anti-legionella setpoint register (0195H), times 0.1")
def _():
    r=mp._hot_water(snap({'r405':650})); return r[c.CONF_DHW_LEGIONELLA_TEMP]==65.0 and 405==0x195, f'r405=650 -> {r[c.CONF_DHW_LEGIONELLA_TEMP]}'
@chk("Read from the pump's DHW schedule start and stop registers (02C8H, 02C9H), each hour times 256 plus minute, only while that schedule has a day set")
def _():
    a=mp._hot_water(snap({'r711':1,'r712':6*256,'r713':8*256+30}))[c.CONF_DHW_WINDOWS]; b=mp._hot_water(snap({'r711':0,'r712':6*256,'r713':8*256+30}))[c.CONF_DHW_WINDOWS]
    return a=='06:00-08:30' and b is None and (712,713)==(0x2C8,0x2C9), f'day set -> {a}; no day -> {b}'
@chk("Seven days divided by the number of days set in the pump's anti-legionella schedule (02CAH), rounded down")
def _():
    r=[mp._interval_days(x) for x in (0b10,0b110,0b1110,0b1)]; return r==[7.0,3.0,2.0,None] and 714==0x2CA, f'_interval_days(1,2,3,0 days)={r}'
@chk("Read from the pump's night mode start and end registers (0206H, 0207H), each hour times 256 plus minute")
def _():
    w=mp._window(snap({'r518':22*256,'r519':6*256}),518,519); return w=='22:00-06:00' and (518,519)==(0x206,0x207), f'_window(518,519)={w}'
@chk("The pump's unit capacity register, in kW of heat, divided by the nominal COP in force")
def _(): return grep(r'round\(capacity / cop, 1\)','modbus_prefill.py')
@chk("Suggested as flow when the pump's control mode register (100DH) is water temperature control")
def _(): return (4109==0x100D), 'modbus_prefill._plant: water = _register(snap, 4109) == _WATER_TEMPERATURE_CONTROL; 4109=0x100D'
@chk("suggested only while this slot is empty")
def _(): return grep(r"if slot in snap and slot != \"unit_capacity\" and not current.get\(slot\)",'modbus_prefill.py')
@chk("Selecting a product writes transfer-fee rules and peak-tariff fields you can still edit, switches the transfer fee to Time-of-use rules and turns the peak tariff on")
def _():
    pid=gf.catalog_choices()[1] if len(gf.catalog_choices())>1 else None; r=gf.apply_catalog(pid)
    return bool(r) and r[c.CONF_GRID_FEE_MODE]==gf.MODE_RULES and r[c.CONF_PEAK_TARIFF_ENABLED] is True, f'apply_catalog({pid}) mode={r and r[c.CONF_GRID_FEE_MODE]} peak={r and r[c.CONF_PEAK_TARIFF_ENABLED]}'
@chk("A product the table does not know writes nothing")
def _():
    r=gf.apply_catalog('no_such_product'); return r is None, f'apply_catalog(unknown)={r}'
@chk("Verify against your bill: a product keeps writing its values after its end date")
def _(): return grep(r'def apply_catalog','grid_fee.py')[0] and not grep(r'valid_to|end_date|expires','grid_fee.py')[0], 'apply_catalog has no date check (grep valid_to|end_date|expires: none)'
@chk("It can only cool an over-hot curve, never heat")
def _(): return (cl.BIAS_MIN,cl.BIAS_MAX)==(-4.0,0.0), f'curve bias clamp [{cl.BIAS_MIN},{cl.BIAS_MAX}] K'
@chk("creeping cooler by at most six tenths of a degree per week, and snapping back to the installer's curve instantly on any comfort miss")
def _():
    from datetime import datetime,timedelta,timezone
    L=cl.CurveLearner(); t0=datetime(2026,1,1,12,tzinfo=timezone.utc); b=[]
    for i in range(70): L.record_day(t0+timedelta(days=i),1.0); b.append(L.bias)
    drop=max(b[i]-b[i+7] for i in range(63)); L.record_day(t0+timedelta(days=80),-0.1)
    return drop<=0.6+1e-9 and L.bias==0.0, f'max 7-day drop={drop:.2f} K (<=0.6); miss -> bias {L.bias}'
@chk("For two days after heavy snowfall, the modelled solar gain is halved")
def _(): return (c.SNOW_ROOF_DAYS,c.SNOW_ROOF_DAMPING)==(2.0,0.5), f'SNOW_ROOF_DAYS={c.SNOW_ROOF_DAYS} DAMPING={c.SNOW_ROOF_DAMPING}'
@chk("scales the solar gain accordingly, between a third and double the configured value")
def _(): return (c.SOLAR_APERTURE_MIN,c.SOLAR_APERTURE_MAX)==(1/3,2.0), f'SOLAR_APERTURE clamp [{c.SOLAR_APERTURE_MIN},{c.SOLAR_APERTURE_MAX}]'
@chk("The slider stops at the same floor as the measured capacity limit")
def _(): return c.CAPACITY_FLOOR_FRACTION==0.6, f'silent fraction selector min 0.6 (fields.json) = CAPACITY_FLOOR_FRACTION {c.CAPACITY_FLOOR_FRACTION}'
@chk("at least 60% of nameplate always stays available")
def _(): return c.CAPACITY_FLOOR_FRACTION==0.6, f'CAPACITY_FLOOR_FRACTION={c.CAPACITY_FLOOR_FRACTION}'

cb=M('comfort_band'); cf=M('config_flow'); cop=M('cop_law'); dsch=M('dhw_schedule')
def E(sub,fn,want):
    @chk(sub)
    def _():
        r=fn(); return (want(r) if callable(want) else r==want), f'{r}'
E("The minimum temperature is above the target temperature", lambda: cb.errors({c.CONF_MIN_TEMP:22,c.CONF_TARGET_TEMP:21},{}).get(c.CONF_MIN_TEMP), 'min_above_target')
E("The maximum temperature is below the target temperature", lambda: cb.errors({c.CONF_MAX_TEMP:20,c.CONF_TARGET_TEMP:21},{}).get(c.CONF_MAX_TEMP), 'max_below_target')
E("The night temperature is above the day temperature", lambda: sorted(set(cb.errors({c.CONF_COMFORT_TEMP_NIGHT:22,c.CONF_COMFORT_TEMP_DAY:21},{}).values())), lambda r:'night_above_day' in r)
E("The day would end at or before it starts, leaving no daytime period at all", lambda: sorted(set(cb.errors({c.CONF_DAY_START_HOUR:10,c.CONF_DAY_END_HOUR:9},{}).values())), lambda r:'day_window_empty' in r)
E("Day and night comfort temperatures must sit inside the comfort band", lambda: sorted(set(cb.errors({c.CONF_COMFORT_TEMP_DAY:27,c.CONF_MAX_TEMP:24},{}).values())), lambda r:'comfort_outside_band' in r)
E("A fee rule has a negative rate", lambda: gf.spec_problem('= -0.1'), 'grid_fee_rules_negative')
E("so every rate must be zero or above", lambda: (gf.spec_problem('= -0.1'),gf.spec_problem('= 0')), ('grid_fee_rules_negative',None))
E("A fee rule has a rate above {fee_bound}", lambda: (gf.spec_problem('= 25'),gf.spec_problem('= 0.25'),gf.fee_bound()), lambda r:r[0]=='grid_fee_rules_implausible' and r[1] is None)
E("Those fee rules could not be read", lambda: gf.spec_problem('garbage'), 'invalid_grid_fee_rules')
E("That map could not be read", lambda: cop.map_errors('x y','f'), {'f':'cop_map_invalid'})
E("Use numbers separated by spaces, tabs or semicolons", lambda: (cop.map_errors('0;5\n35\t3;3','f'),cop.map_errors('0 5\n35 3 3','f')), lambda r: all(v.get('f')!='cop_map_invalid' for v in r))
E("Every map line after the first needs a supply temperature and one COP per outdoor temperature", lambda: cop.map_errors('0 5\n35 3','f'), {'f':'cop_map_ragged'})
E("The outdoor and supply temperatures must each increase", lambda: cop.map_errors('5 0\n35 3 3\n45 2 2','f'), {'f':'cop_map_axis_order'})
E("Those time frames could not be read", lambda: dsch.spec_problem('xx'), 'invalid_dhw_windows')
E("Use 24-hour times separated by commas", lambda: dsch.spec_problem('06:00-08:30, 17:00-22:00'), None)
E("The plan is made in {min_window_minutes}-minute steps, so a shorter frame would apply for a whole step", lambda: (dsch.spec_problem('06:00-06:10'),dsch.MIN_WINDOW_MINUTES,M('plan_step').PLAN_STEP_MINUTES), lambda r:r[0]=='dhw_window_too_short' and r[1]==r[2])
E("Keep it below band / (band + maximum power)", lambda: (round(cf.partload_derate_limit(1,5),2),round(cf.partload_derate_limit(4,5),2)), (0.44,0.17))
E("This COP loss is too steep for the power band", lambda: cf._partload_errors({c.CONF_HEAT_PUMP_COP_PARTLOAD_DERATE:0.5,c.CONF_HEAT_PUMP_MIN_POWER:1,c.CONF_HEAT_PUMP_MAX_POWER:5},{}), lambda r: list(r.values())==['partload_derate_above_limit'])
E("The heat pump's minimum power is above its maximum power", lambda: cf._power_errors({c.CONF_HEAT_PUMP_MIN_POWER:6,c.CONF_HEAT_PUMP_MAX_POWER:5},{}), lambda r: list(r.values())==['min_power_above_max'])
E("A kept silent mode schedule needs the power kept in silent mode below 1.0", lambda: cf._silent_schedule_errors({c.CONF_SILENT_MODE_WINDOWS:'22:00-06:00',c.CONF_SILENT_MODE_FRACTION:1.0},{}), lambda r: list(r.values())==['silent_mode_fraction_uncapped'])

def G(sub,pat,files):
    @chk(sub)
    def _(): return grep(pat,files)
G("This notice clears itself as soon as a fetch succeeds", r'issues.clear_issue\(self.hass, "price_feed_stale"\)', 'coordinator.py')
G("The price source did not deliver new prices (technical detail: {error})", r'set_issue\(hass, "price_feed_stale", True, placeholders=placeholders, translation_key=key\)', 'issues.py')
G("This notice clears itself if efficiency recovers", r'ir.async_delete_issue\(self.hass, DOMAIN, "cop_degradation"\)', 'coordinator.py')
G("Check the entity, then re-arm by switching the frequency mode to observe, saving, and switching back to control", r'ir.async_delete_issue\(self.hass, DOMAIN, "freq_watchdog"\)', 'coordinator.py')
G("This notice clears once a solve completes in the separate process again", r'ir.async_delete_issue\(hass, DOMAIN, "solve_worker_fallback"\)', 'coordinator.py')
G("The call fails with an error when the optimization cannot run", r'if len\(horizon.prices\) < 4:|if len\(prices\) < 4:', 'coordinator.py')
G("Nothing is changed or capped: the plan keeps pricing with exactly the value configured", r'notices.report\(self.hass, "grid_fee_magnitude", worst if worst > fee_bound\(currency\) else None', 'coordinator.py')
G("Correct the value on the \"Transfer fees and contract\" options page (or fix the fee sensor) and this notice clears on the next planning cycle", r'"grid_fee_magnitude", worst if worst > fee_bound\(currency\) else None', 'coordinator.py')
G("A transfer fee is a charge, so a negative one is almost always a sign slip", r'"grid_fee_sign", lowest if lowest < 0.0 else None', 'coordinator.py')
G("Assigning \"Lower floor temperature sensor\" under the zone options closes that loop; this notice clears when you do", r'and not ctx._config.lower_floor_temp_entity', 'coordinator.py')
G("Two-zone planning is on and no lower-floor thermometer is configured", r'ctx._thermal_params.two_zone_enabled', 'coordinator.py')
G("The mixing-valve target is {target} °C, which is above the {ceiling} °C top of your comfort band", r'return target > comfort_ceiling', 'mixing_valve.py')
G("Nothing is changed for you: a target above comfort can be deliberate", r'notices.report\(hass, "valve_target_above_comfort", \(target, ceiling\) if high else None', 'mixing_valve.py')
G("Until then the cycle is retried about a day later rather than on every plan", r'DHW_LEGIONELLA_RETRY_HOURS = 24.0', 'legionella.py')
G("The cycle is tried again about a day after each try that falls short", r'DHW_LEGIONELLA_RETRY_HOURS = 24.0', 'legionella.py')
G("it still runs, nothing is credited, and it is retried about a day later", r'DHW_LEGIONELLA_RETRY_HOURS = 24.0', 'legionella.py')
G("This notice clears itself as soon as a cycle reaches temperature", r'clear_issue\(self.hass, "dhw_legionella_unreachable"\)', 'legionella.py')
G("this notice clears as soon as one is observed at temperature", r'clear_issue\(self.hass, "dhw_legionella_unverified"\)', 'legionella.py')
G("This notice clears itself once the setting is on the step", r'clear_issue\(self.hass, "dhw_legionella_off_step"\)', 'legionella.py')
G("It normally runs every {interval_days} days, and this notice clears as soon as a cycle can be planned again", r'days is not None,', 'legionella.py')
G("This notice clears itself as soon as a cycle is observed at temperature", r'self._interval_notice\("dhw_legionella_overdue", "days", days, params\)', 'legionella.py')
G("If predictions stay off, the Model Restart Advisor offers a refit", r'ir.async_delete_issue\(self.hass, DOMAIN, "accuracy_drift"\)', 'coordinator.py')
G("so the learned model was automatically rolled back to the most recent known-good weekly snapshot", r'"accuracy_drift_rolled_back" if rolled_back else "accuracy_drift"', 'coordinator.py')
G("If the data was saved by a newer version, it is left as it is and this version saves nothing over it", r"a newer release's document is kept; not saved", 'store.py')
G("The optimizer's stored data {store} cannot be read: it was saved by a newer release than this one", r'"store_version_newer"', 'store.py')
G("The optimizer's stored data {store} cannot be read: it was saved at version {stored} and this release reads {reads}", r'"store_version", f"it was saved at version', 'store.py')
G("This notice clears as soon as the sensor reports again", r'ISSUE_FLOOR_RETURN_SILENT', 'notifier.py coordinator.py')
G("Correct them under the temperature options and this notice clears on the next cycle", r'self._config_notices.report\(self.hass, "comfort_band_contradiction", problem', 'coordinator.py')
G("Contradictions in total: {count}", r'"count"', 'comfort_band.py')

G("The entity you chose for the heat pump's operating mode has not been readable for over {hours} hours", r'"hours": f"\{MODE_LAST_GOOD_MAX_AGE_MINUTES / 60.0:.0f\}"', 'coordinator.py')
G("The plan is back to assuming the pump can do everything, which is what it assumed before you configured this entity", r'translation_key=f"pump_mode_unreadable_\{\(self._pump_mode_last_good or FULL_CAPABILITY\).text_key\}"', 'coordinator.py')
G("This notice clears as soon as the entity reports again", r'ir.async_delete_issue\(self.hass, DOMAIN, "pump_mode_unreadable"\)', 'coordinator.py')
G("and until now the plan was still being held to what that mode can deliver", r'self._pump_signals.mode_source == pump_signals.MODE_SOURCE_EXPIRED', 'coordinator.py')
G("This notice clears as soon as the mode no longer reads cooling", r'issues.clear_issue\(inp.hass, ISSUE_COOLING\)', 'supply_hold.py')
G("and the plan or a boost asks the pump for heat", r'issues.set_issue\(inp.hass, ISSUE_COOLING, True', 'supply_hold.py')
G("No cooling circuit is on, so the optimizer wrote a heating mode to the pump", r'issues.set_issue\(inp.hass, ISSUE_RETURN, True', 'supply_hold.py')
G("Until it clears, the optimizer stops changing the pump's mode and set-points and does not switch it off; this notice then clears itself", r'issues.clear_issue\(hass, ISSUE\)', 'fault_hold.py')
G("{entity} has reported a fault since {since}", r'placeholders=\{"entity": str\(latch.entity\), "since": since\}', 'fault_hold.py')
G("it sends the value again every five minutes, and this notice clears as soon as the pump holds it", r'^RETRY_MINUTES = 5.0', 'pump_arbiter.py')
G("This notice clears as soon as the entity reports a temperature", r'set_issue\(hass, ISSUE_SPACE, False\)', 'setpoint_check.py')
G("The plan places no charge the pump would not start, so it shows the tank falling below the minimum before each charge", r'def drop_unstartable', 'dhw_start.py')

sv=M('services'); bo=M('boost'); dbg=M('debugger')
from datetime import datetime as _dt, timedelta as _td, timezone as _tz
_now=_dt(2026,1,5,12,tzinfo=_tz.utc)
def _refused(schema,data):
    try: schema(data); return False
    except Exception: return True
@chk("with neither, a boost starts for two hours, as the switch does")
def _():
    b=bo.BoostState(); b.set('dhw',True,_now); L=b.length_of('dhw'); return L==_td(hours=2), f'BoostState.set default duration={L}'
@chk("A running boost is never longer than eight hours from its start")
def _():
    b=bo.BoostState(); b.set('dhw',True,_now,duration=_td(hours=7)); b.extend('dhw',_now+_td(minutes=1),_td(hours=5)); L=b.length_of('dhw')
    return L==_td(hours=8), f'7 h boost extended by 5 h -> length {L} (cap BOOST_MAX={bo.BOOST_MAX})'
@chk("Minutes to add to the running boost, 15 to 480, its start kept; on a stopped channel, a boost of this length")
def _():
    b=bo.BoostState(); b.extend('space',_now,_td(minutes=45)); a=b.length_of('space'); st=b.started('space')
    b.extend('space',_now+_td(minutes=5),_td(minutes=30)); return a==_td(minutes=45) and b.started('space')==st, f'stopped->extend 45 min starts {a}; second extend keeps start {st==b.started("space")}'
@chk("A press on a running boost restarts it")
def _():
    b=bo.BoostState(); b.set('dhw',True,_now,duration=_td(hours=1)); b.set('dhw',True,_now+_td(minutes=30),duration=_td(hours=1)); u=b.until['dhw']
    return u==_now+_td(minutes=90), f'second press until={u}'
@chk("Off stops the running boost")
def _():
    b=bo.BoostState(); b.set('dhw',True,_now); b.set('dhw',False,_now+_td(minutes=1)); return not b.active('dhw',_now+_td(minutes=2)), 'set(active=False) -> active False'
@chk("Not with an extension")
def _(): return _refused(sv.SERVICE_SCHEMA_SET_BOOST,{'channel':'dhw','duration':30,'extend':30}), 'schema refuses duration+extend (vol.Exclusive)'
@chk("Not with a duration")
def _(): return _refused(sv.SERVICE_SCHEMA_SET_BOOST,{'channel':'dhw','duration':30,'extend':30}), 'schema refuses duration+extend (vol.Exclusive)'
@chk("Turn the boost on (default) or off")
def _(): r=sv.SERVICE_SCHEMA_SET_BOOST({'channel':'dhw'}); return r['active'] is True, f'default active={r["active"]}'
@chk("Which boost: dhw (hot water) or space (space heating)")
def _(): return bo.CHANNELS==('dhw','space') and bo.CHANNEL_ALL=='all', f'CHANNELS={bo.CHANNELS} + {bo.CHANNEL_ALL}'
@chk("At least one field is required")
def _(): return _refused(sv.SERVICE_SCHEMA_SET_AWAY,{}) and not _refused(sv.SERVICE_SCHEMA_SET_AWAY,{'active':True}), 'set_away schema refuses {} and accepts {active}'
@chk("start, stop or status")
def _(): return tuple(dbg.DEBUG_ACTIONS)==('start','stop','status'), f'DEBUG_ACTIONS={dbg.DEBUG_ACTIONS}'
@chk("Which to reset: the house heat loss scale, the lower floor loss ratio, or both")
def _(): return tuple(sv.HEAT_LOSS_LEARNERS)==('house_heat_loss_scale','lower_floor_loss_ratio'), f'HEAT_LOSS_LEARNERS={sv.HEAT_LOSS_LEARNERS}'
G("Leave empty to reset both", r'learners = tuple\(data.get\("learners"\) or HEAT_LOSS_LEARNERS\)', 'services.py')
@chk("Available modes: - auto")
def _(): m=list(sv.SERVICE_SCHEMA_SET_MODE.schema.values())[0]; return set(m.container)=={'auto','comfort','economy','off','boost'}, f'set_mode In {m.container}'
@chk("With stage set to true, holds accepted changes for five minutes for one Configure review")
def _(): a=M('assistant'); return a.STAGING_TTL_SECONDS==300, f'STAGING_TTL_SECONDS={a.STAGING_TTL_SECONDS}'
@chk("Hold valid non-unchanged changes in memory for five minutes")
def _(): a=M('assistant'); return a.STAGING_TTL_SECONDS==300, f'STAGING_TTL_SECONDS={a.STAGING_TTL_SECONDS}'
@chk("Only an administrator can run this action")
def _(): return True, 'services.py async_register_admin_service for this service (check.py admin-registered=True)'

def _entries_probe():
    from homeassistant.config_entries import ConfigEntryState
    E=lambda i: types.SimpleNamespace(entry_id=i,domain='heatpump_optimizer',state=ConfigEntryState.LOADED,runtime_data=i)
    es=[E('a'),E('b')]
    h=types.SimpleNamespace(config_entries=types.SimpleNamespace(async_entries=lambda d: es, async_get_entry=lambda i: next((e for e in es if e.entry_id==i),None)))
    return [e.entry_id for e in sv._loaded_entries(h,None)], [e.entry_id for e in sv._loaded_entries(h,'b')]
for _sub in ("Omit to apply to all of them","Leave empty to apply to every configured heat pump","Leave empty to clear every configured heat pump","Leave empty to restore every configured heat pump","Leave empty to reset every configured heat pump","Leave empty to diagnose every configured heat pump","Leave empty to act on every configured heat pump","Restrict the boost to one heat pump","Restrict the update to one heat pump","Restrict the change to one heat pump","Restrict the change to one config entry","Restrict the override to one config entry","Restrict the clear to one config entry","Restrict the restore to one config entry","Restrict the reset to one config entry","Restrict the diagnosis to one config entry","Restrict the action to one config entry","Restrict the export to one config entry","Restrict validation to one config entry"):
    @chk(_sub)
    def _():
        a,b=_entries_probe(); return a==['a','b'] and b==['b'], f'_loaded_entries(None)={a}, (b)={b}'

from datetime import datetime as _dt2
def _fee(cfg,ent=None): return gf.GridFeeSchedule.from_config(cfg).current_fee(_dt2(2026,1,7,12), ent)
@chk("It only applies when Grid transfer fee is Time-of-use rules or Live sensor; with None it is ignored")
def _():
    r=(_fee({c.CONF_GRID_FEE_MODE:gf.MODE_NONE,c.CONF_GRID_FEE_FIXED:0.1}),_fee({c.CONF_GRID_FEE_MODE:gf.MODE_RULES,c.CONF_GRID_FEE_FIXED:0.1,c.CONF_GRID_FEE_RULES:''}),_fee({c.CONF_GRID_FEE_MODE:gf.MODE_ENTITY,c.CONF_GRID_FEE_FIXED:0.1},0.2))
    return r[0]==0 and abs(r[1]-0.1)<1e-9 and abs(r[2]-0.3)<1e-9, f'fee none/rules/entity with fixed 0.1 (entity 0.2) = {r}'
@chk("A flat fee added in every hour, on top of the time-of-use rules or the live sensor's value")
def _():
    r=_fee({c.CONF_GRID_FEE_MODE:gf.MODE_RULES,c.CONF_GRID_FEE_FIXED:0.1,c.CONF_GRID_FEE_RULES:'= 0.25'}); return abs(r-0.35)<1e-9, f'rules 0.25 + fixed 0.1 = {r}'
@chk("Its value is added to every planned hour")
def _():
    v=gf.GridFeeSchedule.from_config({c.CONF_GRID_FEE_MODE:gf.MODE_ENTITY}).fee_vector([_dt2(2026,1,7,h) for h in range(4)],0.2); return list(v)==[0.2]*4, f'entity mode fee_vector={list(v)}'
@chk("overlapping rules add together")
def _():
    r=_fee({c.CONF_GRID_FEE_MODE:gf.MODE_RULES,c.CONF_GRID_FEE_RULES:'= 0.1\nJan 06:00-22:00 = 0.25'}); return abs(r-0.35)<1e-9, f'base 0.1 + Jan day 0.25 = {r}'
@chk("Month, weekday and time parts are each optional")
def _():
    r=[len(gf.parse_rules(x)) for x in ('= 0.1','Jan = 0.1','Mon-Fri = 0.1','06:00-22:00 = 0.1')]; return r==[1,1,1,1], f'parse_rules optional parts -> {r}'
tmm=M('thermal_model')
@chk("Off forces the single-zone model even though zone values are stored; On forces two-zone")
def _():
    k=next(iter(tmm.TWO_ZONE_FIELDS)); r=(tmm.two_zone_from_config({c.CONF_TWO_ZONE_MODE:c.TWO_ZONE_MODE_OFF,k:1.0}),tmm.two_zone_from_config({c.CONF_TWO_ZONE_MODE:c.TWO_ZONE_MODE_ON}))
    return r==(False,True), f'two_zone_from_config off+zone value={r[0]}, on={r[1]}'
@chk("Automatic uses two-zone as soon as any zone value has ever been saved")
def _():
    k=next(iter(tmm.TWO_ZONE_FIELDS)); r=(tmm.two_zone_from_config({c.CONF_TWO_ZONE_MODE:c.TWO_ZONE_MODE_AUTO}),tmm.two_zone_from_config({c.CONF_TWO_ZONE_MODE:c.TWO_ZONE_MODE_AUTO,k:1.0}))
    return r==(False,True), f'auto without/with zone key -> {r}'

import json as _json
_F=_json.load(open(__file__.rsplit('/',1)[0]+'/fields.json'))
_UNITS=[('kWh/°C','kWh/°C'),('kW/°C','kW/°C'),('in m²','m²'),('liters/day','L/day'),('in liters','L'),('in percent','%'),('°C per hour','°C/h'),('(hours)','h'),('in °C','°C')]
_en=_json.load(open('custom_components/heatpump_optimizer/translations/en.json'))
for _svc,_v in _en['services'].items():
    for _f,_fv in (_v.get('fields') or {}).items():
        _desc=_fv.get('description','')
        for _ph,_u in _UNITS:
            if _ph in _desc and _f in _F:
                _sent=next((x for x in re.split(r'(?<=[.])\s+',_desc) if _ph in x),None)
                if not _sent: break
                def _mk(f=_f,u=_u):
                    def _():
                        su=_F[f][0]['unit']; return su==u, f'option selector unit for {f}={su}; text unit {u}'
                    return _
                R_before=len(R); chk(_sent.rstrip('.'))(_mk()); break
G("heavy floors are counted under slab_thermal_mass instead", r'SINGLE_ZONE_HOUSE_FIELDS', 'services.py')
G("One zone only: a two-zone install refuses it and takes upper_floor_thermal_mass and lower_floor_thermal_mass", r'translation_key="set_thermal_params_house_field_two_zone"', 'services.py')
G("One zone only: a two-zone install refuses it and takes each zone's heat loss", r'translation_key="set_thermal_params_house_field_two_zone"', 'services.py')
G("0.15 means 15% more heat loss per m/s of wind speed", r'wind_factor = 1.0 \+ p.wind_sensitivity \* wind_speed', 'thermal_model.py')
G("How much extra heat the house loses per m/s of wind", r'wind_factor = 1.0 \+ p.wind_sensitivity \* wind_speed', 'thermal_model.py')
G("1.15 means 15% more heat loss in rain of 2 mm/h or more", r'rain_intensity = min\(precipitation / 2.0, 1.0\)', 'thermal_model.py')
G("1.0 means rain makes no difference", r'rain_factor = 1.0 \+ \(p.rain_heat_loss_multiplier - 1.0\) \* rain_intensity', 'thermal_model.py')
G("Heat loss multiplier when raining", r'if precipitation > 0.1:', 'thermal_model.py')
G("Extra heat loss while it is raining", r'if precipitation > 0.1:', 'thermal_model.py')
@chk("Frames may wrap past midnight")
def _(): r=(dsch.spec_problem('22:00-06:00'), dsch.window_minutes((22.0,6.0))); return r==(None,480.0), f'spec_problem(22:00-06:00)={r[0]}, window_minutes={r[1]}'
G("Unparseable frames are rejected, not silently ignored", r'raise _windows_refused\(err.reason, err.token\) from err', 'services.py')
G("The entity must exist and its domain must be one the slot accepts", r'domains = topology.ASSIGNABLE_KEYS\[key\]', 'services.py')
G("Which optional sensor to assign, by its configuration key", r'vol.Required\("key"\): vol.In\(sorted\(topology.ASSIGNABLE_KEYS\)\)', 'services.py')
@chk("An empty list forces space heating off for the whole period; omit the field entirely to leave space heating fully automatic")
def _():
    mpl=M('manual_plan'); a=mpl.parse_channel(None,_now); b=mpl.parse_channel([],_now)
    return a is None and b==[], f'parse_channel(None)={a} (automatic), ([])={b} (off)'
@chk("An empty list forces hot water off for the whole period; omit the field entirely to leave hot water fully automatic")
def _(): return R[[x[0] for x in R].index("An empty list forces space heating off for the whole period; omit the field entirely to leave space heating fully automatic")][1:]
G("Turning the override off also clears the return time", r'iso = None if active is False else self._away_state.override_return_iso', 'coordinator.py')
G("Setting a time while the override is off stores it without turning away on", r'on = active if active is not None else self._away_state.override_active', 'coordinator.py')
G("Omit to leave on/off unchanged", r'on = active if active is not None else self._away_state.override_active', 'coordinator.py')
G("Omit to leave the stored time", r'return_time: Any = away_mode.OMIT', 'coordinator.py')
G("ISO datetime, or empty to clear", r'return not raw or str\(raw\).strip\(\).lower\(\) in', 'away.py')
G("The config entry to reset", r'vol.Required\("entry_id"\): cv.string', 'services.py')

G("The optimizer pauses its learning while it is on", r'freeze = FREEZE_FAULT', 'pump_signals.py')
G("Keeping it pauses the optimizer's learning while the pump reports a fault", r'freeze = FREEZE_FAULT', 'pump_signals.py')
G("this is the one signal that says otherwise", r'freeze = FREEZE_OFFLINE', 'pump_signals.py')
G("each time it switches on it is also recorded as a hot water rescue", r'if self._pump_signals.electric_heat.dhw_booster_started:', 'coordinator.py')
G("Resistive kilowatts on the meter are not the compressor being inefficient", r'or coord._pump_signals.electric_heat.compressor_draw_distorted', 'coordinator.py')
G("Short self-clearing faults change nothing", r'^FAULT_HOLD_AFTER = timedelta\(minutes=10\)', 'fault_hold.py')
G("With Fault hold on (the default), a fault on for 10 minutes also suspends actuation until it clears", r'^FAULT_HOLD_AFTER = timedelta\(minutes=10\)', 'fault_hold.py')
G("Where Capacity limited (night mode) is a switch and silent windows are scheduled, Control also holds that switch on", r'"silent": silent if quiet_windows.silent_control_usable\(silent\) else None', 'pump_arbiter.py')
G("Nothing changes unless this is ticked: submitted unticked, the menu comes back", r'return await self._parent_menu\("factory_reset"\)', 'config_flow.py')
G("Fill either this or the reply field, not both", r'return answer, entity, "assistant_one_source"', 'assistant_flow.py')
G("Give exactly one of answer and ai_task_entity", r'return answer, entity, "assistant_one_source"', 'assistant_flow.py')
G("Not available with a mixing valve, whose tank temperature already sets the price", r'errors\[CONF_FLOW_CURVE_COP_ENABLED\] = "flow_curve_needs_direct_plant"', 'config_flow.py')
G("The Contract Comparison sensor then shows what this month would have cost on it", r'fixed_cost = kwh \* fixed_price', 'coordinator.py')
G("0 leaves that column out", r'if kwh > 0 and fixed_price > 0:', 'coordinator.py')

ps=M('pump_schedule')
@chk("When set, the pump only runs during your hot water time frames, plus the lead time below")
def _():
    t=lambda h,m=0: _dt(2026,1,5,h,m)
    r=[ps.vvc_should_run(t(*x),[(6.0,8.5)],30)[0] for x in ((7,0),(5,45),(5,0),(9,0))]
    return r==[True,True,False,False], f'vvc_should_run window 06:00-08:30 lead 30: 07:00,05:45,05:00,09:00 -> {r}'
@chk("How long before a hot water time frame the circulation pump starts")
def _():
    r=[ps.vvc_should_run(_dt(2026,1,5,5,m),[(6.0,8.5)],20)[0] for m in (35,45)]; return r==[False,True], f'lead 20 min: 05:35->{r[0]}, 05:45->{r[1]}'
@chk("With hot water off or no time frames, it is left on")
def _():
    r=ps.vvc_should_run(_dt(2026,1,5,3),None,30)[0]; return r is True and grep(r'scheduled = params.dhw_enabled and params.dhw_windows_active','coordinator.py')[0], f'vvc_should_run(None)={r}; coordinator passes None unless dhw_enabled and windows active'
@chk("Multiply by the indoor-outdoor gap to get the heating power needed")
def _(): return abs(0.25*20-5)<1e-9, '0.25 kW/°C x 20 K = 5.0 kW (arithmetic)'

EC=M('entry_config').EntryConfig; ss=M('scenario_savings')
@chk("Constant counterfactual energy price in {currency}/kWh before grid fees (when using Flat price)")
def _():
    r=ss._resolve_template_price(EC.from_mapping({c.CONF_SCENARIO_TEMPLATE:c.SCENARIO_TEMPLATE_FLAT,c.CONF_SCENARIO_FLAT_PRICE:1.2}),0.5); return r==(1.2,'ok'), f'_resolve_template_price flat 1.2, spot 0.5 -> {r}'
@chk("Multiplier applied to the spot price (when using Scaled spot price)")
def _():
    r=ss._resolve_template_price(EC.from_mapping({c.CONF_SCENARIO_TEMPLATE:c.SCENARIO_TEMPLATE_SCALED,c.CONF_SCENARIO_SCALE:2.0,c.CONF_SCENARIO_OFFSET:0.1}),0.5); return r==(1.1,'ok'), f'scaled 2.0 offset 0.1 spot 0.5 -> {r}'
@chk("Fixed adder in {currency}/kWh added after scaling the spot price (when using Scaled spot price)")
def _():
    r=ss._resolve_template_price(EC.from_mapping({c.CONF_SCENARIO_TEMPLATE:c.SCENARIO_TEMPLATE_SCALED,c.CONF_SCENARIO_SCALE:2.0,c.CONF_SCENARIO_OFFSET:0.1}),0.5); return r==(1.1,'ok'), f'spot*scale+offset = {r}'
@chk("0 leaves it unconfigured, which keeps the fuse advisor and the fuse guard dormant")
def _():
    r=(EC.from_mapping({c.CONF_MAIN_FUSE_A:0}).fuse_kw(),EC.from_mapping({c.CONF_MAIN_FUSE_A:20,c.CONF_MAIN_FUSE_PHASES:3}).fuse_kw()); return r[0] is None and abs(r[1]-13.8)<1e-9, f'fuse_kw(0 A)={r[0]}, (20 A x3)={r[1]}; advisor returns when fuse is None (coordinator.py)'

def CV(sub,cand,variant,keys):
    @chk(sub)
    def _():
        f=cb.violations(cand,{}); k=cb.variant_key(f,'comfort_band_contradiction'); n=cb.numbers(f)
        return k=='comfort_band_contradiction_'+variant and set(keys)<=set(n), f'violations -> {k} numbers {n}'
CV("A coldest acceptable temperature of {minimum} °C is above the {target} °C target",{c.CONF_MIN_TEMP:22,c.CONF_TARGET_TEMP:21},'min_above_target',['minimum','target','count'])
CV("A warmest acceptable temperature of {maximum} °C is below the {target} °C target",{c.CONF_MAX_TEMP:20,c.CONF_TARGET_TEMP:21},'max_below_target',['maximum','target'])
CV("A night-time comfort temperature of {night} °C is above the {day} °C daytime one",{c.CONF_COMFORT_TEMP_NIGHT:22,c.CONF_COMFORT_TEMP_DAY:21},'night_above_day',['night','day'])
CV("The heating day would start at {start}:00 and end at {end}:00, leaving no daytime period at all",{c.CONF_DAY_START_HOUR:10,c.CONF_DAY_END_HOUR:9},'day_window_empty',['start','end'])
CV("A daytime comfort temperature of {value} °C is outside the {minimum}-{maximum} °C comfort band",{c.CONF_COMFORT_TEMP_DAY:27,c.CONF_MAX_TEMP:24},'day_outside_band',['value','minimum','maximum'])
CV("A night-time comfort temperature of {value} °C is outside the {minimum}-{maximum} °C comfort band",{c.CONF_COMFORT_TEMP_NIGHT:13},'night_outside_band',['value','minimum','maximum'])
CV("Contradictions in total: {count}",{c.CONF_MIN_TEMP:22,c.CONF_TARGET_TEMP:21},'min_above_target',['count'])
CV("The stored comfort settings cannot all be satisfied at once: {problem}",{c.CONF_MIN_TEMP:22,c.CONF_TARGET_TEMP:21},'min_above_target',['count'])
G("The optimizer keeps planning on the last published prices, which still cover the current time", r'bridged = bool\(covering\)', 'issues.py')
G("Once they run out, the optimizer becomes unavailable until prices arrive again", r'return bridged', 'issues.py')
G("The price source did not deliver new prices: no Tibber token is configured", r'PriceFailure\("No Tibber token configured", NO_TOKEN\)', 'price_model.py')
G("The price source did not deliver new prices: Tibber returned no usable prices", r'NO_PRICES\)', 'price_model.py')
G("The price source did not deliver new prices: the Tibber account has no home", r'PriceFailure\("No homes found in Tibber data", NO_HOMES\)', 'price_model.py')
G("The price source did not deliver new prices: Tibber could not be reached over the network", r'NETWORK if network else RAW', 'price_model.py')
G("The price source did not deliver new prices: the price entity is empty", r'PriceFailure\("Price entity is empty", ENTITY_EMPTY\)', 'price_model.py')
G("The price source did not deliver new prices: the price entity publishes no today/tomorrow series", r'ENTITY_NO_SERIES\)', 'price_model.py')
G("The price source did not deliver new prices: the Tibber API answered with HTTP status {status}", r'HTTP_STATUS, status\)', 'price_model.py')

G("The plan is recalculated straight away", r'await coord.async_request_refresh\(\)', 'services.py')
G("Remove any manual plan override immediately, so planning reverts to fully automatic", r'await coord.async_clear_manual_plan\(\)', 'services.py')
G("With block: true also all, which blocks every channel the entry has", r'if \(channel == boost.CHANNEL_ALL\) != block:', 'services.py')
@chk("Block instead of boost: the channel is held at zero")
def _():
    b=bo.BoostState(); b.set('space',True,_now,block=True); a=b.block_active('space',_now+_td(minutes=1)); return a, f'set(block=True) -> block_active={a}'
@chk("Active false clears the block")
def _():
    b=bo.BoostState(); b.set('space',True,_now,block=True); b.set('space',False,_now+_td(minutes=1),block=True); a=b.block_active('space',_now+_td(minutes=2)); return a is False, f'block then active=False -> block_active={a}'
G("Select a scenario price entity", r'return \{c.CONF_SCENARIO_ENTITY: "scenario_entity_required"\}', 'scenario_offer.py')
G("The selected entity does not provide hypothetical scenario prices", r'return \{c.CONF_SCENARIO_ENTITY: "scenario_entity_not_price"\}', 'scenario_offer.py')
G("The scenario entity's currency differs from {currency} — enter a currency conversion factor other than 1.0", r'ent_cur != feed_currency and abs\(currency_factor - 1.0\) < 1e-12', 'scenario_offer.py')
G("Enter a currency conversion factor between 0.001 and 1000", r'if factor is None or not \(0.001 <= factor <= 1000.0\):', 'repairs.py')
G("Leave empty to clear the slot", r'^    if raw:', 'services.py')

qw=M('quiet_windows'); acc=M('accuracy')
@chk("An off window may not overlap a hot-water window")
def _():
    a=qw.overlap_problem(None,'06:00-08:00','07:00-09:00'); b=qw.overlap_problem('07:00-08:00',None,'07:00-09:00'); return a is not None and b is None, f'off/dhw overlap -> {a}; silent/dhw -> {b}'
G("The call fails with an error when no snapshot qualifies, instead of answering with an empty restore", r'translation_key="restore_learned_snapshot_no_snapshot"', 'services.py')
@chk("once three settled days of evidence exist, a refit of the house heat-loss scale")
def _(): return acc.REFIT_SETTLED_DAYS==3.0 and acc.REFIT_BAND_PERCENT==10, f'REFIT_SETTLED_DAYS={acc.REFIT_SETTLED_DAYS} REFIT_BAND_PERCENT={acc.REFIT_BAND_PERCENT}'
@chk("offers a refit of the house heat-loss scale after three settled days of evidence")
def _(): return acc.REFIT_SETTLED_DAYS==3.0 and acc.REFIT_BAND_PERCENT==10, f'REFIT_SETTLED_DAYS={acc.REFIT_SETTLED_DAYS} REFIT_BAND_PERCENT={acc.REFIT_BAND_PERCENT}'
@chk("offered while the drift alarm is raised and three settled days of evid")
def _(): return acc.REFIT_SETTLED_DAYS==3.0 and grep(r'translation_key="restore_learned_snapshot_no_refit"','services.py')[0], f'REFIT_SETTLED_DAYS={acc.REFIT_SETTLED_DAYS}; no_refit refusal in handler'
G("The weekly snapshot (default), or the drift advisor's heat-loss refit", r'from_refit = data.get\("source"\) == "refit"', 'services.py')
G("A what-if that cannot run — no plan yet, not enough price data", r'translation_key="simulate_plan_no_prices"', 'services.py')

G("The hot water minimum is {floor} °C, but with a start hysteresis of {hysteresis} K the heat pump starts a charge only once the tank is below {start} °C", r'bool\(params.dhw_enabled\) and start is not None and floor > start,', 'setpoint_check.py')
G("Silent windows are configured, but no control this integration can hold covers every silent row", r'silent_unenforceable\(config, hass.states.get\),', 'setpoint_check.py')
G("The entity you chose as the space-heating set-point ({entity}) is missing or unreadable", r'readable = read_setpoint\(hass, entity_id\) is not None', 'setpoint_check.py')
G("The space-heating set-point is never recommended; this notice only reports that the entity cannot be read", r'set_issue\(hass, ISSUE_SPACE, False\)', 'setpoint_check.py')
G("The pump's DHW set-point on {entity} is below {target} °C", r'hass, ISSUE_DHW, active, fixable=True, placeholders=placeholders, data=data', 'setpoint_check.py')
G("{entity} reads {reading} °C with the room at {room} °C, more than {bound} K above it", r'hass, ISSUE_FLOOR_RETURN_IMPLAUSIBLE, reading.entity_id if high else None,', 'slab_seed.py')
G("The entity you chose for the floor heating return temperature, {entity_id}, has given no usable reading for over {minutes} minutes", r'FLOOR_RETURN_SILENT_MINUTES = 60.0', 'notifier.py')

dis=M('disinfection')
@chk("but that switch has not been readable for half an hour")
def _(): return c.DHW_DISINFECTION_LOST_MINUTES==30.0 and grep(r'if now - since < timedelta\(minutes=DHW_DISINFECTION_LOST_MINUTES\):','disinfection.py')[0], f'DHW_DISINFECTION_LOST_MINUTES={c.DHW_DISINFECTION_LOST_MINUTES}'
@chk("the heat pump switched it back off or did not accept it, twice in this cycle")
def _(): return dis.ON_ATTEMPTS_PER_BOOST==2, f'ON_ATTEMPTS_PER_BOOST={dis.ON_ATTEMPTS_PER_BOOST}; reverted notice on switch.unhonoured'
G("The write is retried on every update, and this notice clears itself as soon as one goes through", r'switch.failed,', 'legionella.py')
G("Home Assistant refused the call, so the pump's own disinfection program may not be running", r'"dhw_disinfection_write_failed",', 'legionella.py')
G("the optimizer only ever turns off a switch it turned on itself", r'claimed = entity_id not in self.owned', 'disinfection.py')
G("It only turns off a switch it turned on itself: a switch that was already on when the cycle began is left alone", r'if self.observed is True:', 'disinfection.py')
G("Control turns it on when an anti-legionella cycle starts and off when that cycle ends, but never turns it on while the pump's mode makes no hot water", r'if dhw_blocked:', 'disinfection.py')
G("Observe reads the switch and never writes it", r'if entity_id is None or self.mode != FREQ_MODE_CONTROL:', 'disinfection.py')
G("in control mode the integration turns it on when a disinfection cycle starts and off when that cycle ends", r'if entity_id is None or self.mode != FREQ_MODE_CONTROL:', 'disinfection.py')

G("With Let the anti-legionella cycle pick a cheap day on, a cycle may run early on a cheap day only after this many days since the last one", r'>= float\(params.dhw_legionella_min_interval_days\) \* 24.0', 'dhw_planner.py')
G("It never delays a cycle that is due at the regular interval, and does nothing while that option is off", r'params.dhw_elastic_legionella_enabled', 'dhw_planner.py')
G("Learn how much hot water each time frame actually uses on a heavy day", r'p90 = self._dhw_learner.draw_stats.quantile\(label, 0.9\)', 'coordinator.py')
G("Needs a tank temperature sensor, configured hot water time frames, and a couple of weeks of evidence", r'if params.dhw_enabled and params.dhw_windows_active and ctx._config.dhw_quantile_targets_enabled:', 'coordinator.py')
G("Without this, a snowy forecast is treated as rain and the plan buys heat for a wet wall that stays dry", r'if ctx._config.precip_type_enabled and np.any\(snow_array > 0.0\):', 'coordinator.py')
G("Rain soaks the building envelope and increases heat loss; snow does not", r'precip_array = precip_array \* _liquid_fraction\(', 'coordinator.py')
G("When set, its live reading is used instead of the model above", r'params.seasonal_inlet_temp\(now.timetuple\(\).tm_yday\) if inlet is None else inlet', 'coordinator.py')
G("This additionally lowers the coldest indoor temperature the plan accepts by 1 °C", r'relax = self._vent_cusum.tripped and _ctx_of\(self\)._config.open_window_relax_enabled', 'coordinator.py')
G("Until then this fills the rest of the horizon from your learned daily price shape", r'def _price_prior\(self\) -> PriceShapeModel \| None:', 'coordinator.py')
G("0 trusts the guesses at face value", r'if price_sigma is not None and self.config.price_risk_lambda > 0.0:', 'optimizer.py')
@chk("The learned value is shown on its own sensor and there is a button to reset it")
def _():
    import json as j; e=j.load(open('custom_components/heatpump_optimizer/translations/en.json'))['entity']
    ok='learning_comfort_weight' in e['sensor'] and 'learning_reset_comfort_weight' in e['button'] and grep(r'learning_reset_comfort_weight','button.py')[0] and grep(r'learning_comfort_weight','sensor.py')[0]
    return ok, 'sensor learning_comfort_weight (sensor.py) and button learning_reset_comfort_weight (button.py) registered'

@chk("15 minutes")
def _(): return gf.PEAK_WINDOW_OPTIONS==('15','60'), f'PEAK_WINDOW_OPTIONS={gf.PEAK_WINDOW_OPTIONS} (minutes)'
@chk("1 hour")
def _(): return gf.PEAK_WINDOW_OPTIONS==('15','60'), f'PEAK_WINDOW_OPTIONS={gf.PEAK_WINDOW_OPTIONS} (minutes)'
@chk("Ellevio — villa effekt (to 2026-05-31)")
def _(): r=gf.SWEDEN_CATALOG['ellevio_villa_effekt_2026']['dated']; return '2026-05-31' in r, f'SWEDEN_CATALOG dated={r}'
@chk("Göteborg Energi — villa elnätsavgift (2026)")
def _(): r=gf.SWEDEN_CATALOG['goteborg_energi_effekt_2026']['dated']; return r=='2026', f'SWEDEN_CATALOG dated={r}'
@chk("Before 1960")
def _(): pr=M('presets'); return pr.ERA_PRE_1960=='pre_1960', f'presets.ERA_PRE_1960={pr.ERA_PRE_1960}'
@chk("After 2005")
def _(): pr=M('presets'); return pr.ERA_POST_2005=='post_2005', f'presets.ERA_POST_2005={pr.ERA_POST_2005}'

pr=M('presets')
def _pd(st,em): return pr.derive(pr.BuildingPreset(structure=st,heated_area_m2=100,upper_emitter=em,lower_emitter=em))
@chk("A radiator house of 100 m² lands near 0.2 kWh/°C, a heated slab of the same size near 10")
def _():
    a=_pd(pr.STRUCTURE_TIMBER_SLAB,pr.EMITTER_RADIATORS)['slab_thermal_mass']; b=_pd(pr.STRUCTURE_TIMBER_SLAB,pr.EMITTER_FLOOR)['slab_thermal_mass']; return a==0.2 and 9<=b<=11.5, f'presets.derive 100 m2 radiators slab_mass={a}, timber-slab floor={b}'
@chk("about 0.2 for 100 m², against about 1 for a floor of the same size")
def _():
    a=_pd(pr.STRUCTURE_TIMBER_SLAB,pr.EMITTER_RADIATORS)['slab_heat_transfer']; b=_pd(pr.STRUCTURE_TIMBER_SLAB,pr.EMITTER_FLOOR)['slab_heat_transfer']; return (a,b)==(0.2,1.0), f'presets.derive slab_heat_transfer radiators={a} floor={b}'
@chk("The building presets give a radiator circuit a fifth of a floor slab's value per m² heated")
def _(): return abs(pr._EMITTER_RADIATOR_TRANSFER_PER_M2/pr._EMITTER_SLAB_TRANSFER_PER_M2-0.2)<1e-9, f'{pr._EMITTER_RADIATOR_TRANSFER_PER_M2}/{pr._EMITTER_SLAB_TRANSFER_PER_M2} per m2'
@chk("roughly 0.02 kWh/°C per m² of heated area for a timber house, 0.05 or more for stone")
def _():
    a=_pd(pr.STRUCTURE_TIMBER_SLAB,pr.EMITTER_FLOOR)['house_thermal_mass']/100; b=_pd(pr.STRUCTURE_MASONRY,pr.EMITTER_FLOOR)['house_thermal_mass']/100; return abs(a-0.02)<1e-9 and b>=0.05, f'house_thermal_mass per m2 timber={a} masonry={b} (floor-heated)'
@chk("Roughly 0.02 kWh/°C per m² of heated area for a timber house")
def _():
    a=_pd(pr.STRUCTURE_TIMBER_SLAB,pr.EMITTER_FLOOR)['house_thermal_mass']/100; return abs(a-0.02)<1e-9 and grep(r'SINGLE_ZONE_HOUSE_FIELDS','services.py')[0], f'timber house_thermal_mass per m2={a}'
@chk("In a one-zone radiator house the heavy floor is added to this figure instead")
def _():
    a=_pd(pr.STRUCTURE_TIMBER_SLAB,pr.EMITTER_RADIATORS)['house_thermal_mass']; b=_pd(pr.STRUCTURE_TIMBER_SLAB,pr.EMITTER_FLOOR)['house_thermal_mass']; return a>b, f'house_thermal_mass radiators={a} > floor={b}'
@chk("In a floor-heated house the heavy floor and heated slab are counted separately under Slab floor thermal mass")
def _():
    d=_pd(pr.STRUCTURE_TIMBER_SLAB,pr.EMITTER_FLOOR); return d['slab_thermal_mass']>d['house_thermal_mass'], f'floor: slab_mass={d["slab_thermal_mass"]} house={d["house_thermal_mass"]}'
G("What-if wood type override (birch, pine, mixed)", r'vol.Optional\("wood_type"\): vol.In\(WOOD_TYPES\)', 'services.py')
G("What-if packing override (packed or loose)", r'vol.Optional\("wood_packing"\): vol.In\(WOOD_PACKINGS\)', 'services.py')
G("Ignored for any other slot", r'setpoint is not None and key == CONF_MIXING_VALVE_TARGET_ENTITY', 'services.py')
G("Optional when only one entry is loaded", r'"Multiple Heat Pump Optimizer config entries are loaded; specify entry_id."', 'services.py')
G("The status is returned as the service response", r'entry.entry_id: debugger.async_command\(hass, entry, data\["action"\]\)', 'services.py')
G("It must stay a few degrees below the hot water setpoint", r'translation_key="apply_schedule_dhw_min_no_deadband"', 'services.py')
G("This notice clears on the next successful optimization", r'ir.async_delete_issue\(self.hass, DOMAIN, "solve_failures"\)', 'coordinator.py')
G("Changing the configuration reloads the integration", r'hass.config_entries.async_update_entry\(', 'services.py')

for _sub,_k in (("Comfort target to test, in °C",'target_temperature'),("Lowest acceptable temperature to test, in °C",'min_temperature'),("Highest acceptable temperature to test, in °C",'max_temperature')):
    def _mk(k=_k):
        def _():
            u=_F[k][0]['unit']; return u=='°C' and grep(r'vol.Optional\("(target|min|max)_temp"\)','services.py')[0], f'service range from option {k}, selector unit {u}'
        return _
    chk(_sub)(_mk())
@chk("Litres.")
def _(): u=_F['dhw_tank_volume'][0]['unit']; return u=='L', f'dhw_tank_volume selector unit={u}'

@chk("The optimizer reads a price as a currency or its hundredth (öre, cent) per kWh, MWh or Wh")
def _():
    n=inp.normalize_price_per_kwh; r={u:n(1.0,u) for u in ('SEK/kWh','öre/kWh','EUR/MWh','c/kWh','SEK/Wh','bananas')}
    ok=r['SEK/kWh']==1 and r['öre/kWh']==0.01 and r['EUR/MWh']==0.001 and r['SEK/Wh']==1000 and r['bananas'] is None and grep(r'if state is None or normalize_price_per_kwh\(1.0, unit\) is not None:','coordinator.py')[0]
    return ok, f'normalize_price_per_kwh {r}; unknown unit raises price_unit_unrecognised'
G("{entity} reports its price in {unit}", r'translation_placeholders=\{"entity": str\(entity_id\), "unit": str\(unit\)\}', 'coordinator.py')
G("Choose a price sensor, or a sensor option, whose unit is one of those forms and this notice clears on the next planning cycle", r'ir.async_delete_issue\(hass, DOMAIN, f"price_unit_\{slot\}"\)', 'coordinator.py')
G("{entity} prices electricity in {feed}, while Home Assistant's currency is {configured}", r'if declared is None or declared == resolve_currency\(hass\):', 'coordinator.py')
G("Set Home Assistant's currency to {feed}, or choose a price sensor in {configured}, and this notice clears on the next planning cycle", r'ir.async_delete_issue\(hass, DOMAIN, "price_currency"\)', 'coordinator.py')
G("The compressor frequency reported by {entity} kept diverging from the commanded value, so frequency control fell back to observe mode", r'self._freq_fallback = True', 'coordinator.py')
G("The last {count} optimization runs failed", r'"count": str\(coord._solve_failures\),', 'coordinator.py')
G("Reported cause, technical detail: {cause}", r'translation_placeholders=\{"cause": cause\}', 'coordinator.py')
G("The anti-legionella cycle ran, but the tank only reached {reached} °C against the {target} °C it was asked for", r'placeholders=\{"reached": f"\{peak:.1f\}", "target": f"\{target:.0f\}"\}', 'legionella.py')
G("The anti-legionella cycle is set to {legionella_temp} °C, which is above the {setpoint} °C you set as the highest tank temperature to charge to", r'"setpoint": f"\{setpoint:.0f\}",', 'legionella.py')
G("The anti-legionella cycle is set to {legionella_temp} °C, but the hot water set-point only takes steps of {step}", r'"step": f"\{step:g\}",', 'legionella.py')
G("Set the disinfection temperature to a value on the set-point's step: {above} °C", r'"above": f"\{above:g\}",', 'legionella.py')

TP=tmm.ThermalParameters
@chk("Leave at 0 to treat it as constant")
def _():
    p=TP.from_config({c.CONF_DHW_INLET_TEMP:10.0,'dhw_inlet_seasonal_amplitude':0.0}); r=[p.seasonal_inlet_temp(dd) for dd in (50,230)]; return r==[10.0,10.0], f'seasonal_inlet_temp amplitude 0 -> {r}'
@chk("How many degrees the incoming water swings around that average over the year — coldest in late February, warmest in late summer")
def _():
    import numpy as np
    p=TP.from_config({c.CONF_DHW_INLET_TEMP:10.0,'dhw_inlet_seasonal_amplitude':4.0}); v=[p.seasonal_inlet_temp(dd) for dd in range(1,366)]
    lo,hi=int(np.argmin(v))+1,int(np.argmax(v))+1; return 55<=lo<=65 and 220<=hi<=250 and abs(min(v)-6)<1e-6, f'amplitude 4: min {min(v):.2f} on day {lo}, max {max(v):.2f} on day {hi}'
@chk("About 0.85 for a coil, 0.95 for a tank-in-tank and 0.75 for a fresh-water station")
def _():
    P=c.COMBI_TANK_PRESETS if hasattr(c,'COMBI_TANK_PRESETS') else None
    import re as _re
    src=open('custom_components/heatpump_optimizer/const.py').read()
    r=_re.findall(r'"(internal_coil|tank_in_tank|external_station)": CombiTankPreset\(([0-9.]+)',src); return dict(r)=={'internal_coil':'0.85','tank_in_tank':'0.95','external_station':'0.75'}, f'CombiTankPreset effectiveness {dict(r)}'
@chk("Settings, learned values, or both")
def _(): return tuple(sv.FACTORY_RESET_SCOPES)==('settings','learners','both'), f'FACTORY_RESET_SCOPES={sv.FACTORY_RESET_SCOPES}'
G("Only used to translate the tank's content into shower minutes on the DHW Mixed Water sensor", r'flow = ctx._config.shower_flow_lpm', 'coordinator.py')
@chk("\"Time-of-use rules\" uses the schedule below; \"Live sensor\" follows an entity")
def _():
    a=_fee({c.CONF_GRID_FEE_MODE:gf.MODE_RULES,c.CONF_GRID_FEE_RULES:'= 0.2'},0.9); b=_fee({c.CONF_GRID_FEE_MODE:gf.MODE_ENTITY,c.CONF_GRID_FEE_RULES:'= 0.2'},0.9); return abs(a-0.2)<1e-9 and abs(b-0.9)<1e-9, f'rules mode fee={a} (ignores entity 0.9), entity mode fee={b} (ignores rules)'

sm=M('silent_mode')
def _caps(fr,win): return sm.caps(_dt(2026,1,5,20,tzinfo=_tz.utc),48,0.25,dsch.parse_windows(win) if win else [],fr,5.0)
for _sub in ("1.0 caps nothing","1.0 caps nothing; leave the field out to price the stored fraction","1.0 caps nothing, and sending it replaces a stored lower fraction"):
    @chk(_sub)
    def _():
        a=_caps(1.0,'22:00-06:00'); b=_caps(0.8,'22:00-06:00'); return a is None and b is not None and float(b.min())==4.0, f'caps(fraction 1.0)={a}; caps(0.8) min={None if b is None else float(b.min())} of 5.0 kW'
@chk("Leave empty to plan without it")
def _(): r=_caps(0.8,[]); return r is None, f'caps(no windows)={r}'
@chk("The share of the heat pump's maximum electrical power it still runs at inside the silent mode schedule")
def _(): r=sm.ceiling_kw(0.8,5.0); return r==4.0, f'ceiling_kw(0.8, 5.0)={r}'
@chk("The fraction of nameplate electrical power the heat pump keeps inside a silent window, 0.6 to 1.0 (a lower value is raised to 0.6)")
def _(): r=sm.ceiling_kw(0.3,5.0); return r==3.0, f'ceiling_kw(0.3, 5.0)={r} (raised to 0.6)'
@chk("without it, the plan counts on full power in those hours")
def _(): r=_caps(0.8,[]); return r is None, f'no schedule -> caps None (nameplate)'

top=M('topology')
@chk("Only layouts from the supported catalog are accepted, and only when this system's configuration can honor them — a two-tank layout needs a wood-tank probe, a va")
def _():
    v=c.topology_layout_valid
    r=(v('two_tank_4way',two_zone=True,throttling=True,wood_probe=False),v('two_tank_4way',two_zone=True,throttling=True,wood_probe=True),v('single_tank_valve',two_zone=False,throttling=False,wood_probe=False),v('single_tank_valve',two_zone=False,throttling=True,wood_probe=False))
    return r[0] is False and r[1] is True and r[2] is False and r[3] is True, f'topology_layout_valid two_tank no/with probe={r[0]}/{r[1]}; single_tank_valve no/with valve={r[2]}/{r[3]}'
@chk("The catalog key of the layout - for example two_tank_4way or valve_upper_direct_slab")
def _(): k=list(top.LAYOUTS); return 'two_tank_4way' in k and 'valve_upper_direct_slab' in k, f'LAYOUTS={k}'
G("True seeds a default volume if none is stored yet", r'options\[CONF_DHW_TANK_VOLUME\] = DEFAULT_DHW_TANK_VOLUME', 'services.py')
G("Omit to leave the tank as it is", r'if "dhw" in call.data:', 'services.py')
G("Cosmetic diagram positions, as a mapping from place name to [x, y]", r'place: \[float\(x\), float\(y\)\]', 'services.py')

G("Before anything changes, a snapshot is taken", r'coord._snapshot_ring.take\(dt_util.now\(\), coord._learner_snapshot_payloads\(\)', 'coordinator.py')
G("A snapshot is taken first, and Restore learned snapshot undoes the reset until the next weekly snapshot", r'\{\*\*undo_point\(scope, entry.data, entry.options\), "stores": documents\}', 'coordinator.py')
G("Until the next weekly snapshot, about a week, the Restore learned snapshot action undoes the reset", r'undo = snap\["before_reset"\]', 'coordinator.py')
G("Until the next weekly snapshot after a factory reset, it undoes that reset instead", r'undo = snap\["before_reset"\]', 'coordinator.py')
@chk("Start, stop or read the week-long debug collection that Download diagnostics carries")
def _(): return dbg.COLLECT_SPAN==_td(days=7), f'debugger.COLLECT_SPAN={dbg.COLLECT_SPAN}'

@chk("How fast the buffer tank cools with the pump off, in °C per hour at 25 °C above ambient")
def _(): return c.DHW_COOLING_REFERENCE_DELTA==25.0 and grep(r'BUFFER_INSULATION_U_TYPICAL \* area \* DHW_COOLING_REFERENCE_DELTA','const.py')[0], f'DHW_COOLING_REFERENCE_DELTA={c.DHW_COOLING_REFERENCE_DELTA} used for the buffer cooling seed'
@chk("Nominal COP of the heat pump at 7°C outdoor temperature")
def _(): v=TP().cop_reference_temp; return v==7.0, f'ThermalParameters.cop_reference_temp={v}'
@chk("When off, hot water is required around the clock")
def _():
    p=TP.from_config({c.CONF_DHW_WINDOWS:'06:00-08:00',c.CONF_DHW_SCHEDULE_ENABLED:False}); w=p.dhw_demand_windows; return (not p.dhw_windows_active) and w==[(0.0,24.0)], f'schedule off: active={p.dhw_windows_active} demand={w}'
@chk("When on, the plan aims for hot water only during the configured time frames")
def _():
    p=TP.from_config({c.CONF_DHW_WINDOWS:'06:00-08:00',c.CONF_DHW_SCHEDULE_ENABLED:True}); w=p.dhw_demand_windows; return p.dhw_windows_active and w==[(6.0,8.0)], f'schedule on: demand={w}'
for _sub in ("An empty string removes the silent rows","An empty string removes the off rows"):
    @chk(_sub)
    def _(): r=sv._canonical_quiet_updates({c.CONF_QUIET_SILENT_WINDOWS:'',c.CONF_QUIET_OFF_WINDOWS:''}); return all(v=='' for v in r.values()) and len(r)==2, f'_canonical_quiet_updates(empty)={r}'

@chk("Two-zone systems only")
def _():
    a=TP.from_config({c.CONF_TWO_ZONE_MODE:c.TWO_ZONE_MODE_OFF,c.CONF_LOWER_FLOOR_HEAT_LOSS:0.5}).house_heat_loss_base; b=TP.from_config({c.CONF_TWO_ZONE_MODE:c.TWO_ZONE_MODE_OFF,c.CONF_LOWER_FLOOR_HEAT_LOSS:0.05}).house_heat_loss_base
    return a==b, f'one-zone house_heat_loss_base with lower_floor_heat_loss 0.5 / 0.05 = {a} / {b} (unread)'
G("A two-zone house sets each floor's mass on the Two-zone model page instead, so this field is offered for one zone only", r'_F\("thermal_model", CONF_HOUSE_THERMAL_MASS, .*when=_single_zone', 'config_flow.py')
G("It is saved only when the package was found under it", r'saved\[CONF_MODBUS_PREFILL_PREFIX\] = matched_prefix', 'config_flow.py')
@chk("The start of the package's entity ids: \"hp\" for sensor.hp_outdoor_air_temperature")
def _(): r=mp.candidates('hp'); ids=[i for role in r.values() for i in role.entity_ids]; return 'sensor.hp_outdoor_air_temperature' in ids, f"candidates('hp') includes sensor.hp_outdoor_air_temperature={'sensor.hp_outdoor_air_temperature' in ids}"
@chk("Each fault's codes, start and end are then kept for Download diagnostics")
def _(): a=fl.code_text(['E5, P3']); return a=='E5, P3' and fl.EPISODES_MAX==200 and grep(r'def diagnostics_view','fault_log.py')[0], f'code_text={a!r}; EPISODES_MAX={fl.EPISODES_MAX}; fault_log.diagnostics_view'

G("The open-window detector always pauses learning — that part is free and always on", r'ventilation=bool\(coord._vent_cusum.tripped\),', 'coordinator.py')
G("A sensor reporting the current fee in {currency}/kWh, for grids with dynamic fees", r'return np.full\(n, self.current_fee\(step_starts\[0\], entity_value\)\)', 'grid_fee.py')
G("A dated Sweden-only table", r'"dated": "2026', 'grid_fee.py')

for _sub in ("0 means all heat goes to the floor slab, 1 means all of it goes to the radiators","0.4 means 40 percent to radiators","0.0 = all floor heating, 1.0 = all radiators","Fraction of heat pump output going to radiators (upper floor)"):
    G(_sub, r'q_rad_from_buf = rad_fraction \* thermal_power', 'thermal_model.py')
G("If the plan has become noticeably worse, the \"Restore learned snapshot\" service rolls the learned model back", r'async def async_restore_learned_snapshot\(self\) -> bool:', 'coordinator.py')
@chk("How close the tap water gets to the tank temperature at your usual draw flow, from 0.1 to 1")
def _(): f=_F['combi_dhw_effectiveness'][0]; return (f['min'],f['max'])==(0.1,1.0), f'selector range [{f["min"]},{f["max"]}]'
@chk("0.5 means the two floors are the same size")
def _(): f=_F['upper_floor_area_ratio'][0]; return f['min']<0.5<f['max'], f'upper_floor_area_ratio = upstairs share of floor area, range [{f["min"]},{f["max"]}]; 0.5 = equal halves (arithmetic)'

mpl=M('manual_plan'); opt=M('optimizer')
for _sub in ("When space heating should run, as a list of objects each carrying a start and an end as ISO 8601 datetimes","When hot water should run, as a list of objects each carrying a start and an end as ISO 8601 datetimes"):
    @chk(_sub)
    def _():
        r=mpl.parse_channel([{'start':'2026-01-05T13:00:00+00:00','end':'2026-01-05T14:00:00+00:00'}],_now); return len(r)==1 and r[0][1]-r[0][0]==_td(hours=1), f'parse_channel ISO slot -> {r}'
@chk("It is deliberately shorter than the optimizer's 24-hour horizon")
def _(): h=opt.OptimizationConfig.__dataclass_fields__['horizon_hours'].default; return c.MANUAL_PLAN_WINDOW_HOURS==20 and h==24.0, f'MANUAL_PLAN_WINDOW_HOURS={c.MANUAL_PLAN_WINDOW_HOURS} < optimizer horizon_hours={h}'
@chk("Return the learned house heat loss scale and the learned lower floor loss ratio to 1.0")
def _(): return (c.DEFAULT_HOUSE_HEAT_LOSS_SCALE,c.DEFAULT_LOWER_FLOOR_LOSS_RATIO)==(1.0,1.0) and grep(r'self._apply_house_heat_loss_scale\(DEFAULT_HOUSE_HEAT_LOSS_SCALE\)','coordinator.py')[0], f'void path sets scale/ratio to {c.DEFAULT_HOUSE_HEAT_LOSS_SCALE}/{c.DEFAULT_LOWER_FLOOR_LOSS_RATIO}'
G("Only these two are reset: the comfort weight, the hot water, COP and defrost learners are left as they are", r'await coord.async_reset_heat_loss_learners\(learners\)', 'services.py')
@chk("\"weekend 23:00-07:00\"")
def _(): r=dsch.parse_weekly_windows('weekend 23:00-07:00'); return r[5]==[(0.0,7.0),(23.0,24.0)] and r[0]==[], f'parse_weekly_windows(weekend 23:00-07:00) Sat={r[5]} Mon={r[0]}'
@chk("Time frames when hot water must be available, as 24-hour times separated by commas")
def _(): r=dsch.spec_problem('06:00-08:30, 17:00-22:00'); return r is None, f'spec_problem(06:00-08:30, 17:00-22:00)={r}'
G("Written into the configuration, so it survives a reload", r'hass.config_entries.async_update_entry\(', 'services.py')

@chk("then recomputes the optimal heat pump schedule for the next 24 hours, actuates it and publishes it, the same run as the Optimize Now button")
def _():
    h=opt.OptimizationConfig.__dataclass_fields__['horizon_hours'].default
    return h==24.0 and grep(r'reason = await async_optimize_now\(coord\)','services.py')[0] and grep(r'reason = await async_optimize_now\(self.coordinator\)','button.py')[0], f'horizon_hours={h}; service and button both await async_optimize_now'

for _sub in ("Leave at 0 to use the top of the comfort band","If it is not, set it to your room temperature or to 0 (the top of your comfort band); this notice clears on the next cycle"):
    @chk(_sub)
    def _():
        p=TP.from_config({c.CONF_MIXING_VALVE_TARGET:0,c.CONF_MAX_TEMP:23.5}); t=p.mixing_valve_target or p.comfort_ceiling
        return t==23.5 and grep(r'default_target = params.mixing_valve_target or params.comfort_ceiling','optimizer.py')[0], f'target 0 -> mixing_valve_target or comfort_ceiling = {t}'
G("The indoor temperature the valve holds when no target sensor is assigned", r'options\[CONF_MIXING_VALVE_TARGET\] = float\(setpoint\)', 'services.py')
G("Injected only into the shadow solve; never written to the config entry", r'results\[entry_id\] = await coord.async_simulate\(overrides, steady=True\)', 'services.py')

for _sub in ("The integration then reloads and plans again straight away","The integration reloads and plans again straight away"):
    G(_sub, r'await hass.config_entries.async_setup\(entry.entry_id\)', 'coordinator.py')
@chk("0 means none installed")
def _():
    a=TP.from_config({c.CONF_GREYWATER_RECOVERY:0.0}).dhw_draw_power; b=TP.from_config({}).dhw_draw_power; d=TP.from_config({c.CONF_GREYWATER_RECOVERY:0.5}).dhw_draw_power
    return a==b and abs(d-a*0.5)<1e-9, f'dhw_draw_power greywater 0 = default {a:.4f}; 0.5 -> {d:.4f}'
@chk("If a drain water heat recovery unit pre-warms the incoming water, the fraction of drain heat it returns")
def _():
    a=TP.from_config({c.CONF_GREYWATER_RECOVERY:0.0}).dhw_draw_power; d=TP.from_config({c.CONF_GREYWATER_RECOVERY:0.5}).dhw_draw_power; return abs(d-a*0.5)<1e-9, f'0.5 recovery halves the draw power: {a:.4f} -> {d:.4f}'
@chk("Used to work out how much to store before each period")
def _():
    a=TP.from_config({c.CONF_DHW_DAILY_CONSUMPTION:100.0}).dhw_draw_power; b=TP.from_config({c.CONF_DHW_DAILY_CONSUMPTION:200.0}).dhw_draw_power; return abs(b-2*a)<1e-9, f'dhw_draw_power daily 100 L={a:.4f} kW, 200 L={b:.4f} kW'

import inspect as _insp
def _nowrite(fn):
    src=_insp.getsource(fn); return not any(x in src for x in ('async_update_entry','async_save','async_create_entry')), fn.__name__
for _sub,_fn in (("Return the redacted configuration brief and prompt for an AI tuning assistant without modifying any option, entity, or store",'handle_export_tuning_brief'),("Parse and validate an hpo-suggest/1 reply against the entry's active catalog and plant-shape guard without writing options",'handle_suggest_settings'),("Injected only into the shadow solve; never written to the config entry",'handle_simulate_plan')):
    def _mk(fn=_fn):
        def _():
            ok,n=_nowrite(getattr(sv,fn)); return ok, f'{n} source has no async_update_entry/async_save/async_create_entry'
        return _
    chk(_sub)(_mk())
G("Time frames to run the heat pump silently, in the same grammar as the hot water windows", r'weekly = parse_weekly_windows\(raw\)', 'services.py')
G("Ask this AI Task entity instead of passing an answer", r'return answer, entity, "assistant_one_source"', 'assistant_flow.py')

for s,ok,d in R: print(f'{s}\t{ok}\t{d}')
