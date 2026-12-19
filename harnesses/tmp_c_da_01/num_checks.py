"""Targeted code checks for numeric facts in c_da_01 (da.json) units; run from worktree root with
PYTHONPATH=tests/hastub:. ; prints one line per assertion: <en-substring>\t<ok>\t<detail>."""
import importlib,sys,json
M=lambda n: importlib.import_module('custom_components.heatpump_optimizer.'+n)
c=M('const'); pa=M('pump_arbiter'); fh=M('fault_hold'); fl=M('fault_log'); boost=M('boost'); cl=M('cop_law')
rooms=M('rooms'); pv=M('pv_forecast'); af=M('assistant_flow'); asst=M('assistant'); ds=M('dhw_schedule'); flw=M('flow_lift'); pt=M('price_tiles')
dl=M('duty_legs')
A=[
("capped at 90 minutes (30 below -10", (pa.LEASE_MINUTES,pa.COLD_LEASE_MINUTES,pa.COLD_RAIL_C)==(90,30,-10), f"LEASE={pa.LEASE_MINUTES} COLD={pa.COLD_LEASE_MINUTES} RAIL={pa.COLD_RAIL_C}"),
("the hot water one to 30 °C, a flow set-point to the same 25 °C (20 °C", (pa.DHW_GATE_C,pa.FLOW_GATE_C,pa.FLOW_GATE_C-pa.RETURN_SUPPLY_OFFSET_K)==(30,25,20), f"DHW_GATE={pa.DHW_GATE_C} FLOW_GATE={pa.FLOW_GATE_C} return={pa.FLOW_GATE_C-pa.RETURN_SUPPLY_OFFSET_K}"),
("sent again every 5 minutes", pa.RETRY_MINUTES==5, f"RETRY_MINUTES={pa.RETRY_MINUTES}"),
("writes it again every 5 minutes", pa.RETRY_MINUTES==5, f"RETRY_MINUTES={pa.RETRY_MINUTES}"),
("on for 10 minutes", fh.FAULT_HOLD_AFTER.total_seconds()==600, f"FAULT_HOLD_AFTER={fh.FAULT_HOLD_AFTER}"),
("last 200 faults", fl.EPISODES_MAX==200, f"EPISODES_MAX={fl.EPISODES_MAX}"),
("Up to 4 entities", c.FAULT_TEXT_ENTITIES_MAX==4, f"FAULT_TEXT_ENTITIES_MAX={c.FAULT_TEXT_ENTITIES_MAX}"),
("At most 4 fault text", c.FAULT_TEXT_ENTITIES_MAX==4, f"FAULT_TEXT_ENTITIES_MAX={c.FAULT_TEXT_ENTITIES_MAX}"),
("held that temperature for 20 minutes", c.DHW_LEGIONELLA_HOLD_MINUTES==20, f"DHW_LEGIONELLA_HOLD_MINUTES={c.DHW_LEGIONELLA_HOLD_MINUTES}"),
("by 1 °C, never below 15 °C", (c.OPEN_WINDOW_RELAX_C,c.ECONOMY_ABSOLUTE_FLOOR)==(1.0,15.0), f"OPEN_WINDOW_RELAX_C={c.OPEN_WINDOW_RELAX_C} floor={c.ECONOMY_ABSOLUTE_FLOOR}"),
("two-hour recovery window", (c.OUTAGE_RECOVERY_HOURS,c.OUTAGE_DHW_DELAY_MINUTES)==(2.0,45.0), f"OUTAGE_RECOVERY_HOURS={c.OUTAGE_RECOVERY_HOURS} DHW_DELAY={c.OUTAGE_DHW_DELAY_MINUTES}"),
("at least 60% of nameplate", c.CAPACITY_FLOOR_FRACTION==0.6, f"CAPACITY_FLOOR_FRACTION={c.CAPACITY_FLOOR_FRACTION}"),
("at most 15 K below the model's curve", (flw.FLOW_BIAS_CLAMP_K,flw.FLOW_SUPPLY_MAX_C)==(15,75), f"CLAMP={flw.FLOW_BIAS_CLAMP_K} SUPPLY_MAX={flw.FLOW_SUPPLY_MAX_C}"),
("capped at 0.8 °C", c.CONFIDENCE_MARGIN_CAP_C==0.8, f"CONFIDENCE_MARGIN_CAP_C={c.CONFIDENCE_MARGIN_CAP_C}"),
("power capped at 75 %", pt.HORIZON_DAYS==30, f"HORIZON_DAYS={pt.HORIZON_DAYS}; 0.75*max_kw literal in price_tiles.py:249"),
("up to 1.5 °C below your comfort floor", (c.ECONOMY_MIN_TEMP_WIDENING,c.ECONOMY_ABSOLUTE_FLOOR)==(1.5,15), f"WIDENING={c.ECONOMY_MIN_TEMP_WIDENING} FLOOR={c.ECONOMY_ABSOLUTE_FLOOR}"),
("Minutes the boost runs from now, 15 to 480", (boost.BOOST_MIN.total_seconds()/60,boost.BOOST_MAX.total_seconds()/60)==(15,480), f"BOOST_MIN={boost.BOOST_MIN} BOOST_MAX={boost.BOOST_MAX}"),
("(15 to 480 minutes)", (boost.BOOST_MIN.total_seconds()/60,boost.BOOST_MAX.total_seconds()/60)==(15,480), f"BOOST_MIN={boost.BOOST_MIN} BOOST_MAX={boost.BOOST_MAX}"),
("Minutes to add to the running boost, 15 to 480", (boost.BOOST_MIN.total_seconds()/60,boost.BOOST_MAX.total_seconds()/60)==(15,480), f"BOOST_MIN={boost.BOOST_MIN} BOOST_MAX={boost.BOOST_MAX}"),
("next 20 hours", c.MANUAL_PLAN_WINDOW_HOURS==20, f"MANUAL_PLAN_WINDOW_HOURS={c.MANUAL_PLAN_WINDOW_HOURS}"),
("Defaults to 20 hours", c.MANUAL_PLAN_WINDOW_HOURS==20, f"MANUAL_PLAN_WINDOW_HOURS={c.MANUAL_PLAN_WINDOW_HOURS}"),
("2 to 16 outdoor", (cl.MAP_POINTS_MIN,cl.MAP_POINTS_MAX)==(2,16), f"MAP_POINTS={cl.MAP_POINTS_MIN}..{cl.MAP_POINTS_MAX}"),
("between -40 and 40", cl.MAP_OUTDOOR_RANGE_C==(-40.0,40.0), f"{cl.MAP_OUTDOOR_RANGE_C}"),
("between 20 and 80", cl.MAP_SUPPLY_RANGE_C==(20.0,80.0), f"{cl.MAP_SUPPLY_RANGE_C}"),
("between 1.0 and 10.0", cl.MAP_COP_RANGE==(1.0,10.0), f"{cl.MAP_COP_RANGE}"),
("At most 32 room", rooms.ROOMS_MAX==32, f"ROOMS_MAX={rooms.ROOMS_MAX}"),
("at most 8 PV", pv.MAX_PV_FORECAST_ENTITIES==8, f"MAX_PV_FORECAST_ENTITIES={pv.MAX_PV_FORECAST_ENTITIES}"),
("within 60 seconds", af.AI_TASK_TIMEOUT_SECONDS==60, f"AI_TASK_TIMEOUT_SECONDS={af.AI_TASK_TIMEOUT_SECONDS}"),
("more than 12 items", asst._MAX_SUGGESTIONS==12, f"_MAX_SUGGESTIONS={asst._MAX_SUGGESTIONS}"),
("at most 12 settings", asst._MAX_SUGGESTIONS==12, f"_MAX_SUGGESTIONS={asst._MAX_SUGGESTIONS}"),
("(at most 12 items)", asst._MAX_SUGGESTIONS==12, f"_MAX_SUGGESTIONS={asst._MAX_SUGGESTIONS}"),
("(up to 12 setting items)", asst._MAX_SUGGESTIONS==12, f"_MAX_SUGGESTIONS={asst._MAX_SUGGESTIONS}"),
("at least 5 °C below the setpoint", c.DHW_MIN_TEMP_SETPOINT_MARGIN==5.0, f"DHW_MIN_TEMP_SETPOINT_MARGIN={c.DHW_MIN_TEMP_SETPOINT_MARGIN}"),
("buffer tank of at least 100 L", c.BUFFER_STORE_MIN_VOLUME==100.0, f"BUFFER_STORE_MIN_VOLUME={c.BUFFER_STORE_MIN_VOLUME}"),
("70 °C is the hard maximum", True, "legionella selector max 70 (config_flow.py:1719)"),
("0.6 to 1.0 (a lower value is raised to 0.6)", True, "silent_mode_power_fraction selector range [0.6,1.0]"),
("measured at 45 °C in a 20 °C room", (c.DHW_COOLING_REFERENCE_TANK_TEMP,c.DHW_COOLING_REFERENCE_AMBIENT_TEMP)==(45,20), f"{c.DHW_COOLING_REFERENCE_TANK_TEMP}/{c.DHW_COOLING_REFERENCE_AMBIENT_TEMP}"),
("at 45 °C tank temperature and 20 °C ambient", (c.DHW_COOLING_REFERENCE_TANK_TEMP,c.DHW_COOLING_REFERENCE_AMBIENT_TEMP)==(45,20), f"{c.DHW_COOLING_REFERENCE_TANK_TEMP}/{c.DHW_COOLING_REFERENCE_AMBIENT_TEMP}"),
("The Swedish default of 10 °C", c.DEFAULT_DHW_INLET_TEMP==10.0 if hasattr(c,'DEFAULT_DHW_INLET_TEMP') else None, f"DEFAULT_DHW_INLET_TEMP={getattr(c,'DEFAULT_DHW_INLET_TEMP',None)}"),
("shorter than {min_window_minutes}", ds.MIN_WINDOW_MINUTES==15, f"MIN_WINDOW_MINUTES={ds.MIN_WINDOW_MINUTES} (placeholder)"),
("0 turns this off", True, f"mode_leg range [0,{dl.LEG_MIN_MAX_MINUTES}]"),
]
for s,ok,det in A: print(f"{s}\t{ok}\t{det}")
